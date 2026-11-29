"""Rule-based extraction of industrial-land search criteria."""

import re
from dataclasses import asdict, dataclass


@dataclass(frozen=True, slots=True)
class SearchCriteria:
    surface_m2: int | None = None
    sector: str | None = None
    governorate: str | None = None
    near: str | None = None

    def to_dict(self) -> dict[str, int | str | None]:
        return asdict(self)


SECTOR_MARKERS: dict[str, tuple[str, ...]] = {
    "agroalimentaire": (
        "agroalimentaire",
        "agro-alimentaire",
        "food processing",
        "صناعات غذائية",
        "الصناعات الغذائية",
        "للصناعات الغذائية",
        "غذائية",
    ),
    "textile": ("textile", "clothing", "habillement", "نسيج", "ملابس"),
    "mecanique": ("mécanique", "mecanique", "mechanical", "ميكانيك"),
    "electronique": ("électronique", "electronique", "electronics", "إلكتروني"),
    "pharmaceutique": ("pharmaceutique", "pharmaceutical", "أدوية"),
    "logistique": ("logistique", "logistics", "لوجستيك"),
}

GOVERNORATE_MARKERS: dict[str, tuple[str, ...]] = {
    "Ariana": ("ariana", "أريانة"),
    "Ben Arous": ("ben arous", "بن عروس"),
    "Bizerte": ("bizerte", "بنزرت"),
    "Gabes": ("gabès", "gabes", "9abes", "قابس"),
    "Kairouan": ("kairouan", "9airouan", "9ayrawen", "القيروان"),
    "Manouba": ("manouba", "منوبة"),
    "Monastir": ("monastir", "المنستير"),
    "Nabeul": ("nabeul", "nabel", "نابل"),
    "Sfax": ("sfax", "sfe9s", "صفاقس"),
    "Sousse": ("sousse", "soussa", "sousa", "susa", "سوسة"),
    "Tunis": ("tunis", "tounes", "تونس"),
    "Zaghouan": ("zaghouan", "زغوان"),
}

PROXIMITY_MARKERS: dict[str, tuple[str, ...]] = {
    "port": ("port", "ميناء", "الميناء", "marsa"),
    "airport": ("aéroport", "aeroport", "airport", "مطار", "المطار"),
    "highway": ("autoroute", "highway", "طريق سيارة"),
    "station": ("gare", "station", "محطة"),
}

SURFACE_RE = re.compile(
    r"(?P<value>\d{1,3}(?:[ .,_]\d{3})+|\d+)\s*"
    r"(?P<unit>m(?:²|2)|mètre(?:s)?\s*carré(?:s)?|meter(?:s)?|م(?:²|2)|متر(?:ا|ًا)?\s*مربع)",
    re.IGNORECASE,
)


def _find_marker(text: str, groups: dict[str, tuple[str, ...]]) -> str | None:
    for canonical, markers in groups.items():
        if any(
            re.search(rf"(?<!\w){re.escape(marker)}(?!\w)", text)
            for marker in markers
        ):
            return canonical
    return None


def _extract_surface(text: str) -> int | None:
    match = SURFACE_RE.search(text)
    if not match:
        return None
    digits = re.sub(r"\D", "", match.group("value"))
    return int(digits) if digits else None


def extract_search_criteria(text: str) -> SearchCriteria:
    """Extract normalized filters from a multilingual user message."""
    normalized = " ".join(text.casefold().split())
    return SearchCriteria(
        surface_m2=_extract_surface(normalized),
        sector=_find_marker(normalized, SECTOR_MARKERS),
        governorate=_find_marker(normalized, GOVERNORATE_MARKERS),
        near=_find_marker(normalized, PROXIMITY_MARKERS),
    )
