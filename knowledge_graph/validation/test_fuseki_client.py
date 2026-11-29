
from pathlib import Path
import sys

# Add the project root to Python's import path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.client.fuseki_client import FusekiClient


client = FusekiClient()

print("=== DALILA FUSEKI CLIENT TEST ===")

try:
    query = """
    SELECT (COUNT(*) AS ?total)
    WHERE {
        ?s ?p ?o .
    }
    """

    results = client.select(query)
    total = results[0]["total"]["value"]

    print("SELECT query: SUCCESS")
    print(f"Total triples: {total}")

    ask_query = """
    ASK {
        ?zone a <https://afi.nat.tn/ontology/dalila#IndustrialZone> .
    }
    """

    exists = client.ask(ask_query)

    print(f"ASK query: {'SUCCESS' if exists else 'FAILED'}")

    if int(total) == 156977 and exists:
        print("\nSUCCESS: Fuseki client works correctly.")
    else:
        print("\nWARNING: Unexpected results.")

except Exception as error:
    print("\nFUSEKI CLIENT TEST FAILED")
    print(error)

finally:
    client.close()
