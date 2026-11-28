import pytest

from app.rag.retriever import retrieve


def test_retrieve_acquisition_procedure() -> None:
    results = retrieve("Quelles pièces faut-il pour la procédure d’acquisition ?", limit=2)

    assert results
    assert results[0].id == "demo-acquisition-01"
    assert results[0].score > 0
    assert "à valider par l’AFI" in results[0].reference


def test_retrieve_afi_services_in_arabic() -> None:
    results = retrieve("ما هي خدمات الوكالة؟")

    assert results
    assert results[0].id == "demo-services-01"


def test_retrieve_land_availability_in_arabic() -> None:
    results = retrieve("ما هي الأراضي المتوفرة في سوسة؟")

    assert results
    assert results[0].id == "demo-selection-01"


def test_retrieve_returns_sources_for_api() -> None:
    result = retrieve("terrain industriel près du port", limit=1)[0]

    assert result.id == "demo-selection-01"
    assert result.source_dict() == {
        "title": "Critères de recherche d’un terrain industriel",
        "reference": "Corpus Dalila de démonstration — recherche de terrain",
        "url": None,
    }


def test_unrelated_query_returns_no_result() -> None:
    assert retrieve("musique cinéma recette") == []


@pytest.mark.parametrize(
    "query",
    [
        "Welche Unterlagen brauche ich für den Antrag?",
        "Başvuru için hangi belgeler gerekiyor?",
        "What paperwork is needed to apply?",
        "ما هي الوثائق المطلوبة للاقتناء؟",
    ],
)
def test_semantic_retrieval_crosses_languages(query: str) -> None:
    results = retrieve(query, limit=1)

    assert results
    assert results[0].id == "demo-acquisition-01"


def test_semantic_retrieval_finds_land_without_exact_french_term() -> None:
    results = retrieve("Grundstück in der Nähe vom Hafen", limit=1)

    assert results
    assert results[0].id == "demo-selection-01"
