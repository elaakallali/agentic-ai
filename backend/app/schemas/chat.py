from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import SourceReference
from app.schemas.lot import LotResult

LanguageCode = Literal["fr", "ar", "tn-ar", "tn-latn", "en", "dz", "ly", "de", "tr"]
Intent = Literal[
    "search_lots",
    "compare_zones",
    "get_procedure",
    "get_afi_service",
    "qualify_project",
    "general_afi_question",
    "out_of_scope",
]


class HistoryMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatContext(BaseModel):
    zone_id: str | None = None
    lot_id: int | None = None


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)
    language: LanguageCode | None = None
    history: list[HistoryMessage] = Field(default_factory=list, max_length=20)
    context: ChatContext | None = None


class ChatResponse(BaseModel):
    message: str
    language: LanguageCode
    intent: Intent
    results: list[LotResult]
    sources: list[SourceReference]
    degraded_mode: bool = False

