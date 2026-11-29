
from pathlib import Path

from rdflib import (
    Graph,
    Namespace,
    URIRef,
    RDF,
    RDFS,
    OWL,
    XSD,
)

# ---------------------------------------------------------
# 1. PROJECT CONFIGURATION
# ---------------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]
ONTOLOGY_DIR = ROOT / "knowledge_graph" / "ontology"

AFI = Namespace("https://afi.nat.tn/ontology/dalila#")
KN = Namespace("https://afi.nat.tn/ontology/dalila-knowledge#")

KN_ONTOLOGY = URIRef(
    "https://afi.nat.tn/ontology/dalila-knowledge#"
)

CORE_ONTOLOGY = URIRef(
    "https://afi.nat.tn/ontology/dalila"
)

FILES = [
    ONTOLOGY_DIR / "dalila-core.ttl",
    ONTOLOGY_DIR / "dalila-knowledge.ttl",
]

# ---------------------------------------------------------
# 2. EXPECTED ONTOLOGY ELEMENTS
# ---------------------------------------------------------

EXPECTED_CLASSES = [
    KN.KnowledgeEntry,
    KN.SourceDocument,
]

EXPECTED_OBJECT_PROPERTIES = [
    KN.supportedBy,
]

EXPECTED_DATATYPE_PROPERTIES = {
    KN.knowledgeRecordId: XSD.integer,
    KN.questionText: XSD.string,
    KN.answerText: XSD.string,
    KN.keywords: XSD.string,
    KN.language: XSD.string,
    KN.directAnswer: XSD.boolean,
    KN.isActive: XSD.boolean,
    KN.usageCount: XSD.integer,
    KN.createdAt: XSD.dateTime,
    KN.updatedAt: XSD.dateTime,
    KN.sourceRecordId: XSD.integer,
    KN.sourceType: XSD.string,
    KN.sourceUrl: XSD.anyURI,
    KN.sourceTitle: XSD.string,
    KN.sourceContent: XSD.string,
    KN.sourceCreatedAt: XSD.dateTime,
    KN.sourceUpdatedAt: XSD.dateTime,
}

# ---------------------------------------------------------
# 3. VALIDATION
# ---------------------------------------------------------

print("=== DALILA KNOWLEDGE ONTOLOGY VALIDATION ===")

graph = Graph()
errors = []

# Load ontology files
for file_path in FILES:

    if not file_path.exists():
        errors.append(f"Missing file: {file_path.name}")
        continue

    try:
        graph.parse(file_path, format="turtle")
        print(f"OK: Loaded {file_path.name}")

    except Exception as error:
        errors.append(
            f"Parsing error in {file_path.name}: {error}"
        )

# ---------------------------------------------------------
# 4. ONTOLOGY DECLARATION AND IMPORT
# ---------------------------------------------------------

if (
    KN_ONTOLOGY,
    RDF.type,
    OWL.Ontology
) not in graph:

    errors.append("Knowledge ontology declaration missing.")

if (
    KN_ONTOLOGY,
    OWL.imports,
    CORE_ONTOLOGY
) not in graph:

    errors.append("Core ontology import missing.")

# ---------------------------------------------------------
# 5. CLASS VALIDATION
# ---------------------------------------------------------

for class_uri in EXPECTED_CLASSES:

    if (
        class_uri,
        RDF.type,
        OWL.Class
    ) not in graph:

        errors.append(
            f"Missing OWL class: {class_uri}"
        )

# Check inheritance
EXPECTED_INHERITANCE = [
    (KN.KnowledgeEntry, AFI.KnowledgeEntry),
    (KN.SourceDocument, AFI.SourceDocument),
]

for class_uri, parent_uri in EXPECTED_INHERITANCE:

    if (
        class_uri,
        RDFS.subClassOf,
        parent_uri
    ) not in graph:

        errors.append(
            f"Missing inheritance: {class_uri}"
        )

# ---------------------------------------------------------
# 6. OBJECT PROPERTY VALIDATION
# ---------------------------------------------------------

for property_uri in EXPECTED_OBJECT_PROPERTIES:

    if (
        property_uri,
        RDF.type,
        OWL.ObjectProperty
    ) not in graph:

        errors.append(
            f"Missing object property: {property_uri}"
        )

# Check supportedBy relationship
if (
    KN.supportedBy,
    RDFS.subPropertyOf,
    AFI.supportedBy
) not in graph:

    errors.append(
        "supportedBy subproperty relationship missing."
    )

# ---------------------------------------------------------
# 7. DATATYPE PROPERTY VALIDATION
# ---------------------------------------------------------

for property_uri, expected_range in EXPECTED_DATATYPE_PROPERTIES.items():

    if (
        property_uri,
        RDF.type,
        OWL.DatatypeProperty
    ) not in graph:

        errors.append(
            f"Missing datatype property: {property_uri}"
        )
        continue

    if (
        property_uri,
        RDFS.range,
        expected_range
    ) not in graph:

        errors.append(
            f"Incorrect or missing datatype range: {property_uri}"
        )

# ---------------------------------------------------------
# 8. VALIDATION SUMMARY
# ---------------------------------------------------------

class_count = sum(
    1 for _ in graph.subjects(RDF.type, OWL.Class)
)

object_property_count = sum(
    1 for _ in graph.subjects(RDF.type, OWL.ObjectProperty)
)

datatype_property_count = sum(
    1 for _ in graph.subjects(RDF.type, OWL.DatatypeProperty)
)

print("\n=== VALIDATION SUMMARY ===")

print(f"Total RDF triples: {len(graph)}")
print(f"OWL classes found: {class_count}")
print(f"Object properties found: {object_property_count}")
print(f"Datatype properties found: {datatype_property_count}")

print(f"Errors found: {len(errors)}")

if errors:

    print("\nVALIDATION FAILED")

    for error in errors:
        print("ERROR:", error)

    raise SystemExit(1)

print("\nSUCCESS: Knowledge ontology passed validation.")
