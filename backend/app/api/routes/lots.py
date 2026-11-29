from fastapi import APIRouter, Query

from app.schemas.lot import LotResult
from app.agent.orchestrator import analyze_message
from app.rag.knowledge_graph import retrieve_knowledge_graph

router = APIRouter()


@router.get("", response_model=list[LotResult])
def search_lots(
    region: str | None = None,
    min_surface: int | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    near: str | None = None,
) -> list[LotResult]:
    """Return AFI facts only; the LLM must never fabricate these fields."""
    _ = (max_price, near)
    if not region:
        return []
    message = f"terrain à {region}"
    if min_surface is not None:
        message += f" de {min_surface} m2 minimum"
    graph = retrieve_knowledge_graph(message, analyze_message(message, "fr"), limit=10)
    return graph.lots

