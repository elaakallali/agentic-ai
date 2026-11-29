from fastapi import APIRouter

from app.agent.llm import LLMConfig, LLMResult, generate_answer
from app.agent.guardrails import validate_grounded_answer
from app.agent.learning import record_gap_safely
from app.agent.orchestrator import analyze_message, build_fallback_message
from app.core.config import settings
from app.rag.knowledge_graph import retrieve_knowledge_graph
from app.rag.retriever import retrieve
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter()

AFI_CONFIRMATION = {
    "fr": "La disponibilité actuelle de ces lots doit être confirmée auprès de l’AFI.",
    "ar": "يجب تأكيد التوفر الحالي لهذه المقاسم لدى الوكالة العقارية الصناعية.",
    "tn-ar": "يلزم التأكد من التوفر الحالي للمقاسم هاذم مع الوكالة العقارية الصناعية.",
    "tn-latn": "El disponibilité actuelle mta3 el lots hedhom lezem tet2akked mel AFI.",
    "en": "The current availability of these lots must be confirmed with AFI.",
    "dz": "لازم تتأكد من التوفر الحالي تاع هاذ القطع عند الوكالة العقارية الصناعية.",
    "ly": "لازم تتأكد من التوفر الحالي للقطع هاذي عند الوكالة العقارية الصناعية.",
    "de": "Die aktuelle Verfügbarkeit dieser Grundstücke muss bei der AFI bestätigt werden.",
    "tr": "Bu parsellerin güncel müsaitliği AFI tarafından doğrulanmalıdır.",
}


def ensure_afi_confirmation(message: str, language: str, has_lots: bool) -> str:
    if not has_lots:
        return message
    confirmation = AFI_CONFIRMATION[language]
    if confirmation.casefold() in message.casefold():
        return message
    return f"{message.rstrip()}\n\n{confirmation}"


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Analyze the message, retrieve sources, and return a safe fallback."""
    analysis = analyze_message(request.message, request.language)
    graph = retrieve_knowledge_graph(request.message, analysis)
    graph_chunks = graph.chunks
    document_chunks = retrieve(
        request.message,
        corpus_path=settings.rag_corpus_path,
    )
    chunks = graph_chunks + [
        chunk
        for chunk in document_chunks
        if chunk.reference not in {item.reference for item in graph_chunks}
    ]
    chunks = chunks[:5]
    if not chunks:
        record_gap_safely(
            request.message,
            analysis.language,
            settings.learning_journal_path,
        )
    llm_result = (
        generate_answer(
            request.message,
            analysis,
            chunks,
            LLMConfig(
                provider=settings.llm_provider,
                api_key=settings.llm_api_key,
                model=settings.llm_model,
                base_url=settings.llm_base_url,
                timeout_seconds=settings.llm_timeout_seconds,
                num_ctx=settings.llm_num_ctx,
                num_predict=settings.llm_num_predict,
                num_gpu=settings.llm_num_gpu,
            ),
        )
        if chunks
        else LLMResult(None, False, "no_grounding_source")
    )
    grounding = validate_grounded_answer(
        llm_result.message or "", request.message, chunks
    )
    safe_llm_message = llm_result.message if llm_result.succeeded and grounding.accepted else None
    message = ensure_afi_confirmation(
        safe_llm_message or build_fallback_message(analysis),
        analysis.language,
        bool(graph.lots),
    )
    return ChatResponse(
        message=message,
        language=analysis.language,
        intent=analysis.intent,
        results=graph.lots,
        sources=[chunk.source_dict() for chunk in chunks],
        degraded_mode=not llm_result.succeeded or not grounding.accepted,
    )

