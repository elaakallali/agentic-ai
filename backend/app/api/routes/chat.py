from fastapi import APIRouter

from app.agent.llm import LLMConfig, LLMResult, generate_answer
from app.agent.guardrails import validate_grounded_answer
from app.agent.learning import record_gap_safely
from app.agent.orchestrator import analyze_message, build_fallback_message
from app.core.config import settings
from app.rag.retriever import retrieve
from app.schemas.chat import ChatRequest, ChatResponse

router = APIRouter()


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """Analyze the message, retrieve sources, and return a safe fallback."""
    analysis = analyze_message(request.message, request.language)
    chunks = retrieve(request.message, corpus_path=settings.rag_corpus_path)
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
    return ChatResponse(
        message=safe_llm_message or build_fallback_message(analysis),
        language=analysis.language,
        intent=analysis.intent,
        results=[],
        sources=[chunk.source_dict() for chunk in chunks],
        degraded_mode=not llm_result.succeeded or not grounding.accepted,
    )

