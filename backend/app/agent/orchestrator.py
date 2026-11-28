"""Dalila agent orchestration before database, RAG, and LLM execution."""

from dataclasses import dataclass

from app.agent.entities import SearchCriteria, extract_search_criteria
from app.agent.intent import Intent, detect_intent
from app.agent.language import LanguageCode, detect_language


@dataclass(frozen=True, slots=True)
class MessageAnalysis:
    language: LanguageCode
    intent: Intent
    criteria: SearchCriteria


FALLBACK_MESSAGES: dict[LanguageCode, dict[str, str]] = {
    "fr": {
        "search_lots": "J’ai compris vos critères. Je recherche les terrains industriels correspondants.",
        "out_of_scope": "Je peux vous aider sur les terrains, zones et procédures de l’AFI.",
        "default": "Décrivez votre projet, la région et la surface souhaitée.",
    },
    "ar": {
        "search_lots": "فهمت معاييرك. سأبحث عن الأراضي الصناعية المناسبة.",
        "out_of_scope": "يمكنني مساعدتك في الأراضي والمناطق وإجراءات الوكالة العقارية الصناعية.",
        "default": "صف مشروعك والمنطقة والمساحة المطلوبة.",
    },
    "tn-ar": {
        "search_lots": "فهمت طلبك. تو نلوجلك على الأراضي الصناعية المناسبة.",
        "out_of_scope": "نجم نعاونك في الأراضي والمناطق وإجراءات الوكالة العقارية الصناعية.",
        "default": "احكيلي على مشروعك، البلاصة والمساحة اللي تستحقها.",
    },
    "tn-latn": {
        "search_lots": "Fhemt talabek. Taw nlawwejlek 3la les terrains industriels elli ynesbouk.",
        "out_of_scope": "Najjem n3awnek fel terrains, les zones et les procédures mta3 l’AFI.",
        "default": "A7kili 3la projet mte3ek, el blassa wel surface elli test7a9ha.",
    },
    "en": {
        "search_lots": "I understood your criteria. I’ll look for matching industrial land.",
        "out_of_scope": "I can help with AFI land, industrial zones, and procedures.",
        "default": "Describe your project, preferred region, and required surface.",
    },
    "dz": {
        "search_lots": "فهمت طلبك. نبحث لك على الأراضي الصناعية المناسبة.",
        "out_of_scope": "نقدر نعاونك في الأراضي والمناطق وإجراءات الوكالة العقارية الصناعية.",
        "default": "احكيلي على مشروعك، الولاية والمساحة لي تحتاجها.",
    },
    "ly": {
        "search_lots": "فهمت طلبك. توا نبحث لك على الأراضي الصناعية المناسبة.",
        "out_of_scope": "نقدر نساعدك في الأراضي والمناطق وإجراءات الوكالة العقارية الصناعية.",
        "default": "احكيلي على مشروعك، المكان والمساحة اللي تبيها.",
    },
    "de": {
        "search_lots": "Ich habe Ihre Kriterien verstanden und suche passende Industriegrundstücke.",
        "out_of_scope": "Ich kann bei AFI-Grundstücken, Industriezonen und Verfahren helfen.",
        "default": "Beschreiben Sie Ihr Projekt, die gewünschte Region und die benötigte Fläche.",
    },
    "tr": {
        "search_lots": "Kriterlerinizi anladım. Uygun sanayi arsalarını arıyorum.",
        "out_of_scope": "AFI arsaları, sanayi bölgeleri ve prosedürleri konusunda yardımcı olabilirim.",
        "default": "Projenizi, tercih ettiğiniz bölgeyi ve gereken alanı açıklayın.",
    },
}


def analyze_message(
    message: str,
    requested_language: LanguageCode | None = None,
) -> MessageAnalysis:
    """Run deterministic understanding steps for one user message."""
    return MessageAnalysis(
        language=requested_language or detect_language(message),
        intent=detect_intent(message),
        criteria=extract_search_criteria(message),
    )


def build_fallback_message(analysis: MessageAnalysis) -> str:
    """Return a localized response while external services are unavailable."""
    messages = FALLBACK_MESSAGES[analysis.language]
    return messages.get(analysis.intent, messages["default"])
