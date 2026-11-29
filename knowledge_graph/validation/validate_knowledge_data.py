
from pathlib import Path

from rdflib import Graph, Namespace, RDF, Literal, XSD

ROOT = Path(__file__).resolve().parents[2]

GRAPH_FILE = (
    ROOT / "knowledge_graph" / "data" /
    "generated" / "afi-knowledge-graph.ttl"
)

KN = Namespace(
    "https://afi.nat.tn/ontology/dalila-knowledge#"
)

EXPECTED_PROPERTIES = {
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

print("=== DALILA KNOWLEDGE DATA VALIDATION ===")

if not GRAPH_FILE.exists():
    raise FileNotFoundError(GRAPH_FILE)

graph = Graph()
graph.parse(GRAPH_FILE, format="turtle")

errors = []

entries = set(graph.subjects(RDF.type, KN.KnowledgeEntry))
sources = set(graph.subjects(RDF.type, KN.SourceDocument))

print(f"Knowledge entries found: {len(entries)}")
print(f"Source documents found: {len(sources)}")

if len(entries) != 85:
    errors.append(f"Expected 85 entries, found {len(entries)}")

if len(sources) != 150:
    errors.append(f"Expected 150 sources, found {len(sources)}")

# Validate property datatypes
for subject in entries | sources:

    for predicate, expected_type in EXPECTED_PROPERTIES.items():

        for value in graph.objects(subject, predicate):

            if not isinstance(value, Literal):
                errors.append(f"Non-literal value: {predicate}")
                continue

            if value.datatype != expected_type:
                errors.append(
                    f"Incorrect datatype for {predicate}: "
                    f"{value.datatype}"
                )

# Verify required identity properties
for subject in entries:
    if not list(graph.objects(subject, KN.knowledgeRecordId)):
        errors.append(f"Missing knowledge record ID: {subject}")

for subject in sources:
    if not list(graph.objects(subject, KN.sourceRecordId)):
        errors.append(f"Missing source record ID: {subject}")

# Verify unique record IDs
entry_ids = [
    str(value)
    for subject in entries
    for value in graph.objects(subject, KN.knowledgeRecordId)
]

source_ids = [
    str(value)
    for subject in sources
    for value in graph.objects(subject, KN.sourceRecordId)
]

if len(entry_ids) != len(set(entry_ids)):
    errors.append("Duplicate knowledge record IDs found.")

if len(source_ids) != len(set(source_ids)):
    errors.append("Duplicate source record IDs found.")

print(f"Errors found: {len(errors)}")

if errors:
    print("\nVALIDATION FAILED")

    for error in errors:
        print("ERROR:", error)

    raise SystemExit(1)

print("\nSUCCESS: Knowledge data passed validation.")
