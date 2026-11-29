
from rdflib import Literal

from knowledge_graph.client.fuseki_client import FusekiClient


class NearbyServiceRetriever:
    """Retrieve nearby services associated with an industrial zone."""

    PREFIXES = """
    PREFIX afi: <https://afi.nat.tn/ontology/dalila#>
    PREFIX prox: <https://afi.nat.tn/ontology/dalila-proximity#>
    """

    def __init__(self, client=None):
        self.client = client or FusekiClient()

    def get_services_by_zone(self, zone_code, limit=100):

        if not str(zone_code).strip():
            return []

        if not 1 <= limit <= 1000:
            raise ValueError("Limit must be between 1 and 1000.")

        safe_code = Literal(str(zone_code).strip()).n3()

        query = self.PREFIXES + f"""
        SELECT
            ?serviceId
            ?category
            ?name
            ?distance
            ?latitude
            ?longitude
            ?source
            ?manual
        WHERE {{
            ?zone a afi:IndustrialZone ;
                  afi:zoneCode ?zoneCode .

            FILTER(STR(?zoneCode) = {safe_code})

            ?zone prox:hasNearbyService ?service .

            OPTIONAL {{ ?service prox:serviceRecordId ?serviceId }}
            OPTIONAL {{ ?service prox:serviceCategory ?category }}
            OPTIONAL {{ ?service prox:serviceName ?name }}
            OPTIONAL {{ ?service prox:serviceDistanceKm ?distance }}
            OPTIONAL {{ ?service prox:serviceLatitude ?latitude }}
            OPTIONAL {{ ?service prox:serviceLongitude ?longitude }}
            OPTIONAL {{ ?service prox:serviceSource ?source }}
            OPTIONAL {{ ?service prox:serviceManualFlag ?manual }}
        }}
        ORDER BY ?distance
        LIMIT {limit}
        """

        bindings = self.client.select(query)

        return [
            {
                "service_id": row.get("serviceId", {}).get("value"),
                "category": row.get("category", {}).get("value"),
                "name": row.get("name", {}).get("value"),
                "distance_km": row.get("distance", {}).get("value"),
                "latitude": row.get("latitude", {}).get("value"),
                "longitude": row.get("longitude", {}).get("value"),
                "source": row.get("source", {}).get("value"),
                "manual": row.get("manual", {}).get("value"),
            }
            for row in bindings
        ]

    def close(self):
        self.client.close()
