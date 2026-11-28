
from knowledge_graph.client.fuseki_client import FusekiClient


class LotRetriever:
    """Retrieve industrial lots belonging to an industrial zone."""

    PREFIXES = """
    PREFIX afi: <https://afi.nat.tn/ontology/dalila#>
    """

    def __init__(self, client=None):
        self.client = client or FusekiClient()

    def get_lots_by_zone(self, zone_code, limit=100):
        if not str(zone_code).strip():
            return []

        if not 1 <= limit <= 1000:
            raise ValueError("Limit must be between 1 and 1000.")

        zone_code = str(zone_code).strip()

        # Escape user input safely for a SPARQL string literal.
        from rdflib import Literal
        safe_code = Literal(zone_code).n3()

        query = self.PREFIXES + f"""
        SELECT
            ?lotId
            ?lotNumber
            ?subdivisionArea
            ?soldArea
            ?lotNatureCode
            ?lotStateCode
            ?lotInitialStateCode
            ?lotContractDate
            ?lotContractReference
        WHERE {{
            ?zone a afi:IndustrialZone ;
                  afi:zoneCode ?zoneCode .

            FILTER(STR(?zoneCode) = {safe_code})

            ?zone afi:containsLot ?lot .

            OPTIONAL {{ ?lot afi:lotId ?lotId }}
            OPTIONAL {{ ?lot afi:lotNumber ?lotNumber }}
            OPTIONAL {{ ?lot afi:subdivisionArea ?subdivisionArea }}
            OPTIONAL {{ ?lot afi:soldArea ?soldArea }}
            OPTIONAL {{ ?lot afi:lotNatureCode ?lotNatureCode }}
            OPTIONAL {{ ?lot afi:lotStateCode ?lotStateCode }}
            OPTIONAL {{ ?lot afi:lotInitialStateCode ?lotInitialStateCode }}
            OPTIONAL {{ ?lot afi:lotContractDate ?lotContractDate }}
            OPTIONAL {{ ?lot afi:lotContractReference ?lotContractReference }}
        }}
        ORDER BY ?lotNumber
        LIMIT {limit}
        """

        results = self.client.select(query)

        return [
            {
                "lot_id": row.get("lotId", {}).get("value"),
                "lot_number": row.get("lotNumber", {}).get("value"),
                "subdivision_area": row.get("subdivisionArea", {}).get("value"),
                "sold_area": row.get("soldArea", {}).get("value"),
                "nature_code": row.get("lotNatureCode", {}).get("value"),
                "state_code": row.get("lotStateCode", {}).get("value"),
                "initial_state_code": row.get("lotInitialStateCode", {}).get("value"),
                "contract_date": row.get("lotContractDate", {}).get("value"),
                "contract_reference": row.get("lotContractReference", {}).get("value"),
            }
            for row in results
        ]

    def close(self):
        self.client.close()
