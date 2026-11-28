
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from knowledge_graph.retrieval.nearby_service_retriever import (
    NearbyServiceRetriever
)

retriever = NearbyServiceRetriever()

print("=== DALILA NEARBY SERVICE RETRIEVER TEST ===")

try:
    zone_code = input("Enter industrial zone code: ")

    services = retriever.get_services_by_zone(zone_code)

    print(f"\nServices retrieved: {len(services)}")

    for index, service in enumerate(services, start=1):
        print(f"\n--- Service {index} ---")
        print(f"ID: {service['service_id']}")
        print(f"Category: {service['category']}")
        print(f"Name: {service['name']}")
        print(f"Distance (km): {service['distance_km']}")
        print(f"Latitude: {service['latitude']}")
        print(f"Longitude: {service['longitude']}")
        print(f"Source: {service['source']}")

    if services:
        print("\nSUCCESS: Nearby service retrieval works.")
    else:
        print("\nNo services found for this zone.")

except Exception as error:
    print("\nSERVICE RETRIEVAL FAILED:")
    print(error)

finally:
    retriever.close()
