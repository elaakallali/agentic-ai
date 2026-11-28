
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.retrieval.lot_retriever import LotRetriever

retriever = LotRetriever()

print("=== DALILA LOT RETRIEVER TEST ===")

try:
    zone_code = input("Enter industrial zone code: ")

    lots = retriever.get_lots_by_zone(zone_code)

    print(f"\nLots retrieved: {len(lots)}")

    for index, lot in enumerate(lots, start=1):
        print(f"\n--- Lot {index} ---")
        print(f"ID: {lot['lot_id']}")
        print(f"Number: {lot['lot_number']}")
        print(f"Area: {lot['subdivision_area']}")
        print(f"Sold area: {lot['sold_area']}")
        print(f"Nature code: {lot['nature_code']}")
        print(f"State code: {lot['state_code']}")
        print(f"Initial state: {lot['initial_state_code']}")

    if lots:
        print("\nSUCCESS: Lot retrieval works.")
    else:
        print("\nNo lots found for this zone.")

except Exception as error:
    print("\nLOT RETRIEVAL FAILED:")
    print(error)

finally:
    retriever.close()
