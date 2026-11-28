from pathlib import Path
from rdflib import Graph, Namespace, RDF

ROOT = Path(__file__).resolve().parents[2]

GRAPH_FILE = (
    ROOT / "knowledge_graph" / "data" /
    "generated" / "afi-knowledge-graph.ttl"
)

AFI = Namespace("https://afi.nat.tn/ontology/dalila#")
PROX = Namespace("https://afi.nat.tn/ontology/dalila-proximity#")

graph = Graph()
graph.parse(GRAPH_FILE, format="turtle")

print("=== DALILA SERVICE RDF INSPECTION ===")

# 1. Count service individuals
services = set(graph.subjects(RDF.type, AFI.NearbyService))
print(f"\nNearby service individuals: {len(services)}")

# 2. Inspect properties attached to one service
if services:
    service = next(iter(services))

    print(f"\nSample service: {service}")
    print("\nProperties:")

    for predicate, obj in graph.predicate_objects(service):
        print(f"{predicate} -> {obj}")

# 3. Inspect service-related predicates
print("\n=== SERVICE PREDICATES ===")

for predicate in sorted(set(graph.predicates())):
    if "service" in str(predicate).lower():
        print(predicate)

# 4. Check the zone-to-service relationship
links = list(graph.triples((None, PROX.hasNearbyService, None)))

print(f"\nZone-to-service links: {len(links)}")

if links:
    zone, predicate, service = links[0]

    print("\nSample relationship:")
    print(f"Zone: {zone}")
    print(f"Service: {service}")

    print("\nZone properties:")
    for p, o in graph.predicate_objects(zone):
        print(f"{p} -> {o}")

    print("\nLinked service properties:")
    for p, o in graph.predicate_objects(service):
        print(f"{p} -> {o}")

print("\n=== INSPECTION COMPLETED ===")