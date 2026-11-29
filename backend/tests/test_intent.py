import pytest

from app.agent.intent import detect_intent


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        (
            "N7eb na3mel usine agroalimentaire, nlawwej 3la terrain 3000 m² 9rib lel port.",
            "search_lots",
        ),
        ("Compare les zones industrielles de Bizerte et Sousse", "compare_zones"),
        ("Quelles sont les pièces nécessaires pour l'acquisition ?", "get_procedure"),
        ("What services does AFI provide?", "get_afi_service"),
        ("Je souhaite investir dans un nouveau projet", "qualify_project"),
        ("ما هي الوكالة العقارية الصناعية؟", "general_afi_question"),
        ("Quel temps fera-t-il demain ?", "out_of_scope"),
        ("وين نلقى أرض في منطقة صناعية؟", "search_lots"),
        ("ما هي الأراضي المتوفرة في سوسة؟", "search_lots"),
        ("شنية الأراضي الموجودة في سوسة؟", "search_lots"),
        ("شنو الفرق بين منطقتين صناعيتين؟", "compare_zones"),
        ("kifech na3mel bech nechri terrain?", "get_procedure"),
    ],
)
def test_detect_intent(message: str, expected: str) -> None:
    assert detect_intent(message) == expected


def test_empty_message_starts_project_qualification() -> None:
    assert detect_intent("   ") == "qualify_project"
