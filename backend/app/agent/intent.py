"""Deterministic intent classification used before the LLM/RAG pipeline."""

from collections.abc import Iterable
from typing import Literal

Intent = Literal[
    "search_lots",
    "compare_zones",
    "get_procedure",
    "get_afi_service",
    "qualify_project",
    "general_afi_question",
    "out_of_scope",
]


INTENT_MARKERS: dict[Intent, tuple[str, ...]] = {
    "compare_zones": (
        "comparer",
        "comparaison",
        "compare",
        "difference between",
        "الفرق بين",
        "قارن",
        "شنو الفرق",
    ),
    "get_procedure": (
        "procédure",
        "procedure",
        "démarche",
        "documents",
        "pièces",
        "acquisition",
        "how to apply",
        "الوثائق",
        "الإجراءات",
        "كيفاش نعمل",
        "chneya el wra9",
        "kifech na3mel",
    ),
    "get_afi_service": (
        "service afi",
        "services afi",
        "contact afi",
        "mission afi",
        "afi service",
        "what services",
        "services does afi",
        "خدمات الوكالة",
        "خدمات afi",
    ),
    "search_lots": (
        "terrain",
        "lot",
        "parcelle",
        "zone industrielle",
        "chercher",
        "trouver",
        "search",
        "find",
        "industrial zone",
        "industrial land",
        "الأراضي",
        "أراضي",
        "الأرض",
        "قطعة أرض",
        "أرض",
        "قطعة",
        "منطقة صناعية",
        "نلقى",
        "نلوج",
        "nlawwej",
        "nal9a",
        "9rib",
    ),
    "qualify_project": (
        "mon projet",
        "my project",
        "مشروعي",
        "مشروع",
        "n7eb na3mel",
        "investir",
        "invest",
    ),
    "general_afi_question": (
        "afi",
        "agence foncière industrielle",
        "industrial land agency",
        "الوكالة العقارية الصناعية",
    ),
    "out_of_scope": (
        "météo",
        "weather",
        "football",
        "match",
        "recette",
        "recipe",
        "الطقس",
        "كرة القدم",
    ),
}

# A specific user action must win over a generic mention such as "AFI".
INTENT_PRIORITY: tuple[Intent, ...] = (
    "compare_zones",
    "get_procedure",
    "get_afi_service",
    "search_lots",
    "qualify_project",
    "out_of_scope",
    "general_afi_question",
)


def _score(text: str, markers: Iterable[str]) -> int:
    return sum(1 for marker in markers if marker in text)


def detect_intent(text: str) -> Intent:
    """Classify a message into one of Dalila's API intent values."""
    normalized = " ".join(text.casefold().split())
    if not normalized:
        return "qualify_project"

    scores = {
        intent: _score(normalized, INTENT_MARKERS[intent])
        for intent in INTENT_PRIORITY
    }
    best_score = max(scores.values())
    if best_score == 0:
        return "out_of_scope"

    return next(intent for intent in INTENT_PRIORITY if scores[intent] == best_score)
