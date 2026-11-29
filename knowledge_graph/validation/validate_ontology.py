
from pathlib import Path
from rdflib import Graph, Namespace, RDF, OWL, RDFS

BASE_DIR = Path(__file__).resolve().parents[2]
ONTOLOGY_FILE = BASE_DIR / "knowledge_graph" / "ontology" / "dalila-core.ttl"

AFI = Namespace("https://afi.nat.tn/ontology/dalila#")

graph = Graph()
graph.parse(ONTOLOGY_FILE, format="turtle")

print("=== DALILA ONTOLOGY STRUCTURAL VALIDATION ===")
print(f"Triples: {len(graph)}")

# 1. Check expected classes
expected_classes = [
    "Place", "IndustrialZone", "Governorate", "Lot",
    "ActivitySector", "ProximityFeature", "Amenity",
    "NearbyService", "Procedure", "Incentive",
    "Organization", "InvestmentProject", "AFIService",
    "Conversation", "InvestorNeed", "InvestorReport",
    "KnowledgeEntry", "SourceDocument"
]

missing_classes = [
    name for name in expected_classes
    if (AFI[name], RDF.type, OWL.Class) not in graph
]

print("\n1. CLASS VALIDATION")
print(f"Expected classes: {len(expected_classes)}")
print(f"Missing classes: {missing_classes}")

# 2. Check object properties
expected_properties = [
    "containsLot", "locatedIn", "hasNearbyFeature",
    "belongsToSector", "considersZone", "requiresProcedure",
    "mayBenefitFrom", "handledBy", "providesService",
    "hasNeed", "hasReport", "supportedBy"
]

missing_properties = [
    name for name in expected_properties
    if (AFI[name], RDF.type, OWL.ObjectProperty) not in graph
]

print("\n2. OBJECT PROPERTY VALIDATION")
print(f"Expected properties: {len(expected_properties)}")
print(f"Missing properties: {missing_properties}")

# 3. Check domain and range
print("\n3. DOMAIN AND RANGE VALIDATION")

properties_without_domain = []
properties_without_range = []

for name in expected_properties:
    prop = AFI[name]

    if not list(graph.objects(prop, RDFS.domain)):
        properties_without_domain.append(name)

    if not list(graph.objects(prop, RDFS.range)):
        properties_without_range.append(name)

print("Properties without domain:", properties_without_domain)
print("Properties without range:", properties_without_range)

# 4. Check class hierarchy
print("\n4. CLASS HIERARCHY")

for child in expected_classes:
    parents = list(graph.objects(AFI[child], RDFS.subClassOf))

    for parent in parents:
        print(f"{child} -> {parent}")

# 5. Final result
checks_passed = (
    not missing_classes
    and not missing_properties
    and not properties_without_domain
    and not properties_without_range
)

print("\n=== FINAL RESULT ===")

if checks_passed:
    print("SUCCESS: All structural checks passed.")
else:
    print("WARNING: Some structural checks need attention.")
