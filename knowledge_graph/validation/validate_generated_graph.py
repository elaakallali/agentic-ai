
from pathlib import Path
from rdflib import Graph, Namespace, RDF

ROOT = Path(__file__).resolve().parents[2]

AFI = Namespace("https://afi.nat.tn/ontology/dalila#")
PROX = Namespace("https://afi.nat.tn/ontology/dalila-proximity#")

GRAPH_FILE = (
    ROOT / "knowledge_graph" / "data" /
    "generated" / "afi-knowledge-graph.ttl"
)

print("=== DALILA KNOWLEDGE GRAPH VALIDATION ===")

if not GRAPH_FILE.exists():
    raise FileNotFoundError(GRAPH_FILE)

graph = Graph()
graph.parse(GRAPH_FILE, format="turtle")

print(f"\nTurtle parsing: SUCCESS")
print(f"Total triples: {len(graph)}")

# -------------------------------------------------
# 1. INDIVIDUAL COUNTS
# -------------------------------------------------

classes = {
    "Industrial zones": AFI.IndustrialZone,
    "Lots": AFI.Lot,
    "Zone commodities": PROX.ZoneCommodity,
    "Nearby services": AFI.NearbyService,
}

print("\n=== INDIVIDUAL COUNTS ===")

for label, class_uri in classes.items():
    count = len(set(graph.subjects(RDF.type, class_uri)))
    print(f"{label}: {count}")

# -------------------------------------------------
# 2. RELATIONSHIP COUNTS
# -------------------------------------------------

relationships = {
    "Zone -> Lot": AFI.containsLot,
    "Zone -> Commodity": PROX.hasZoneCommodity,
    "Zone -> Service": PROX.hasNearbyService,
}

print("\n=== RELATIONSHIP COUNTS ===")

for label, predicate in relationships.items():
    count = len(list(graph.triples((None, predicate, None))))
    print(f"{label}: {count}")

# -------------------------------------------------
# 3. RELATIONSHIP TYPE VALIDATION
# -------------------------------------------------

checks = [
    (
        "containsLot",
        AFI.containsLot,
        AFI.IndustrialZone,
        AFI.Lot
    ),
    (
        "hasZoneCommodity",
        PROX.hasZoneCommodity,
        AFI.IndustrialZone,
        PROX.ZoneCommodity
    ),
    (
        "hasNearbyService",
        PROX.hasNearbyService,
        AFI.IndustrialZone,
        AFI.NearbyService
    ),
]

print("\n=== RELATIONSHIP INTEGRITY ===")

errors = 0

for label, predicate, domain, range_class in checks:

    invalid = []

    for subject, obj in graph.subject_objects(predicate):

        subject_valid = (
            (subject, RDF.type, domain) in graph
        )

        object_valid = (
            (obj, RDF.type, range_class) in graph
        )

        if not subject_valid or not object_valid:
            invalid.append((subject, obj))

    if invalid:
        errors += len(invalid)
        print(f"FAIL: {label}: {len(invalid)} invalid links")
    else:
        print(f"OK: {label}")

# -------------------------------------------------
# 4. NULL STRING CHECK
# -------------------------------------------------

null_literals = [
    literal
    for literal in graph.objects()
    if str(literal).strip().lower() == "none"
]

print("\n=== NULL VALUE CHECK ===")

if null_literals:
    print(f"WARNING: {len(null_literals)} literal 'None' values")
else:
    print("OK: No literal 'None' values found")

# -------------------------------------------------
# 5. FINAL RESULT
# -------------------------------------------------

print("\n=== FINAL VALIDATION ===")

if errors == 0 and not null_literals:
    print("SUCCESS: Knowledge graph passed structural checks.")
else:
    print("WARNING: Issues detected. Review the results above.")
