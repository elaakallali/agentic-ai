"""Privacy filters applied before data leaves the Dalila backend."""

import re

EMAIL_RE = re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+", re.IGNORECASE)

RNE_RE = re.compile(
    r"\b(?:rne|registre\s+national\s+des\s+entreprises)\s*(?:est|is)?\s*[:#=-]?\s*"
    r"[a-z0-9][a-z0-9/.-]{3,24}",
    re.IGNORECASE,
)
CIN_RE = re.compile(
    r"\b(?:cin|carte\s+d['’]identit[eé]|identity\s+card)\s*(?:est|is)?\s*"
    r"[:#=-]?\s*\d{8}\b",
    re.IGNORECASE,
)
LABELED_PHONE_RE = re.compile(
    r"(?:t[eé]l(?:[eé]phone)?|phone|mobile|whatsapp|telefon(?:nummer)?|"
    r"telefon\s+numaras[ıi]|cep\s+telefonu|هاتف|الهاتف|رقم\s+الهاتف|تلفون)"
    r"\s*[:#=-]?\s*(?:\+?\d[\d\s().-]{5,20}\d)",
    re.IGNORECASE,
)
INTERNATIONAL_PHONE_RE = re.compile(
    r"(?<![\w+])\+(?:\d[\s().-]?){7,15}(?!\d)"
)
TUNISIAN_PHONE_RE = re.compile(
    r"(?<!\d)(?:\+?216[\s.-]?)?(?:[24579]\d{1}[\s.-]?\d{3}[\s.-]?\d{3})(?!\d)"
)
SENSITIVE_EIGHT_DIGITS_RE = re.compile(r"(?<!\d)\d{8}(?!\d)")

DECLARED_NAME_RE = re.compile(
    r"\b(?:je\s+m['’]appelle|mon\s+nom\s+est|my\s+name\s+is|ich\s+hei(?:ß|ss)e|"
    r"ad[ıi]m|اسمي)\s+[^,.;!?\n]{2,80}",
    re.IGNORECASE,
)
DECLARED_ADDRESS_RE = re.compile(
    r"\b(?:mon\s+adresse\s+est|adresse|my\s+address\s+is|العنوان)\s*[:#=-]?\s*"
    r"[^;!?\n]{4,120}",
    re.IGNORECASE,
)


def anonymize_text(text: str) -> str:
    """Replace common personal identifiers with stable neutral placeholders.

    The function is deliberately deterministic so the same protected input can
    be logged and tested without retaining the original personal data.
    """
    anonymized = text
    replacements = (
        (EMAIL_RE, "[EMAIL]"),
        (RNE_RE, "[RNE]"),
        (CIN_RE, "[CIN]"),
        (LABELED_PHONE_RE, "[TELEPHONE]"),
        (INTERNATIONAL_PHONE_RE, "[TELEPHONE]"),
        (TUNISIAN_PHONE_RE, "[TELEPHONE]"),
        (SENSITIVE_EIGHT_DIGITS_RE, "[IDENTIFIANT]"),
        (DECLARED_NAME_RE, "[NOM]"),
        (DECLARED_ADDRESS_RE, "[ADRESSE]"),
    )
    for pattern, placeholder in replacements:
        anonymized = pattern.sub(placeholder, anonymized)
    return anonymized
