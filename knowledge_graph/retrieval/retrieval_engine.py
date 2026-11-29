
from knowledge_graph.retrieval.zone_retriever import ZoneRetriever
from knowledge_graph.retrieval.lot_retriever import LotRetriever
from knowledge_graph.retrieval.nearby_service_retriever import (
    NearbyServiceRetriever
)
from knowledge_graph.retrieval.commodity_retriever import CommodityRetriever
from knowledge_graph.retrieval.knowledge_retriever import KnowledgeRetriever
from knowledge_graph.retrieval.investor_need_retriever import (
    InvestorNeedRetriever
)
from knowledge_graph.retrieval.source_retriever import SourceRetriever


class DalilaRetrievalEngine:
    """Unified entry point for Dalila's knowledge graph retrieval."""

    def __init__(self, client=None):
        self.zones = ZoneRetriever(client)
        self.lots = LotRetriever(client)
        self.services = NearbyServiceRetriever(client)
        self.commodities = CommodityRetriever(client)
        self.knowledge = KnowledgeRetriever(client)
        self.investor_needs = InvestorNeedRetriever(client)
        self.sources = SourceRetriever(client)

    def search(self, category, **kwargs):
        """Route a retrieval request to the appropriate module."""

        routes = {
            "zones": self.zones.search_zones,
            "lots": self.lots.get_lots_by_zone,
            "services": self.services.get_services_by_zone,
            "commodities": self.commodities.get_commodities_by_zone,
            "knowledge": self.knowledge.search_knowledge,
            "investor_needs": self.investor_needs.get_investor_needs,
            "sources": self.sources.search_sources,
        }

        if category not in routes:
            raise ValueError(
                f"Unknown category '{category}'. "
                f"Available categories: {', '.join(routes)}"
            )

        return routes[category](**kwargs)

    def close(self):
        """Close all HTTP clients."""

        self.zones.close()
        self.lots.close()
        self.services.close()
        self.commodities.close()
        self.knowledge.close()
        self.investor_needs.close()
        self.sources.close()
