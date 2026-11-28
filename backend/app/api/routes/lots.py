from fastapi import APIRouter, Query

from app.schemas.lot import LotResult

router = APIRouter()


@router.get("", response_model=list[LotResult])
def search_lots(
    region: str | None = None,
    min_surface: int | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    near: str | None = None,
) -> list[LotResult]:
    """Return AFI facts only; the LLM must never fabricate these fields."""
    _ = (region, min_surface, max_price, near)
    return []

