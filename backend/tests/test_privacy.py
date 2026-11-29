import pytest

from app.agent.privacy import anonymize_text


@pytest.mark.parametrize(
    ("message", "secret", "placeholder"),
    [
        ("Mon email est investisseur@example.com", "investisseur@example.com", "[EMAIL]"),
        ("Téléphone : +216 22 123 456", "+216 22 123 456", "[TELEPHONE]"),
        ("Phone: +1 (202) 555-0147", "+1 (202) 555-0147", "[TELEPHONE]"),
        ("Telefon: 0151 12345678", "0151 12345678", "[TELEPHONE]"),
        ("Telefon numarası: 0532 123 4567", "0532 123 4567", "[TELEPHONE]"),
        ("رقم الهاتف: 0555 123 456", "0555 123 456", "[TELEPHONE]"),
        ("هاتفي +213 555 123 456", "+213 555 123 456", "[TELEPHONE]"),
        ("Contact: +218 91 234 5678", "+218 91 234 5678", "[TELEPHONE]"),
        ("Mon CIN : 12345678", "12345678", "[CIN]"),
        ("RNE TN-B-1234567", "TN-B-1234567", "[RNE]"),
        ("Je m’appelle Ahmed Ben Ali.", "Ahmed Ben Ali", "[NOM]"),
        ("Mon adresse est 12 rue de Tunis, Ariana", "12 rue de Tunis", "[ADRESSE]"),
        ("My name is John Smith, I need land", "John Smith", "[NOM]"),
        ("اسمي محمد وأبحث عن أرض", "محمد وأبحث عن أرض", "[NOM]"),
    ],
)
def test_anonymize_personal_data(message: str, secret: str, placeholder: str) -> None:
    result = anonymize_text(message)

    assert secret not in result
    assert placeholder in result


def test_business_numbers_are_preserved() -> None:
    message = "Je cherche 3000 m² avec un budget de 250000 DT en 2026."

    assert anonymize_text(message) == message


@pytest.mark.parametrize(
    "message",
    [
        "Surface 3000 m²",
        "Budget 250000 DT",
        "50 emplois",
        "Projet prévu en 2026",
    ],
)
def test_unlabeled_business_numbers_are_not_treated_as_phones(message: str) -> None:
    assert anonymize_text(message) == message


def test_unlabeled_eight_digit_identifier_is_protected() -> None:
    assert anonymize_text("Mon identifiant est 12345678") == (
        "Mon identifiant est [IDENTIFIANT]"
    )
