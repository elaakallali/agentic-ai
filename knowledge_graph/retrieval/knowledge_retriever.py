
from rdflib import Literal

from knowledge_graph.client.fuseki_client import FusekiClient


class KnowledgeRetriever:
    """Retrieve existing AFI knowledge entries."""

    PREFIXES = """
    PREFIX afi: <https://afi.nat.tn/ontology/dalila#>
    PREFIX kn: <https://afi.nat.tn/ontology/dalila-knowledge#>
    """

    def __init__(self, client=None):
        self.client = client or FusekiClient()

    def search_knowledge(self, search_term=None, language=None, limit=20):

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        filters = ["?entry kn:isActive true ."]

        if search_term and search_term.strip():
            safe_term = Literal(search_term.strip()).n3()
            filters.append(f"""
                FILTER (
                    CONTAINS(LCASE(STR(?question)), LCASE({safe_term}))
                    ||
                    CONTAINS(LCASE(STR(?answer)), LCASE({safe_term}))
                    ||
                    CONTAINS(LCASE(STR(?keywords)), LCASE({safe_term}))
                )
            """)

        if language and language.strip():
            safe_language = Literal(language.strip()).n3()
            filters.append(
                f"FILTER(STR(?language) = {safe_language})"
            )

        query = self.PREFIXES + f"""
        SELECT
            ?recordId
            ?question
            ?answer
            ?keywords
            ?language
            ?directAnswer
            ?usageCount
        WHERE {{
            ?entry a kn:KnowledgeEntry .

            OPTIONAL {{ ?entry kn:knowledgeRecordId ?recordId }}
            OPTIONAL {{ ?entry kn:questionText ?question }}
            OPTIONAL {{ ?entry kn:answerText ?answer }}
            OPTIONAL {{ ?entry kn:keywords ?keywords }}
            OPTIONAL {{ ?entry kn:language ?language }}
            OPTIONAL {{ ?entry kn:directAnswer ?directAnswer }}
            OPTIONAL {{ ?entry kn:usageCount ?usageCount }}

            {' '.join(filters)}
        }}
        ORDER BY DESC(?usageCount)
        LIMIT {limit}
        """

        bindings = self.client.select(query)

        return [
            {
                "id": row.get("recordId", {}).get("value"),
                "question": row.get("question", {}).get("value"),
                "answer": row.get("answer", {}).get("value"),
                "keywords": row.get("keywords", {}).get("value"),
                "language": row.get("language", {}).get("value"),
                "direct_answer": row.get("directAnswer", {}).get("value"),
                "usage_count": row.get("usageCount", {}).get("value"),
            }
            for row in bindings
        ]

    def close(self):
        self.client.close()
