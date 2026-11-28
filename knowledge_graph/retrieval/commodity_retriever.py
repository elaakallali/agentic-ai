
from rdflib import Literal

from knowledge_graph.client.fuseki_client import FusekiClient


class CommodityRetriever:
    """Retrieve infrastructure and commodities for an industrial zone."""

    PREFIXES = """
    PREFIX afi: <https://afi.nat.tn/ontology/dalila#>
    PREFIX prox: <https://afi.nat.tn/ontology/dalila-proximity#>
    """

    def __init__(self, client=None):
        self.client = client or FusekiClient()

    def get_commodities_by_zone(self, zone_code, limit=100):

        if not str(zone_code).strip():
            return []

        if not 1 <= limit <= 1000:
            raise ValueError("Limit must be between 1 and 1000.")

        safe_code = Literal(str(zone_code).strip()).n3()

        query = self.PREFIXES + f"""
        SELECT
            ?recordId
            ?commodityCode
            ?nameFr
            ?nameAr
            ?distance
            ?distanceUnit
            ?displayValue
        WHERE {{
            ?zone a afi:IndustrialZone ;
                  afi:zoneCode ?zoneCode .

            FILTER(STR(?zoneCode) = {safe_code})

            ?zone prox:hasZoneCommodity ?commodity .

            OPTIONAL {{ ?commodity prox:commodityRecordId ?recordId }}
            OPTIONAL {{ ?commodity prox:commodityCode ?commodityCode }}
            OPTIONAL {{ ?commodity prox:commodityNameFr ?nameFr }}
            OPTIONAL {{ ?commodity prox:commodityNameAr ?nameAr }}
            OPTIONAL {{ ?commodity prox:commodityDistance ?distance }}
            OPTIONAL {{ ?commodity prox:commodityDistanceUnit ?distanceUnit }}
            OPTIONAL {{ ?commodity prox:commodityDisplayValue ?displayValue }}
        }}
        ORDER BY ?commodityCode
        LIMIT {limit}
        """

        bindings = self.client.select(query)

        return [
            {
                "record_id": row.get("recordId", {}).get("value"),
                "commodity_code": row.get("commodityCode", {}).get("value"),
                "name_fr": row.get("nameFr", {}).get("value"),
                "name_ar": row.get("nameAr", {}).get("value"),
                "distance": row.get("distance", {}).get("value"),
                "distance_unit": row.get("distanceUnit", {}).get("value"),
                "display_value": row.get("displayValue", {}).get("value"),
            }
            for row in bindings
        ]

    def close(self):
        self.client.close()
