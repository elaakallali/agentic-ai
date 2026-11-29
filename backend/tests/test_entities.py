import pytest

from app.agent.entities import SearchCriteria, extract_search_criteria


def test_extract_demo_scenario() -> None:
    criteria = extract_search_criteria(
        "N7eb na3mel usine agroalimentaire, nlawwej 3la terrain 3000 m² 9rib lel port."
    )

    assert criteria == SearchCriteria(
        surface_m2=3000,
        sector="agroalimentaire",
        governorate=None,
        near="port",
    )


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        (
            "Je cherche 2 500 m2 à Bizerte près du port pour une usine textile",
            SearchCriteria(2500, "textile", "Bizerte", "port"),
        ),
        (
            "Find 1200 meters in Sfax near the airport for logistics",
            SearchCriteria(1200, "logistique", "Sfax", "airport"),
        ),
        (
            "أبحث عن 4000 متر مربع في سوسة قرب المطار للصناعات الغذائية",
            SearchCriteria(4000, "agroalimentaire", "Sousse", "airport"),
        ),
        (
            "Terrain à Zaghouan proche de l'autoroute",
            SearchCriteria(None, None, "Zaghouan", "highway"),
        ),
    ],
)
def test_extract_multilingual_criteria(message: str, expected: SearchCriteria) -> None:
    assert extract_search_criteria(message) == expected


def test_unknown_criteria_are_none() -> None:
    assert extract_search_criteria("Je cherche un terrain") == SearchCriteria()


@pytest.mark.parametrize("alias", ["soussa", "sousa", "susa"])
def test_extracts_sousse_arabizi_variants(alias: str) -> None:
    criteria = extract_search_criteria(f"chneya les terrains fi {alias}?")

    assert criteria.governorate == "Sousse"


def test_criteria_can_be_serialized() -> None:
    assert SearchCriteria(surface_m2=3000, near="port").to_dict() == {
        "surface_m2": 3000,
        "sector": None,
        "governorate": None,
        "near": "port",
    }
