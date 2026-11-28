
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.retrieval.retrieval_engine import (
    DalilaRetrievalEngine
)

engine = DalilaRetrievalEngine()

print("=== DALILA UNIFIED RETRIEVAL ENGINE ===")

try:
    print("\n1. Testing industrial zones...")
    zones = engine.search("zones", search_term="930301")
    print(f"Zones found: {len(zones)}")

    print("\n2. Testing industrial lots...")
    lots = engine.search("lots", zone_code="930301", limit=10)
    print(f"Lots found: {len(lots)}")

    print("\n3. Testing nearby services...")
    services = engine.search(
        "services", zone_code="930301", limit=10
    )
    print(f"Services found: {len(services)}")

    print("\n4. Testing zone commodities...")
    commodities = engine.search(
        "commodities", zone_code="930301", limit=10
    )
    print(f"Commodities found: {len(commodities)}")

    print("\n5. Testing knowledge...")
    knowledge = engine.search(
        "knowledge", limit=10
    )
    print(f"Knowledge entries found: {len(knowledge)}")

    print("\n6. Testing investor needs...")
    needs = engine.search(
        "investor_needs", limit=10
    )
    print(f"Investor needs found: {len(needs)}")

    print("\n7. Testing source documents...")
    sources = engine.search(
        "sources", limit=10
    )
    print(f"Source documents found: {len(sources)}")

    print("\nSUCCESS: All retrieval routes executed.")

except Exception as error:
    print("\nRETRIEVAL ENGINE FAILED:")
    print(error)

finally:
    engine.close()
