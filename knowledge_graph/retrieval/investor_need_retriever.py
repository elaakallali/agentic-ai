
from rdflib import Literal

from knowledge_graph.client.fuseki_client import FusekiClient


class InvestorNeedRetriever:
    """Retrieve investor requirement records from Dalila's graph."""

    PREFIXES = """
    PREFIX afi: <https://afi.nat.tn/ontology/dalila#>
    PREFIX inv: <https://afi.nat.tn/ontology/dalila-investment#>
    """

    def __init__(self, client=None):
        self.client = client or FusekiClient()

    def get_investor_needs(self, language=None, limit=50):

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        filters = []

        if language and language.strip():
            safe_language = Literal(language.strip()).n3()
            filters.append(
                f"FILTER(STR(?language) = {safe_language})"
            )

        query = self.PREFIXES + f"""
        SELECT
            ?recordId
            ?numberOfQuestions
            ?requestedArea
            ?requestedBudget
            ?language
            ?analysisDate
            ?analysisCount
            ?lastActivity
        WHERE {{
            ?need a afi:InvestorNeed .

            OPTIONAL {{ ?need inv:needRecordId ?recordId }}
            OPTIONAL {{ ?need inv:numberOfQuestions ?numberOfQuestions }}
            OPTIONAL {{ ?need inv:requestedArea ?requestedArea }}
            OPTIONAL {{ ?need inv:requestedBudgetAmount ?requestedBudget }}
            OPTIONAL {{ ?need inv:preferredLanguage ?language }}
            OPTIONAL {{ ?need inv:analysisDate ?analysisDate }}
            OPTIONAL {{ ?need inv:analysisCount ?analysisCount }}
            OPTIONAL {{ ?need inv:lastActivityDate ?lastActivity }}

            {' '.join(filters)}
        }}
        ORDER BY DESC(?lastActivity)
        LIMIT {limit}
        """

        bindings = self.client.select(query)

        return [
            {
                "record_id": row.get("recordId", {}).get("value"),
                "number_of_questions": row.get("numberOfQuestions", {}).get("value"),
                "requested_area": row.get("requestedArea", {}).get("value"),
                "requested_budget": row.get("requestedBudget", {}).get("value"),
                "language": row.get("language", {}).get("value"),
                "analysis_date": row.get("analysisDate", {}).get("value"),
                "analysis_count": row.get("analysisCount", {}).get("value"),
                "last_activity": row.get("lastActivity", {}).get("value"),
            }
            for row in bindings
        ]

    def close(self):
        self.client.close()
