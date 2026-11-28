
from rdflib import Literal

from knowledge_graph.client.fuseki_client import FusekiClient


class SourceRetriever:
    """Retrieve AFI source documents from the knowledge graph."""

    PREFIXES = """
    PREFIX afi: <https://afi.nat.tn/ontology/dalila#>
    PREFIX kn: <https://afi.nat.tn/ontology/dalila-knowledge#>
    """

    def __init__(self, client=None):
        self.client = client or FusekiClient()

    def search_sources(self, search_term=None, source_type=None, limit=20):

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        filters = []

        if search_term and search_term.strip():
            safe_term = Literal(search_term.strip()).n3()

            filters.append(f"""
                FILTER (
                    CONTAINS(LCASE(STR(?title)), LCASE({safe_term}))
                    ||
                    CONTAINS(LCASE(STR(?content)), LCASE({safe_term}))
                )
            """)

        if source_type and source_type.strip():
            safe_type = Literal(source_type.strip()).n3()
            filters.append(
                f"FILTER(STR(?type) = {safe_type})"
            )

        query = self.PREFIXES + f"""
        SELECT
            ?recordId
            ?type
            ?url
            ?title
            ?content
        WHERE {{
            ?source a kn:SourceDocument .

            OPTIONAL {{ ?source kn:sourceRecordId ?recordId }}
            OPTIONAL {{ ?source kn:sourceType ?type }}
            OPTIONAL {{ ?source kn:sourceUrl ?url }}
            OPTIONAL {{ ?source kn:sourceTitle ?title }}
            OPTIONAL {{ ?source kn:sourceContent ?content }}

            {' '.join(filters)}
        }}
        ORDER BY ?title
        LIMIT {limit}
        """

        bindings = self.client.select(query)

        return [
            {
                "record_id": row.get("recordId", {}).get("value"),
                "type": row.get("type", {}).get("value"),
                "url": row.get("url", {}).get("value"),
                "title": row.get("title", {}).get("value"),
                "content": row.get("content", {}).get("value"),
            }
            for row in bindings
        ]

    def close(self):
        self.client.close()
