from app.api.routes.chat import ensure_afi_confirmation


def test_adds_localized_afi_confirmation_when_lots_are_returned() -> None:
    message = ensure_afi_confirmation(
        "Fhemt talabek.",
        "tn-latn",
        has_lots=True,
    )

    assert "lezem tet2akked mel AFI" in message


def test_does_not_add_confirmation_without_lots() -> None:
    message = ensure_afi_confirmation(
        "Voici la procédure demandée.",
        "fr",
        has_lots=False,
    )

    assert message == "Voici la procédure demandée."


def test_does_not_duplicate_existing_confirmation() -> None:
    original = (
        "Résultats enregistrés.\n\n"
        "La disponibilité actuelle de ces lots doit être confirmée auprès de l’AFI."
    )

    assert ensure_afi_confirmation(original, "fr", has_lots=True) == original
