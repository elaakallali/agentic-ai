"""Safe adapter between FastAPI's RAG pipeline and Dalila's Fuseki graph."""

import sys
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import requests

from app.agent.orchestrator import MessageAnalysis
from app.core.config import settings
from app.rag.retriever import RetrievedChunk
from app.schemas.lot import LotResult


# Uvicorn is normally started from ``backend/``. Add only the known project
# root so the existing sibling package can be reused instead of copied.
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from knowledge_graph.retrieval.retrieval_engine import (  # noqa: E402
    DalilaRetrievalEngine,
)


INTENT_SEARCH_TERMS = {
    "get_procedure": "acquisition",
    "get_afi_service": "service",
    "qualify_project": "projet",
    "general_afi_question": "AFI",
    "compare_zones": "zone",
    "search_lots": "terrain",
}


@dataclass(frozen=True, slots=True)
class KnowledgeGraphRetrieval:
    chunks: list[RetrievedChunk]
    lots: list[LotResult]


def _text(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _zone_chunk(zone: dict[str, Any], lots: list[dict[str, Any]]) -> RetrievedChunk:
    code = _text(zone.get("code")) or "inconnu"
    name = _text(zone.get("name_fr") or zone.get("name_ar")) or f"Zone {code}"
    details = [
        f"Zone industrielle : {name}",
        f"Code zone : {code}",
        f"Code gouvernorat : {_text(zone.get('governorate_code')) or 'non renseigné'}",
        f"Surface totale : {_text(zone.get('total_area')) or 'non renseignée'}",
        f"Surface aménagée : {_text(zone.get('developed_area')) or 'non renseignée'}",
    ]
    if lots:
        details.append(
            "Lots enregistrés dans la base (leur disponibilité actuelle doit "
            "être confirmée auprès de l’AFI) :"
        )
        details.extend(
            "- lot {number}, superficie {area} m²".format(
                number=_text(lot.get("lot_number")) or _text(lot.get("lot_id")) or "inconnu",
                area=_text(lot.get("subdivision_area")) or "non renseignée",
            )
            for lot in lots
        )
    return RetrievedChunk(
        id=f"kg-zone-{code}",
        title=f"Knowledge Graph AFI — {name}",
        content="\n".join(details),
        reference=f"KG:zone:{code}",
        url=None,
        score=100,
    )


def _lot_result(zone: dict[str, Any], lot: dict[str, Any]) -> LotResult | None:
    raw_id = _text(lot.get("lot_id"))
    raw_area = _text(lot.get("subdivision_area"))
    try:
        lot_id = int(float(raw_id))
        surface_m2 = max(0, round(float(raw_area)))
    except (TypeError, ValueError):
        return None

    zone_id = _text(zone.get("code")) or "unknown"
    zone_name = _text(zone.get("name_fr") or zone.get("name_ar")) or f"Zone {zone_id}"
    return LotResult(
        id=lot_id,
        zone_id=zone_id,
        zone_name=zone_name,
        lot_number=_text(lot.get("lot_number")) or None,
        surface_m2=surface_m2,
        price_per_m2=None,
        status="unverified",
        reasons=["Disponibilité actuelle à confirmer auprès de l’AFI."],
    )


def _knowledge_chunk(entry: dict[str, Any]) -> RetrievedChunk | None:
    record_id = _text(entry.get("id")) or "unknown"
    answer = _text(entry.get("answer"))
    if not answer:
        return None
    question = _text(entry.get("question")) or "Information AFI"
    return RetrievedChunk(
        id=f"kg-knowledge-{record_id}",
        title=question,
        content=answer,
        reference=f"KG:knowledge:{record_id}",
        url=None,
        score=90,
    )


@lru_cache(maxsize=1)
def _semantic_engine():
    from knowledge_graph.semantic.semantic_search import DalilaSemanticSearch

    return DalilaSemanticSearch()


def _search_semantically(query: str, limit: int) -> list[RetrievedChunk]:
    if not settings.semantic_search_enabled:
        return []
    try:
        results = _semantic_engine().search(
            query,
            top_k=min(limit, settings.semantic_top_k),
            threshold=settings.semantic_threshold,
        )
    except (ImportError, FileNotFoundError, OSError, RuntimeError, ValueError):
        return []

    chunks = []
    for result in results:
        entry = {
            "id": result.get("id"),
            "question": result.get("question"),
            "answer": result.get("answer"),
        }
        chunk = _knowledge_chunk(entry)
        if chunk is not None:
            chunks.append(
                RetrievedChunk(
                    id=chunk.id,
                    title=chunk.title,
                    content=chunk.content,
                    reference=f"{chunk.reference}:semantic",
                    url=None,
                    score=max(1, round(float(result.get("similarity", 0)) * 100)),
                )
            )
    return chunks


def retrieve_knowledge_graph(
    query: str,
    analysis: MessageAnalysis,
    limit: int = 3,
) -> KnowledgeGraphRetrieval:
    """Retrieve graph evidence and display-safe lots in one Fuseki transaction."""
    if limit <= 0 or analysis.intent == "out_of_scope":
        return KnowledgeGraphRetrieval([], [])

    # The existing client reads these values from the environment. Explicitly
    # set defaults from the validated backend settings for programmatic use.
    engine = None
    try:
        from knowledge_graph.client.fuseki_client import FusekiClient

        client = FusekiClient(
            base_url=settings.fuseki_base_url,
            dataset=settings.fuseki_dataset,
            timeout=settings.fuseki_timeout_seconds,
        )
        engine = DalilaRetrievalEngine(client=client)
        chunks: list[RetrievedChunk] = []
        lot_results: list[LotResult] = []

        if analysis.intent in {"search_lots", "compare_zones"}:
            search_term = analysis.criteria.governorate or query
            zones = engine.zones.search_zones(search_term, limit=limit)
            for zone in zones:
                code = _text(zone.get("code"))
                lots = engine.lots.get_lots_by_zone(code, limit=5) if code else []
                chunks.append(_zone_chunk(zone, lots))
                for lot in lots:
                    result = _lot_result(zone, lot)
                    if result is not None and (
                        analysis.criteria.surface_m2 is None
                        or result.surface_m2 >= analysis.criteria.surface_m2
                    ):
                        lot_results.append(result)

        if not chunks:
            chunks.extend(_search_semantically(query, limit))

        if not chunks:
            term = INTENT_SEARCH_TERMS.get(analysis.intent, query)
            entries = engine.knowledge.search_knowledge(
                search_term=term,
                language=None,
                limit=limit,
            )
            chunks.extend(
                chunk
                for entry in entries
                if (chunk := _knowledge_chunk(entry)) is not None
            )

        return KnowledgeGraphRetrieval(chunks[:limit], lot_results)
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return KnowledgeGraphRetrieval([], [])
    finally:
        if engine is not None:
            engine.close()


def retrieve_from_knowledge_graph(
    query: str,
    analysis: MessageAnalysis,
    limit: int = 3,
) -> list[RetrievedChunk]:
    """Compatibility wrapper used by existing callers and tests."""
    return retrieve_knowledge_graph(query, analysis, limit).chunks
