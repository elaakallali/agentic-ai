from app.agent.entities import SearchCriteria
from app.agent.orchestrator import analyze_message, build_fallback_message


def test_analyze_demo_message_end_to_end() -> None:
    analysis = analyze_message(
        "N7eb na3mel usine agroalimentaire, nlawwej 3la terrain 3000 m² 9rib lel port."
    )

    assert analysis.language == "tn-latn"
    assert analysis.intent == "search_lots"
    assert analysis.criteria == SearchCriteria(
        surface_m2=3000,
        sector="agroalimentaire",
        governorate=None,
        near="port",
    )
    assert "nlawwejlek" in build_fallback_message(analysis)


def test_requested_language_overrides_detection_for_the_response() -> None:
    analysis = analyze_message("Where is the nearest industrial zone?", "fr")

    assert analysis.language == "fr"
    assert analysis.intent == "search_lots"
    assert build_fallback_message(analysis).startswith("J’ai compris")


def test_out_of_scope_response_uses_detected_language() -> None:
    analysis = analyze_message("What is the weather tomorrow?")

    assert analysis.language == "en"
    assert analysis.intent == "out_of_scope"
    assert build_fallback_message(analysis).startswith("I can help")


def test_all_supported_language_codes_have_fallback_messages() -> None:
    samples = {
        "fr": "Bonjour",
        "ar": "أين المنطقة الصناعية؟",
        "tn-ar": "وين نلقى أرض؟",
        "tn-latn": "win nal9a terrain?",
        "en": "Where is the industrial zone?",
        "dz": "واش كاين أرض صناعية؟",
        "ly": "نبي أرض صناعية",
        "de": "Wo ist das Industriegebiet?",
        "tr": "Sanayi bölgesi nerede?",
    }

    for expected, message in samples.items():
        analysis = analyze_message(message)
        assert analysis.language == expected
        assert build_fallback_message(analysis)
