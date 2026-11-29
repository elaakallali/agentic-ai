import app.rag.knowledge_graph as kg_module
from app.agent.orchestrator import analyze_message
from app.rag.knowledge_graph import retrieve_from_knowledge_graph, retrieve_knowledge_graph


class FakeEngine:
    def __init__(self, client=None):
        self.zones = self
        self.lots = self
        self.knowledge = self
        self.closed = False

    def search_zones(self, search_term, limit=3):
        return [{"code": "931401", "name_fr": "SOUSSE", "total_area": "42"}]

    def get_lots_by_zone(self, zone_code, limit=5):
        return [{"lot_id": "1", "lot_number": "A1", "subdivision_area": "2000"}]

    def search_knowledge(self, search_term=None, language=None, limit=3):
        return []

    def close(self):
        self.closed = True


class BrokenEngine(FakeEngine):
    def search_zones(self, search_term, limit=3):
        raise kg_module.requests.ConnectionError("Fuseki unavailable")


def test_graph_zones_are_converted_to_grounding_chunks(monkeypatch) -> None:
    monkeypatch.setattr(kg_module, "DalilaRetrievalEngine", FakeEngine)
    chunks = retrieve_from_knowledge_graph(
        "Quels terrains sont disponibles à Sousse ?",
        analyze_message("Quels terrains sont disponibles à Sousse ?", "fr"),
    )

    assert chunks
    assert chunks[0].reference == "KG:zone:931401"
    assert "2000" in chunks[0].content
    assert "code état" not in chunks[0].content
    assert "disponibilité actuelle doit être confirmée" in chunks[0].content


def test_graph_lots_are_converted_to_api_results(monkeypatch) -> None:
    monkeypatch.setattr(kg_module, "DalilaRetrievalEngine", FakeEngine)
    result = retrieve_knowledge_graph(
        "chneya les terrains fi soussa?",
        analyze_message("chneya les terrains fi soussa?", "tn-latn"),
    )

    assert len(result.lots) == 1
    assert result.lots[0].zone_id == "931401"
    assert result.lots[0].zone_name == "SOUSSE"
    assert result.lots[0].surface_m2 == 2000
    assert result.lots[0].status == "unverified"


def test_fuseki_failure_returns_empty_fallback(monkeypatch) -> None:
    monkeypatch.setattr(kg_module, "DalilaRetrievalEngine", BrokenEngine)
    chunks = retrieve_from_knowledge_graph(
        "terrain à Sousse",
        analyze_message("terrain à Sousse", "fr"),
    )

    assert chunks == []


def test_semantic_results_are_used_for_procedure_questions(monkeypatch) -> None:
    monkeypatch.setattr(kg_module, "DalilaRetrievalEngine", FakeEngine)
    monkeypatch.setattr(
        kg_module,
        "_search_semantically",
        lambda query, limit: [
            kg_module.RetrievedChunk(
                id="semantic-1",
                title="Procédure d’acquisition",
                content="Déposer une demande auprès de l’AFI.",
                reference="KG:knowledge:1:semantic",
                url=None,
                score=88,
            )
        ],
    )

    chunks = retrieve_from_knowledge_graph(
        "Chneya el wra9 bech na3mel demande ?",
        analyze_message("Chneya el wra9 bech na3mel demande ?", "tn-latn"),
    )

    assert chunks[0].reference.endswith(":semantic")
