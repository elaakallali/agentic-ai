
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef

ROOT = Path(__file__).resolve().parents[2]

ONTOLOGY_DIR = ROOT / "knowledge_graph" / "ontology"

ONTOLOGY_FILES = [
    "dalila-core.ttl",
    "dalila-geography.ttl",
    "dalila-proximity.ttl",
    "dalila-investment.ttl",
    "dalila-knowledge.ttl",
]

AFI = Namespace("https://afi.nat.tn/ontology/dalila#")
PROX = Namespace("https://afi.nat.tn/ontology/dalila-proximity#")
INV = Namespace("https://afi.nat.tn/ontology/dalila-investment#")

EXPECTED_CLASSES = [
    AFI.Place,
    AFI.IndustrialZone,
    AFI.Governorate,
    AFI.Lot,
    AFI.ActivitySector,
    AFI.ProximityFeature,
    AFI.Amenity,
    AFI.NearbyService,
    AFI.Procedure,
    AFI.Incentive,
    AFI.Organization,
    AFI.InvestmentProject,
    AFI.AFIService,
    AFI.InvestorNeed,
    AFI.InvestorReport,
    AFI.KnowledgeEntry,
    AFI.SourceDocument,
    PROX.ZoneCommodity,
]

EXPECTED_PROPERTIES = [
    AFI.containsLot,
    AFI.locatedIn,
    AFI.hasNearbyFeature,
    AFI.belongsToSector,
    AFI.considersZone,
    AFI.requiresProcedure,
    AFI.mayBenefitFrom,
    AFI.handledBy,
    AFI.providesService,
    AFI.hasNeed,
    AFI.hasReport,
    AFI.supportedBy,
    PROX.hasZoneCommodity,
    PROX.hasNearbyService,
]

print("=== DALILA COMPLETE ONTOLOGY VALIDATION ===")

graph = Graph()
errors = []

# 1. Load all ontology modules
for filename in ONTOLOGY_FILES:
    file_path = ONTOLOGY_DIR / filename

    if not file_path.exists():
        errors.append(f"Missing ontology file: {filename}")
        continue

    try:
        graph.parse(file_path, format="turtle")
        print(f"OK: Loaded {filename}")
    except Exception as error:
        errors.append(
            f"Failed to parse {filename}: {error}"
        )

# 2. Check ontology declarations
ontology_iris = [
    URIRef("https://afi.nat.tn/ontology/dalila"),
    URIRef("https://afi.nat.tn/ontology/dalila-geography"),
    URIRef("https://afi.nat.tn/ontology/dalila-proximity"),
    URIRef("https://afi.nat.tn/ontology/dalila-investment#"),
    URIRef("https://afi.nat.tn/ontology/dalila-knowledge#"),
]

for ontology_iri in ontology_iris:
    if (ontology_iri, RDF.type, OWL.Ontology) not in graph:
        errors.append(
            f"Missing ontology declaration: {ontology_iri}"
        )

# 3. Check expected classes
for class_uri in EXPECTED_CLASSES:
    if (class_uri, RDF.type, OWL.Class) not in graph:
        errors.append(f"Missing OWL class: {class_uri}")

# 4. Check expected object properties
for property_uri in EXPECTED_PROPERTIES:
    if (
        property_uri,
        RDF.type,
        OWL.ObjectProperty
    ) not in graph:
        errors.append(
            f"Missing OWL object property: {property_uri}"
        )

# 5. Check important inheritance relationships
EXPECTED_INHERITANCE = [
    (AFI.IndustrialZone, RDFS.subClassOf, AFI.Place),
    (AFI.Governorate, RDFS.subClassOf, AFI.Place),
    (AFI.Amenity, RDFS.subClassOf, AFI.ProximityFeature),
    (AFI.NearbyService, RDFS.subClassOf, AFI.ProximityFeature),
    (PROX.ZoneCommodity, RDFS.subClassOf, AFI.ProximityFeature),
]

for subject, predicate, obj in EXPECTED_INHERITANCE:
    if (subject, predicate, obj) not in graph:
        errors.append(
            f"Missing inheritance: {subject} -> {obj}"
        )

# 6. Check investment and proximity relationships
EXPECTED_SUBPROPERTIES = [
    (PROX.hasZoneCommodity, RDFS.subPropertyOf, AFI.hasNearbyFeature),
    (PROX.hasNearbyService, RDFS.subPropertyOf, AFI.hasNearbyFeature),
]

for subject, predicate, obj in EXPECTED_SUBPROPERTIES:
    if (subject, predicate, obj) not in graph:
        errors.append(
            f"Missing subproperty relationship: {subject}"
        )

# 7. Report results
print("\n=== VALIDATION SUMMARY ===")
print(f"Ontology files expected: {len(ONTOLOGY_FILES)}")
print(f"Total RDF triples: {len(graph)}")

class_count = sum(
    1 for _ in graph.subjects(RDF.type, OWL.Class)
)

object_property_count = sum(
    1 for _ in graph.subjects(RDF.type, OWL.ObjectProperty)
)

datatype_property_count = sum(
    1 for _ in graph.subjects(RDF.type, OWL.DatatypeProperty)
)

print(f"OWL classes: {class_count}")
print(f"Object properties: {object_property_count}")
print(f"Datatype properties: {datatype_property_count}")
print(f"Errors found: {len(errors)}")

if errors:
    print("\nVALIDATION FAILED")

    for error in errors:
        print("ERROR:", error)

    raise SystemExit(1)

print("\nSUCCESS: All ontology modules passed validation.")
