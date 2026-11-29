"""Post-generation checks that prevent unsupported factual claims."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

from app.rag.retriever import RetrievedChunk

NUMBER_RE = re.compile(r"(?<!\w)\d+(?:[.,]\d+)?(?!\w)")
HIGH_RISK_PATTERNS = (
    re.compile(r"\b(?:disponibles?|available|verfügbar|müsait)\b", re.IGNORECASE),
    re.compile(r"\b(?:prix|price|cost|preis|fiyat)\b", re.IGNORECASE),
    re.compile(r"(?:متاح|السعر|سعر)"),
)
UNCERTAINTY_PATTERN = re.compile(
    r"(?:confirm|vérifi|non disponible dans le contexte|pas (?:fourni|indiqué)|"
    r"not (?:available|provided|stated)|no (?:information|availability)|"
    r"do not have (?:the )?information|doesn.t (?:list|provide|state)|"
    r"cannot answer|unavailable|doit être confirmé|"
    r"يجب التأكد|غير متوفر|التأكد من|لا يمكنني|لا توجد معلومات)",
    re.IGNORECASE,
)


@dataclass(frozen=True, slots=True)
class GroundingCheck:
    accepted: bool
    reason: str | None = None


def _normalize_number(value: str) -> str:
    return value.replace(",", ".").lstrip("0") or "0"


def _numbers(text: str) -> set[str]:
    normalized = unicodedata.normalize("NFKC", text)
    return {_normalize_number(match) for match in NUMBER_RE.findall(normalized)}


def validate_grounded_answer(
    answer: str,
    question: str,
    chunks: list[RetrievedChunk],
) -> GroundingCheck:
    """Reject empty, unsourced, or numerically unsupported LLM answers."""
    if not answer.strip():
        return GroundingCheck(False, "empty_answer")
    if not chunks:
        return GroundingCheck(False, "no_grounding_source")

    evidence = " ".join([question, *(chunk.content for chunk in chunks)])
    unsupported_numbers = _numbers(answer) - _numbers(evidence)
    if unsupported_numbers:
        return GroundingCheck(False, "unsupported_numeric_claim")

    # High-risk assertions are allowed only when at least one retrieved source
    # discusses that same category. MariaDB remains authoritative for live facts.
    if not UNCERTAINTY_PATTERN.search(answer):
        # A positive availability claim is never safe: the graph contains
        # historical records, not authoritative live availability.
        if HIGH_RISK_PATTERNS[0].search(answer):
            return GroundingCheck(False, "unsupported_high_risk_claim")
        source_text = " ".join(chunk.content for chunk in chunks)
        for pattern in HIGH_RISK_PATTERNS[1:]:
            if pattern.search(answer) and not pattern.search(source_text):
                return GroundingCheck(False, "unsupported_high_risk_claim")

    return GroundingCheck(True)
