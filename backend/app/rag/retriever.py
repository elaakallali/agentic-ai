"""Small dependency-free retriever for the hackathon demonstration."""

import json
import os
import re
import unicodedata
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

DEFAULT_CORPUS_PATH = (
    Path(__file__).resolve().parents[3] / "documents" / "processed" / "afi_demo.json"
)
TOKEN_RE = re.compile(r"[^\W_]+", re.UNICODE)
STOP_WORDS = {
    "a",
    "au",
    "aux",
    "de",
    "des",
    "du",
    "en",
    "et",
    "la",
    "le",
    "les",
    "pour",
    "the",
    "to",
    "what",
    "which",
    "في",
    "من",
    "ما",
    "هي",
}

# Small, auditable multilingual concept lexicon used in addition to lexical
# matching. It keeps the demo local and deterministic while allowing a query
# in one supported language to retrieve a source written in another one.
SEMANTIC_CONCEPTS = {
    "acquisition": {
        "acquisition", "demande", "apply", "application", "antrag",
        "başvuru", "طلب", "اقتناء",
    },
    "documents": {
        "document", "documents", "pièce", "pièces", "unterlage",
        "unterlagen", "belge", "belgeler", "وثيقة", "وثائق", "الوثائق",
        "wra9",
    },
    "procedure": {
        "procédure", "procedure", "verfahren", "prosedür", "إجراء",
        "إجراءات", "الإجراءات", "kifech",
    },
    "land": {
        "terrain", "terrains", "land", "plot", "grundstück", "grundstücke",
        "arsa", "arazi", "أرض", "أراضي", "الأرض", "الأراضي",
        "ارض", "اراضي", "الارض", "الاراضي",
    },
    "industry": {
        "industriel", "industrielle", "industrial", "industrie", "sanayi",
        "صناعي", "صناعية",
    },
    "services": {
        "service", "services", "dienst", "dienste", "hizmet", "hizmetler",
        "خدمة", "خدمات",
    },
    "location": {
        "zone", "zones", "region", "région", "gebiet", "bölge", "منطقة",
        "مناطق",
    },
    "port": {"port", "harbor", "harbour", "hafen", "liman", "ميناء"},
    "price": {"prix", "price", "cost", "preis", "fiyat", "سعر", "أسعار"},
    "availability": {
        "disponibilité", "disponibilités", "available", "availability",
        "verfügbar", "verfügbarkeit", "müsait", "متاح", "توفر",
        "متوفرة", "المتوفرة", "موجودة", "الموجودة",
    },
}


@dataclass(frozen=True, slots=True)
class RetrievedChunk:
    id: str
    title: str
    content: str
    reference: str
    url: str | None
    score: int

    def source_dict(self) -> dict[str, str | None]:
        return {"title": self.title, "reference": self.reference, "url": self.url}


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def _tokens(text: str) -> set[str]:
    return {
        token
        for token in TOKEN_RE.findall(_normalize(text))
        if len(token) > 1 and token not in STOP_WORDS
    }


def _semantic_concepts(tokens: set[str]) -> set[str]:
    """Map multilingual terms to stable AFI domain concepts."""
    return {
        concept
        for concept, aliases in SEMANTIC_CONCEPTS.items()
        if tokens & aliases
    }


@lru_cache(maxsize=4)
def load_corpus(path: str | Path = DEFAULT_CORPUS_PATH) -> tuple[dict, ...]:
    """Load and cache normalized JSON chunks."""
    corpus_path = Path(path)
    with corpus_path.open(encoding="utf-8") as corpus_file:
        data = json.load(corpus_file)
    return tuple(data)


def retrieve(
    query: str,
    limit: int = 3,
    corpus_path: str | Path | None = None,
) -> list[RetrievedChunk]:
    """Return the most relevant chunks using weighted token overlap."""
    active_corpus_path = corpus_path or os.getenv("RAG_CORPUS_PATH") or DEFAULT_CORPUS_PATH
    query_tokens = _tokens(query)
    if not query_tokens or limit <= 0:
        return []

    query_concepts = _semantic_concepts(query_tokens)
    ranked: list[RetrievedChunk] = []
    for item in load_corpus(active_corpus_path):
        title_tokens = _tokens(item["title"])
        tag_tokens = _tokens(" ".join(item.get("tags", [])))
        content_tokens = _tokens(item["content"])
        document_concepts = _semantic_concepts(
            title_tokens | tag_tokens | content_tokens
        )
        score = (
            4 * len(query_tokens & title_tokens)
            + 3 * len(query_tokens & tag_tokens)
            + len(query_tokens & content_tokens)
            + 6 * len(query_concepts & document_concepts)
        )
        if score:
            ranked.append(
                RetrievedChunk(
                    id=item["id"],
                    title=item["title"],
                    content=item["content"],
                    reference=item["reference"],
                    url=item.get("url"),
                    score=score,
                )
            )

    ranked.sort(key=lambda chunk: (-chunk.score, chunk.id))
    return ranked[:limit]
