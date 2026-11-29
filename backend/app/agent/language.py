"""Lightweight language detection for Dalila's supported demo languages."""

import re
from typing import Literal

LanguageCode = Literal["fr", "ar", "tn-ar", "tn-latn", "en", "dz", "ly", "de", "tr"]

ARABIC_RE = re.compile(r"[\u0600-\u06ff]")
WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)

TUNISIAN_ARABIZI_MARKERS = {
    "n7eb",
    "nal9a",
    "nlawwej",
    "a9reb",
    "9rib",
    "3la",
    "mta3",
    "famma",
    "win",
    "chnowa",
    "chneya",
    "kifech",
    "lel",
}
TUNISIAN_ARABIC_MARKERS = {
    "شنية",
    "شنيا",
    "شنوة",
    "نحب",
    "نلقى",
    "نلوج",
    "وين",
    "فما",
    "شنوة",
    "كيفاش",
    "برشا",
    "متاع",
    "قريب",
}
ALGERIAN_ARABIC_MARKERS = {
    "واش",
    "ويناه",
    "بزاف",
    "صحا",
    "نحب نلقى",
    "كاين",
}
LIBYAN_ARABIC_MARKERS = {
    "شن",
    "شنو",
    "هلبة",
    "نبي",
    "وينه",
    "توا",
}
ENGLISH_MARKERS = {
    "the",
    "where",
    "what",
    "which",
    "how",
    "nearest",
    "industrial",
    "zone",
    "land",
    "find",
    "search",
    "procedure",
}
FRENCH_MARKERS = {
    "le",
    "la",
    "les",
    "où",
    "quel",
    "quelle",
    "comment",
    "proche",
    "zone",
    "terrain",
    "chercher",
    "procédure",
    "industrielle",
}
GERMAN_MARKERS = {
    "der",
    "die",
    "das",
    "wo",
    "welche",
    "wie",
    "industriegebiet",
    "grundstück",
    "verfahren",
    "suche",
    "finden",
}
TURKISH_MARKERS = {
    "nerede",
    "hangi",
    "nasıl",
    "sanayi",
    "bölgesi",
    "arsa",
    "prosedür",
    "arıyorum",
    "bulmak",
    "yakın",
}


def _words(text: str) -> set[str]:
    return {word.casefold() for word in WORD_RE.findall(text)}


def detect_language(text: str) -> LanguageCode:
    """Detect a supported language using transparent, demo-safe heuristics.

    Tunisian variants are checked first because messages frequently mix French
    vocabulary with Tunisian Arabic or Arabizi.
    """
    normalized = text.strip().casefold()
    if not normalized:
        return "fr"

    words = _words(normalized)

    if words & TUNISIAN_ARABIZI_MARKERS or re.search(r"(?<=[a-z])[3579]|[3579](?=[a-z])", normalized):
        return "tn-latn"

    if ARABIC_RE.search(normalized):
        dialect_scores: dict[LanguageCode, int] = {
            "tn-ar": len(words & TUNISIAN_ARABIC_MARKERS),
            "dz": len(words & ALGERIAN_ARABIC_MARKERS)
            + (1 if "نحب نلقى" in normalized else 0),
            "ly": len(words & LIBYAN_ARABIC_MARKERS),
        }
        dialect = max(dialect_scores, key=dialect_scores.get)
        if dialect_scores[dialect]:
            return dialect
        return "ar"

    english_score = len(words & ENGLISH_MARKERS)
    french_score = len(words & FRENCH_MARKERS)
    scores: dict[LanguageCode, int] = {
        "en": english_score,
        "fr": french_score,
        "de": len(words & GERMAN_MARKERS),
        "tr": len(words & TURKISH_MARKERS),
    }
    detected = max(scores, key=scores.get)
    return detected if scores[detected] else "fr"
