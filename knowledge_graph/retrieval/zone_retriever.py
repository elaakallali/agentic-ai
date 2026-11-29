
import json

from knowledge_graph.client.fuseki_client import FusekiClient


class ZoneRetriever:
    """Retrieve industrial zones from Dalila's RDF knowledge graph."""

    PREFIXES = """
    PREFIX afi: <https://afi.nat.tn/ontology/dalila#>
    """

    def __init__(self, client=None):
        self.client = client or FusekiClient()

    def search_zones(self, search_term, limit=10):
        """
        Search industrial zones by:
        - Zone code
        - French name
        - Arabic name
        """

        if not isinstance(search_term, str) or not search_term.strip():
            return []

        search_term = search_term.strip()

        if not 1 <= limit <= 100:
            raise ValueError("Limit must be between 1 and 100.")

        safe_term = json.dumps(search_term, ensure_ascii=False)

        query = self.PREFIXES + f"""
        SELECT DISTINCT
            ?zone
            ?zoneCode
            ?zoneNameFr
            ?zoneNameAr
            ?governorateCode
            ?totalArea
            ?developedArea
        WHERE {{
            ?zone a afi:IndustrialZone .

            OPTIONAL {{ ?zone afi:zoneCode ?zoneCode . }}
            OPTIONAL {{ ?zone afi:zoneNameFr ?zoneNameFr . }}
            OPTIONAL {{ ?zone afi:zoneNameAr ?zoneNameAr . }}
            OPTIONAL {{ ?zone afi:governorateCode ?governorateCode . }}
            OPTIONAL {{ ?zone afi:totalArea ?totalArea . }}
            OPTIONAL {{ ?zone afi:developedArea ?developedArea . }}

            FILTER (
                CONTAINS(LCASE(STR(?zoneCode)), LCASE({safe_term}))
                ||
                CONTAINS(LCASE(STR(?zoneNameFr)), LCASE({safe_term}))
                ||
                CONTAINS(STR(?zoneNameAr), {safe_term})
            )
        }}
        ORDER BY ?zoneNameFr
        LIMIT {limit}
        """

        bindings = self.client.select(query)

        return [
            {
                "uri": row["zone"]["value"],
                "code": row.get("zoneCode", {}).get("value"),
                "name_fr": row.get("zoneNameFr", {}).get("value"),
                "name_ar": row.get("zoneNameAr", {}).get("value"),
                "governorate_code": row.get("governorateCode", {}).get("value"),
                "total_area": row.get("totalArea", {}).get("value"),
                "developed_area": row.get("developedArea", {}).get("value"),
            }
            for row in bindings
        ]

    def close(self):
        self.client.close()
