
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
PROXIMITY_FILE = ONTOLOGY_DIR / "dalila-proximity.ttl"

AFI = Namespace("https://afi.nat.tn/ontology/dalila#")
PROX = Namespace("https://afi.nat.tn/ontology/dalila-proximity#")

CORE_IRI = URIRef("https://afi.nat.tn/ontology/dalila")
PROXIMITY_IRI = URIRef(
    "https://afi.nat.tn/ontology/dalila-proximity"
)

# ============================================================
# EXPECTED CORE CLASSES
# ============================================================

EXPECTED_CORE_CLASSES = {
    AFI.IndustrialZone,
    AFI.ProximityFeature,
    AFI.NearbyService,
}

# ============================================================
# EXPECTED PROXIMITY CLASSES
# ============================================================

EXPECTED_PROXIMITY_CLASSES = {
    PROX.ZoneCommodity,
}

# ============================================================
# EXPECTED OBJECT PROPERTIES
# ============================================================

EXPECTED_OBJECT_PROPERTIES = {
    PROX.hasZoneCommodity: {
        "domain": AFI.IndustrialZone,
        "range": PROX.ZoneCommodity,
        "superproperty": AFI.hasNearbyFeature,
    },

    PROX.hasNearbyService: {
        "domain": AFI.IndustrialZone,
        "range": AFI.NearbyService,
        "superproperty": AFI.hasNearbyFeature,
    },
}

# ============================================================
# EXPECTED DATATYPE PROPERTIES
# ============================================================

EXPECTED_DATATYPE_PROPERTIES = {

    # --------------------------------------------------------
    # ZONE COMMODITIES: zone_commodites
    # --------------------------------------------------------

    PROX.commodityRecordId: {
        "domain": PROX.ZoneCommodity,
        "range": XSD.integer,
    },

    PROX.commoditySourceZoneCode: {
        "domain": PROX.ZoneCommodity,
        "range": XSD.integer,
    },

    PROX.commodityCode: {
        "domain": PROX.ZoneCommodity,
        "range": XSD.integer,
    },

    PROX.commodityNameAr: {
        "domain": PROX.ZoneCommodity,
        "range": XSD.string,
    },

    PROX.commodityNameFr: {
        "domain": PROX.ZoneCommodity,
        "range": XSD.string,
    },

    PROX.commodityDistance: {
        "domain": PROX.ZoneCommodity,
        "range": XSD.decimal,
    },

    PROX.commodityDistanceUnit: {
        "domain": PROX.ZoneCommodity,
        "range": XSD.string,
    },

    PROX.commodityDisplayValue: {
        "domain": PROX.ZoneCommodity,
        "range": XSD.string,
    },

    PROX.commodityCreatedAt: {
        "domain": PROX.ZoneCommodity,
        "range": XSD.dateTime,
    },

    PROX.commodityUpdatedAt: {
        "domain": PROX.ZoneCommodity,
        "range": XSD.dateTime,
    },

    # --------------------------------------------------------
    # NEARBY SERVICES: zone_services
    # --------------------------------------------------------

    PROX.serviceRecordId: {
        "domain": AFI.NearbyService,
        "range": XSD.nonNegativeInteger,
    },

    PROX.serviceSourceZoneCode: {
        "domain": AFI.NearbyService,
        "range": XSD.integer,
    },

    PROX.serviceCategory: {
        "domain": AFI.NearbyService,
        "range": XSD.string,
    },

    PROX.serviceName: {
        "domain": AFI.NearbyService,
        "range": XSD.string,
    },

    PROX.serviceLatitude: {
        "domain": AFI.NearbyService,
        "range": XSD.decimal,
    },

    PROX.serviceLongitude: {
        "domain": AFI.NearbyService,
        "range": XSD.decimal,
    },

    PROX.serviceDistanceKm: {
        "domain": AFI.NearbyService,
        "range": XSD.decimal,
    },

    PROX.serviceSource: {
        "domain": AFI.NearbyService,
        "range": XSD.string,
    },

    PROX.serviceManualFlag: {
        "domain": AFI.NearbyService,
        "range": XSD.boolean,
    },

    PROX.serviceCreatedAt: {
        "domain": AFI.NearbyService,
        "range": XSD.dateTime,
    },

    PROX.serviceUpdatedAt: {
        "domain": AFI.NearbyService,
        "range": XSD.dateTime,
    },
}

# ============================================================
# LOAD ONTOLOGIES
# ============================================================

core_graph = Graph()
proximity_graph = Graph()

try:
    core_graph.parse(CORE_FILE, format="turtle")
    proximity_graph.parse(PROXIMITY_FILE, format="turtle")

except Exception as error:
    print("ERROR: Ontology parsing failed.")
    print(error)
    sys.exit(1)

combined_graph = core_graph + proximity_graph

errors = []

print("=== DALILA PROXIMITY VALIDATION ===")
print("Core ontology loaded successfully.")
print("Proximity ontology loaded successfully.")

# ============================================================
# ONTOLOGY IMPORT VALIDATION
# ============================================================

print("\n=== ONTOLOGY IMPORT VALIDATION ===")

if (
    PROXIMITY_IRI,
    OWL.imports,
    CORE_IRI,
) not in proximity_graph:
    errors.append("Core ontology import is missing.")
else:
    print("OK: Core ontology import declared.")

# ============================================================
# CORE CLASS VALIDATION
# ============================================================

print("\n=== CORE CLASS VALIDATION ===")

for cls in EXPECTED_CORE_CLASSES:

    if (cls, RDF.type, OWL.Class) not in combined_graph:
        errors.append(
            f"Missing core class: {cls.split('#')[-1]}"
        )
    else:
        print(f"OK: {cls.split('#')[-1]}")

# ============================================================
# PROXIMITY CLASS VALIDATION
# ============================================================

print("\n=== PROXIMITY CLASS VALIDATION ===")

for cls in EXPECTED_PROXIMITY_CLASSES:

    if (cls, RDF.type, OWL.Class) not in proximity_graph:
        errors.append(
            f"Missing proximity class: {cls.split('#')[-1]}"
        )
    else:
        print(f"OK: {cls.split('#')[-1]}")

# Check ZoneCommodity subclass relationship

if (
    PROX.ZoneCommodity,
    RDFS.subClassOf,
    AFI.ProximityFeature,
) not in proximity_graph:
    errors.append(
        "ZoneCommodity must be a subclass of ProximityFeature."
    )
else:
    print("OK: ZoneCommodity subclass of ProximityFeature")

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

    # Check superproperty for object properties
    if "superproperty" in expected:

        expected_superproperty = expected["superproperty"]

        if (
            prop,
            RDFS.subPropertyOf,
            expected_superproperty,
        ) not in graph:
            errors.append(
                f"{name}: incorrect or missing superproperty."
            )

# ============================================================
# OBJECT PROPERTY VALIDATION
# ============================================================

print("\n=== OBJECT PROPERTY VALIDATION ===")

for prop, expected in EXPECTED_OBJECT_PROPERTIES.items():

    validate_property(
        proximity_graph,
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
        proximity_graph,
        prop,
        OWL.DatatypeProperty,
        expected,
    )

    print(f"Checked: {prop.split('#')[-1]}")

# ============================================================
# PROPERTY COUNT VALIDATION
# ============================================================

print("\n=== PROPERTY COUNT VALIDATION ===")

declared_object_properties = set(
    proximity_graph.subjects(
        RDF.type,
        OWL.ObjectProperty,
    )
)

declared_datatype_properties = set(
    proximity_graph.subjects(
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

print("Proximity triples:", len(proximity_graph))
print("Combined triples:", len(combined_graph))

if errors:

    print(f"\nFAILED: {len(errors)} validation error(s).")

    for error in errors:
        print("-", error)

    sys.exit(1)

print("\nSUCCESS: Proximity ontology passed all structural checks.")
