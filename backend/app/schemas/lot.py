from pydantic import BaseModel, Field


class LotResult(BaseModel):
    id: int
    zone_id: str
    zone_name: str
    lot_number: str | None = None
    surface_m2: int = Field(ge=0)
    price_per_m2: float | None = Field(default=None, ge=0)
    status: str
    latitude: float | None = None
    longitude: float | None = None
    reasons: list[str] = Field(default_factory=list)

