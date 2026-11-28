from pydantic import BaseModel


class ZoneSummary(BaseModel):
    id: str
    name: str
    governorate: str | None = None
    latitude: float | None = None
    longitude: float | None = None

