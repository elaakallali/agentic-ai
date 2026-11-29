from app.agent.guardrails import validate_grounded_answer
from app.rag.retriever import RetrievedChunk


def _chunk(content: str) -> RetrievedChunk:
    return RetrievedChunk(
        id="source-1",
        title="Source AFI",
        content=content,
        reference="Document AFI vérifié",
        url=None,
        score=10,
    )


def test_accepts_answer_grounded_in_source() -> None:
    check = validate_grounded_answer(
        "La source indique une surface de 3000 m².",
        "Quelle surface ?",
        [_chunk("La parcelle possède une surface de 3000 m².")],
    )

    assert check.accepted is True


def test_accepts_number_already_provided_by_user() -> None:
    check = validate_grounded_answer(
        "Votre besoin est de 2500 m².",
        "Je cherche 2500 m².",
        [_chunk("La recherche tient compte de la surface demandée.")],
    )

    assert check.accepted is True


def test_rejects_invented_price_or_delay() -> None:
    check = validate_grounded_answer(
        "Le prix est de 75 DT et le délai est de 15 jours.",
        "Quel est le prix ?",
        [_chunk("Le prix doit être confirmé auprès de l’AFI.")],
    )

    assert check.accepted is False
    assert check.reason == "unsupported_numeric_claim"


def test_rejects_answer_without_retrieved_source() -> None:
    check = validate_grounded_answer("La réponse est certaine.", "Question", [])

    assert check.accepted is False
    assert check.reason == "no_grounding_source"


def test_rejects_unsupported_availability_claim() -> None:
    check = validate_grounded_answer(
        "Ce terrain est disponible.",
        "Parlez-moi de ce terrain.",
        [_chunk("Ce document présente la localisation du terrain.")],
    )

    assert check.accepted is False
    assert check.reason == "unsupported_high_risk_claim"


def test_accepts_explicit_uncertainty_about_availability() -> None:
    check = validate_grounded_answer(
        "Availability is not provided; please confirm with AFI.",
        "Is this land available?",
        [_chunk("This document presents land selection criteria.")],
    )

    assert check.accepted is True


def test_rejects_plural_unsupported_availability_claim() -> None:
    check = validate_grounded_answer(
        "Ces terrains sont disponibles.",
        "Quels terrains sont disponibles ?",
        [_chunk("Ce document présente des lots enregistrés historiquement.")],
    )

    assert check.accepted is False
    assert check.reason == "unsupported_high_risk_claim"


def test_rejects_availability_even_when_source_mentions_confirmation() -> None:
    check = validate_grounded_answer(
        "Ces terrains sont disponibles.",
        "Quels terrains sont disponibles ?",
        [_chunk("La disponibilité actuelle doit être confirmée auprès de l’AFI.")],
    )

    assert check.accepted is False
    assert check.reason == "unsupported_high_risk_claim"


def test_accepts_negative_availability_statement() -> None:
    check = validate_grounded_answer(
        "The context doesn't list available industrial lots.",
        "What lots are available?",
        [_chunk("This document presents land selection criteria.")],
    )

    assert check.accepted is True
