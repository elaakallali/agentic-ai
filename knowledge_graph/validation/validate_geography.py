
from pathlib import Path
import sys

from rdflib import (
    Graph,
    Namespace,
    RDF,
    RDFS,
    OWL,
    XSD,
    URIRef,
)

# ============================================================
# PATH CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parents[2]
ONTOLOGY_DIR = BASE_DIR / "knowledge_graph" / "ontology"

CORE_FILE = ONTOLOGY_DIR / "dalila-core.ttl"
GEOGRAPHY_FILE = ONTOLOGY_DIR / "dalila-geography.ttl"

AFI = Namespace("https://afi.nat.tn/ontology/dalila#")

CORE_IRI = URIRef("https://afi.nat.tn/ontology/dalila")
GEOGRAPHY_IRI = URIRef(
    "https://afi.nat.tn/ontology/dalila-geography"
)

# ============================================================
# EXPECTED CORE CLASSES
# ============================================================

EXPECTED_CLASSES = {
    AFI.IndustrialZone,
    AFI.Governorate,
    AFI.Lot,
}

# ============================================================
# EXPECTED OBJECT PROPERTIES
# ============================================================

EXPECTED_OBJECT_PROPERTIES = {
    AFI.containsLot: {
        "domain": AFI.IndustrialZone,
        "range": AFI.Lot,
    },
    AFI.locatedIn: {
        "domain": AFI.IndustrialZone,
        "range": AFI.Governorate,
    },
}

# ============================================================
# EXPECTED DATATYPE PROPERTIES
# ============================================================

EXPECTED_DATATYPE_PROPERTIES = {

    # --------------------------------------------------------
    # INDUSTRIAL ZONE PROPERTIES
    # --------------------------------------------------------

    AFI.zoneCode: {
        "domain": AFI.IndustrialZone,
        "range": XSD.string,
    },
    AFI.zoneNameAr: {
        "domain": AFI.IndustrialZone,
        "range": RDF.langString,
    },
    AFI.zoneNameFr: {
        "domain": AFI.IndustrialZone,
        "range": RDF.langString,
    },
    AFI.governorateCode: {
        "domain": AFI.IndustrialZone,
        "range": XSD.integer,
    },
    AFI.totalArea: {
        "domain": AFI.IndustrialZone,
        "range": XSD.integer,
    },
    AFI.developedArea: {
        "domain": AFI.IndustrialZone,
        "range": XSD.integer,
    },
    AFI.unitPrice: {
        "domain": AFI.IndustrialZone,
        "range": XSD.integer,
    },
    AFI.longitude: {
        "domain": AFI.IndustrialZone,
        "range": XSD.string,
    },
    AFI.latitude: {
        "domain": AFI.IndustrialZone,
        "range": XSD.string,
    },

    AFI.zoneDevRegValue: {
        "domain": AFI.IndustrialZone,
        "range": XSD.integer,
    },
    AFI.zoneTypeCode: {
        "domain": AFI.IndustrialZone,
        "range": XSD.integer,
    },
    AFI.zoneLevelId: {
        "domain": AFI.IndustrialZone,
        "range": XSD.integer,
    },
    AFI.regionalDirectorateId: {
        "domain": AFI.IndustrialZone,
        "range": XSD.integer,
    },
    AFI.zonePrivatePrice: {
        "domain": AFI.IndustrialZone,
        "range": XSD.decimal,
    },
    AFI.zonePriceRate: {
        "domain": AFI.IndustrialZone,
        "range": XSD.decimal,
    },
    AFI.zoneCreationYear: {
        "domain": AFI.IndustrialZone,
        "range": XSD.string,
    },
    AFI.zoneVisibility: {
        "domain": AFI.IndustrialZone,
        "range": XSD.boolean,
    },
    AFI.zoneSanitized: {
        "domain": AFI.IndustrialZone,
        "range": XSD.boolean,
    },
    AFI.sanitationYear: {
        "domain": AFI.IndustrialZone,
        "range": XSD.string,
    },

    # --------------------------------------------------------
    # LOT PROPERTIES
    # --------------------------------------------------------

    AFI.lotId: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
    AFI.sourceZoneCode: {
        "domain": AFI.Lot,
        "range": XSD.string,
    },
    AFI.lotNumber: {
        "domain": AFI.Lot,
        "range": XSD.string,
    },
    AFI.subdivisionArea: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
    AFI.soldArea: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },

    AFI.lotNbr: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
    AFI.lotDossier: {
        "domain": AFI.Lot,
        "range": XSD.string,
    },
    AFI.lotPiqArea: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
    AFI.lotNatureCode: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
    AFI.lotInitialStateCode: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
    AFI.lotStateCode: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
    AFI.lotContractDate: {
        "domain": AFI.Lot,
        "range": XSD.date,
    },
    AFI.lotContractReference: {
        "domain": AFI.Lot,
        "range": XSD.string,
    },
    AFI.lotPromoter: {
        "domain": AFI.Lot,
        "range": XSD.string,
    },
    AFI.lotInvestorId: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
    AFI.lotProject: {
        "domain": AFI.Lot,
        "range": XSD.string,
    },
    AFI.mainLeveeFlag: {
        "domain": AFI.Lot,
        "range": XSD.boolean,
    },
    AFI.mainLeveeDate: {
        "domain": AFI.Lot,
        "range": XSD.date,
    },
    AFI.lotValidityCode: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
    AFI.lotStageCode: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
    AFI.lotOtcNumber: {
        "domain": AFI.Lot,
        "range": XSD.string,
    },
    AFI.lotOtcArea: {
        "domain": AFI.Lot,
        "range": XSD.integer,
    },
}

# ============================================================
# LOAD ONTOLOGIES
# ============================================================

core_graph = Graph()
geography_graph = Graph()

try:
    core_graph.parse(CORE_FILE, format="turtle")
    geography_graph.parse(GEOGRAPHY_FILE, format="turtle")

except Exception as error:
    print("ERROR: Ontology parsing failed.")
    print(error)
    sys.exit(1)

combined_graph = core_graph + geography_graph

errors = []

print("=== DALILA GEOGRAPHY VALIDATION ===")
print("Core ontology loaded successfully.")
print("Geography ontology loaded successfully.")

# ============================================================
# ONTOLOGY IMPORT VALIDATION
# ============================================================

print("\n=== ONTOLOGY IMPORT VALIDATION ===")

if (
    GEOGRAPHY_IRI,
    OWL.imports,
    CORE_IRI,
) not in geography_graph:
    errors.append("Core ontology import is missing.")
else:
    print("OK: Core ontology import declared.")

# ============================================================
# CORE CLASS VALIDATION
# ============================================================

print("\n=== CORE CLASS VALIDATION ===")

for cls in EXPECTED_CLASSES:

    if (cls, RDF.type, OWL.Class) not in combined_graph:
        errors.append(
            f"Missing core class: {cls.split('#')[-1]}"
        )
    else:
        print(f"OK: {cls.split('#')[-1]}")

# ============================================================
# GENERIC PROPERTY VALIDATION
# ============================================================

def validate_property(graph, prop, property_type, expected):

    name = prop.split("#")[-1]

    if (prop, RDF.type, property_type) not in graph:
        errors.append(
            f"{name}: missing or incorrect property type."
        )
        return

    domains = set(graph.objects(prop, RDFS.domain))
    ranges = set(graph.objects(prop, RDFS.range))

    if domains != {expected["domain"]}:
        errors.append(
            f"{name}: incorrect domain. Found: {domains}"
        )

    if ranges != {expected["range"]}:
        errors.append(
            f"{name}: incorrect range. Found: {ranges}"
        )

# ============================================================
# OBJECT PROPERTY VALIDATION
# ============================================================

print("\n=== OBJECT PROPERTY VALIDATION ===")

for prop, expected in EXPECTED_OBJECT_PROPERTIES.items():

    validate_property(
        geography_graph,
        prop,
        OWL.ObjectProperty,
        expected,
    )

    print(f"Checked: {prop.split('#')[-1]}")

# ============================================================
# DATATYPE PROPERTY VALIDATION
# ============================================================

print("\n=== DATATYPE PROPERTY VALIDATION ===")

for prop, expected in EXPECTED_DATATYPE_PROPERTIES.items():

    validate_property(
        geography_graph,
        prop,
        OWL.DatatypeProperty,
        expected,
    )

    print(f"Checked: {prop.split('#')[-1]}")

# ============================================================
# PROPERTY COUNT AND DECLARATION VALIDATION
# ============================================================

print("\n=== PROPERTY COUNT VALIDATION ===")

declared_object_properties = set(
    geography_graph.subjects(
        RDF.type,
        OWL.ObjectProperty,
    )
)

declared_datatype_properties = set(
    geography_graph.subjects(
        RDF.type,
        OWL.DatatypeProperty,
    )
)

expected_object_properties = set(
    EXPECTED_OBJECT_PROPERTIES.keys()
)

expected_datatype_properties = set(
    EXPECTED_DATATYPE_PROPERTIES.keys()
)

if declared_object_properties != expected_object_properties:
    errors.append(
        "Object property declarations do not match expectations."
    )

if declared_datatype_properties != expected_datatype_properties:
    errors.append(
        "Datatype property declarations do not match expectations."
    )

print(
    "Declared object properties:",
    len(declared_object_properties),
)

print(
    "Declared datatype properties:",
    len(declared_datatype_properties),
)

print(
    "Expected datatype properties:",
    len(expected_datatype_properties),
)

# ============================================================
# FINAL REPORT
# ============================================================

print("\n=== VALIDATION SUMMARY ===")

print("Geography triples:", len(geography_graph))
print("Combined triples:", len(combined_graph))

if errors:

    print(f"\nFAILED: {len(errors)} validation error(s).")

    for error in errors:
        print("-", error)

    sys.exit(1)

print("\nSUCCESS: Geography ontology passed all structural checks.")
