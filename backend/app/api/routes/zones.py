from fastapi import APIRouter

from app.schemas.zone import ZoneSummary

router = APIRouter()


@router.get("", response_model=list[ZoneSummary])
def list_zones() -> list[ZoneSummary]:
    """Replace with a read-only MariaDB query during the data workstream."""
    return []

