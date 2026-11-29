import pytest

from app.agent.language import detect_language


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("Où est la zone industrielle la plus proche ?", "fr"),
        ("أين أقرب منطقة صناعية؟", "ar"),
        ("وين نلقى أقرب منطقة صناعية؟", "tn-ar"),
        ("شنية الأراضي الموجودة في سوسة؟", "tn-ar"),
        ("win nal9a a9reb zone industrielle?", "tn-latn"),
        ("chneya les terrains disponibles fi soussa?", "tn-latn"),
        ("Where is the nearest industrial zone?", "en"),
        ("واش كاين أرض صناعية قريبة؟", "dz"),
        ("نبي نلقى أرض صناعية، وينه أقرب مكان؟", "ly"),
        ("Wo ist das nächste Industriegebiet?", "de"),
        ("En yakın sanayi bölgesi nerede?", "tr"),
        (
            "N7eb na3mel usine agroalimentaire, nlawwej 3la terrain 3000 m² 9rib lel port.",
            "tn-latn",
        ),
    ],
)
def test_detect_language(message: str, expected: str) -> None:
    assert detect_language(message) == expected


def test_empty_message_uses_french_fallback() -> None:
    assert detect_language("   ") == "fr"
