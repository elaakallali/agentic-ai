
from pathlib import Path
from rdflib import Graph, Namespace, RDF, Literal, XSD

ROOT = Path(__file__).resolve().parents[2]

GRAPH_FILE = (
    ROOT / "knowledge_graph" / "data" /
    "generated" / "afi-knowledge-graph.ttl"
)

AFI = Namespace("https://afi.nat.tn/ontology/dalila#")
INV = Namespace("https://afi.nat.tn/ontology/dalila-investment#")

EXPECTED_PROPERTIES = {
    INV.needRecordId: XSD.integer,
    INV.numberOfQuestions: XSD.integer,
    INV.requestedArea: XSD.integer,
    INV.requestedBudgetAmount: XSD.decimal,
    INV.analysisCount: XSD.integer,
    INV.preferredLanguage: XSD.string,
    INV.analysisDate: XSD.dateTime,
    INV.lastActivityDate: XSD.dateTime,
    INV.recordCreatedAt: XSD.dateTime,
    INV.recordUpdatedAt: XSD.dateTime,
}

print("=== DALILA INVESTOR NEEDS VALIDATION ===")

if not GRAPH_FILE.exists():
    raise FileNotFoundError(GRAPH_FILE)

graph = Graph()
graph.parse(GRAPH_FILE, format="turtle")

investors = set(
    graph.subjects(RDF.type, AFI.InvestorNeed)
)

print(f"Investor needs found: {len(investors)}")

errors = []

if len(investors) != 38:
    errors.append(
        f"Expected 38 investor needs, found {len(investors)}"
    )

for subject in investors:

    for predicate, expected_type in EXPECTED_PROPERTIES.items():

        for value in graph.objects(subject, predicate):

            if not isinstance(value, Literal):
                errors.append(
                    f"Non-literal value: {predicate}"
                )
                continue

            if value.datatype != expected_type:
                errors.append(
                    f"Incorrect datatype for {predicate}: "
                    f"{value.datatype}"
                )

# Check that excluded identifiers and text fields are absent
for subject in investors:

    if list(graph.objects(subject, INV.investorQuestions)):
        errors.append("Investor questions unexpectedly included.")

    if list(graph.objects(subject, INV.generatedAnalysis)):
        errors.append("Generated analysis unexpectedly included.")

    if list(graph.objects(subject, INV.requestedLocationsText)):
        errors.append("Location text unexpectedly included.")

    if list(graph.objects(subject, INV.requestedSectorsText)):
        errors.append("Sector text unexpectedly included.")

print(f"Errors found: {len(errors)}")

if errors:
    print("\nVALIDATION FAILED")

    for error in errors:
        print("ERROR:", error)

    raise SystemExit(1)

print("\nSUCCESS: Investor needs passed validation.")