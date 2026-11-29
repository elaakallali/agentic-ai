
from pathlib import Path
from rdflib import Graph, Namespace, URIRef, RDF, RDFS, OWL, XSD

# --------------------------------------------------
# PATHS AND NAMESPACES
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]

CORE_FILE = ROOT / "knowledge_graph" / "ontology" / "dalila-core.ttl"
INVESTMENT_FILE = ROOT / "knowledge_graph" / "ontology" / "dalila-investment.ttl"

AFI = Namespace("https://afi.nat.tn/ontology/dalila#")
INV = Namespace("https://afi.nat.tn/ontology/dalila-investment#")

# IMPORTANT: The ontology declaration uses inv: (ending in #)
INV_ONTOLOGY_IRI = URIRef("https://afi.nat.tn/ontology/dalila-investment#")
CORE_ONTOLOGY_IRI = URIRef("https://afi.nat.tn/ontology/dalila")

# --------------------------------------------------
# EXPECTED DATATYPE PROPERTIES
# --------------------------------------------------

REQUIRED_PROPERTIES = {
    "needRecordId": XSD.integer,
    "numberOfQuestions": XSD.integer,
    "requestedLocationsText": XSD.string,
    "requestedArea": XSD.integer,
    "requestedSectorsText": XSD.string,
    "requestedBudgetAmount": XSD.decimal,
    "investorQuestions": XSD.string,
    "generatedAnalysis": XSD.string,
    "analysisDate": XSD.dateTime,
    "analysisCount": XSD.integer,
    "preferredLanguage": XSD.string,
    "lastActivityDate": XSD.dateTime,
    "recordCreatedAt": XSD.dateTime,
    "recordUpdatedAt": XSD.dateTime,
}

# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

print("=== DALILA INVESTMENT ONTOLOGY VALIDATION ===")

graph = Graph()
errors = []

# Load ontology files
for file in [CORE_FILE, INVESTMENT_FILE]:

    if not file.exists():
        raise FileNotFoundError(f"Ontology file not found: {file}")

    graph.parse(file, format="turtle")
    print(f"Loaded: {file.name}")

# 1. Check investment ontology declaration
if (INV_ONTOLOGY_IRI, RDF.type, OWL.Ontology) in graph:
    print("OK: Investment ontology declaration exists.")
else:
    errors.append("Missing investment ontology declaration.")

# 2. Check core ontology import
if (INV_ONTOLOGY_IRI, OWL.imports, CORE_ONTOLOGY_IRI) in graph:
    print("OK: Core ontology import declared.")
else:
    errors.append("Missing core ontology import.")

# 3. Check InvestorNeed class
if (AFI.InvestorNeed, RDF.type, OWL.Class) in graph:
    print("OK: InvestorNeed class exists.")
else:
    errors.append("InvestorNeed class not found.")

# 4. Check datatype properties
for name, expected_range in REQUIRED_PROPERTIES.items():

    prop = INV[name]

    if (prop, RDF.type, OWL.DatatypeProperty) not in graph:
        errors.append(f"Missing datatype property: {name}")
        continue

    if (prop, RDFS.domain, AFI.InvestorNeed) not in graph:
        errors.append(f"Incorrect domain: {name}")

    if (prop, RDFS.range, expected_range) not in graph:
        errors.append(f"Incorrect datatype range: {name}")

    print(f"Checked: {name}")

# --------------------------------------------------
# FINAL REPORT
# --------------------------------------------------

print(f"\nTotal RDF triples: {len(graph)}")
print(f"Properties expected: {len(REQUIRED_PROPERTIES)}")

if errors:
    print("\nVALIDATION FAILED")

    for error in errors:
        print(f"ERROR: {error}")

    raise SystemExit(1)

print("\nSUCCESS: Investment ontology passed validation.")
