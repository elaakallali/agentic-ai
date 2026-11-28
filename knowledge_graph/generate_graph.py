
from pathlib import Path
import sys
import os
import pymysql
from dotenv import load_dotenv
from rdflib import Graph, Namespace, Literal, URIRef
from rdflib.namespace import RDF, XSD

# ---------------------------------------------------------
# 1. PROJECT CONFIGURATION
# ---------------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent
KG_DIR = Path(__file__).resolve().parent

load_dotenv(ROOT / ".env")

AFI = Namespace("https://afi.nat.tn/ontology/dalila#")
PROX = Namespace("https://afi.nat.tn/ontology/dalila-proximity#")
INV = Namespace("https://afi.nat.tn/ontology/dalila-investment#")
KN = Namespace("https://afi.nat.tn/ontology/dalila-knowledge#")

OUTPUT_DIR = KG_DIR / "data" / "generated"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = OUTPUT_DIR / "afi-knowledge-graph.ttl"


# ---------------------------------------------------------
# 2. DATABASE CONNECTION
# ---------------------------------------------------------


import os

def connect_database():
    required = ["DB_HOST", "DB_NAME", "DB_USER"]

    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise RuntimeError(
            f"Missing database configuration in .env: {', '.join(missing)}"
        )

    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor
    )



# ---------------------------------------------------------
# 3. RDF UTILITIES
# ---------------------------------------------------------

def uri(kind, identifier):
    return URIRef(f"{AFI}{kind}/{identifier}")


def prox_uri(kind, identifier):
    return URIRef(f"{PROX}{kind}/{identifier}")


def inv_uri(kind, identifier):
    return URIRef(f"{INV}{kind}/{identifier}")


def kn_uri(kind, identifier):
    return URIRef(f"{KN}{kind}/{identifier}")


def add_value(
    graph,
    subject,
    predicate,
    value,
    datatype=None,
    language=None
):
    if value is None or value == "":
        return

    graph.add((
        subject,
        predicate,
        Literal(value, datatype=datatype, lang=language)
    ))


def add_mapped_properties(graph, subject, record, mapping):

    for column, predicate, datatype in mapping:

        value = record.get(column)

        if value is None:
            continue

        if datatype == XSD.boolean:
            value = bool(int(value))

        add_value(
            graph,
            subject,
            predicate,
            value,
            datatype=datatype
        )


# ---------------------------------------------------------
# 4. LOAD ONTOLOGIES
# ---------------------------------------------------------

def load_ontologies(graph):

    ontology_dir = KG_DIR / "ontology"

    files = [
        "dalila-core.ttl",
        "dalila-geography.ttl",
        "dalila-proximity.ttl",
        "dalila-investment.ttl",
        "dalila-knowledge.ttl",
    ]

    for filename in files:

        path = ontology_dir / filename

        if not path.exists():
            raise FileNotFoundError(
                f"Ontology file not found: {path}"
            )

        graph.parse(path, format="turtle")
        print(f"Loaded ontology: {filename}")


# ---------------------------------------------------------
# 5. ZONE PROPERTY MAPPING
# ---------------------------------------------------------

ZONE_MAPPING = [
    ("gouv_id", AFI.governorateCode, XSD.integer),
    ("zone_sup_total", AFI.totalArea, XSD.integer),
    ("zone_sup_amenager", AFI.developedArea, XSD.integer),
    ("prixunitaire", AFI.unitPrice, XSD.integer),
    ("zone_long", AFI.longitude, XSD.string),
    ("zone_lat", AFI.latitude, XSD.string),
    ("zone_devReg", AFI.zoneDevRegValue, XSD.integer),
    ("zone_type", AFI.zoneTypeCode, XSD.integer),
    ("niveau_id", AFI.zoneLevelId, XSD.integer),
    ("dirreg_id", AFI.regionalDirectorateId, XSD.integer),
    ("zone_prix_prive", AFI.zonePrivatePrice, XSD.decimal),
    ("zone_prix_taux", AFI.zonePriceRate, XSD.decimal),
    ("datecreation", AFI.zoneCreationYear, XSD.string),
    ("zone_show", AFI.zoneVisibility, XSD.boolean),
    ("zone_assainie", AFI.zoneSanitized, XSD.boolean),
    ("annee_assainissement", AFI.sanitationYear, XSD.string),
]


# ---------------------------------------------------------
# 6. LOT PROPERTY MAPPING
# ---------------------------------------------------------

LOT_MAPPING = [
    ("LOT_ID", AFI.lotId, XSD.integer),
    ("ZONE_ID", AFI.sourceZoneCode, XSD.string),
    ("LOT_NUM", AFI.lotNumber, XSD.string),
    ("LOT_NBR", AFI.lotNbr, XSD.integer),
    ("LOT_DOSSIER", AFI.lotDossier, XSD.string),
    ("LOT_SUP_LOTIS", AFI.subdivisionArea, XSD.integer),
    ("LOT_SUP_PIQ", AFI.lotPiqArea, XSD.integer),
    ("LOT_SUP_VENDU", AFI.soldArea, XSD.integer),
    ("LOT_NATURE", AFI.lotNatureCode, XSD.integer),
    ("LOT_ETAT_INIT", AFI.lotInitialStateCode, XSD.integer),
    ("LOT_ETAT", AFI.lotStateCode, XSD.integer),
    ("LOT_CONTRAT_DATE", AFI.lotContractDate, XSD.date),
    ("LOT_CONTRAT_REF", AFI.lotContractReference, XSD.string),
    ("LOT_PROMOTEUR", AFI.lotPromoter, XSD.string),
    ("LOT_INV_ID", AFI.lotInvestorId, XSD.integer),
    ("LOT_PROJET", AFI.lotProject, XSD.string),
    ("MAIN_LEVEE", AFI.mainLeveeFlag, XSD.boolean),
    ("MAIN_LEVEE_DATE", AFI.mainLeveeDate, XSD.date),
    ("LOT_VALID", AFI.lotValidityCode, XSD.integer),
    ("LOT_ETAPE", AFI.lotStageCode, XSD.integer),
    ("LOT_NUM_OTC", AFI.lotOtcNumber, XSD.string),
    ("LOT_SUP_OTC", AFI.lotOtcArea, XSD.integer),
]


# ---------------------------------------------------------
# 7. GENERATE INDUSTRIAL ZONES
# ---------------------------------------------------------

def generate_zones(graph, cursor):

    cursor.execute("SELECT * FROM zones")
    records = cursor.fetchall()

    zone_uris = {}
    generated = 0

    for record in records:

        code = record["code_zone"]

        if code is None:
            continue

        subject = uri("zone", code)
        zone_uris[str(code).strip()] = subject

        graph.add((subject, RDF.type, AFI.IndustrialZone))

        add_value(
            graph,
            subject,
            AFI.zoneCode,
            str(code),
            datatype=XSD.string
        )

        add_value(
            graph,
            subject,
            AFI.zoneNameAr,
            record.get("zone_libelle_arabe"),
            language="ar"
        )

        add_value(
            graph,
            subject,
            AFI.zoneNameFr,
            record.get("zone_libelle_francais"),
            language="fr"
        )

        add_mapped_properties(
            graph,
            subject,
            record,
            ZONE_MAPPING
        )

        generated += 1

    print(f"Industrial zones generated: {generated}")

    return zone_uris


# ---------------------------------------------------------
# 8. GENERATE LOTS
# ---------------------------------------------------------

def generate_lots(graph, cursor, zone_uris):

    cursor.execute("SELECT * FROM lots")
    records = cursor.fetchall()

    linked = 0
    generated = 0

    for record in records:

        lot_id = record["LOT_ID"]

        if lot_id is None:
            continue

        subject = uri("lot", lot_id)

        graph.add((subject, RDF.type, AFI.Lot))

        add_mapped_properties(
            graph,
            subject,
            record,
            LOT_MAPPING
        )

        generated += 1

        source_code = record.get("ZONE_ID")

        if source_code is not None:

            zone = zone_uris.get(str(source_code).strip())

            if zone is not None:
                graph.add((zone, AFI.containsLot, subject))
                linked += 1

    print(f"Lots generated: {generated}")
    print(f"Lots linked to zones: {linked}")


# ---------------------------------------------------------
# 9. GENERATE ZONE COMMODITIES
# ---------------------------------------------------------

def generate_commodities(graph, cursor, zone_uris):

    cursor.execute("SELECT * FROM zone_commodites")
    records = cursor.fetchall()

    linked = 0
    generated = 0

    mapping = [
        ("id", PROX.commodityRecordId, XSD.integer),
        ("code_zone", PROX.commoditySourceZoneCode, XSD.integer),
        ("com_id", PROX.commodityCode, XSD.integer),
        ("zc_libelle_arabe", PROX.commodityNameAr, XSD.string),
        ("zc_libelle_francais", PROX.commodityNameFr, XSD.string),
        ("zc_distance", PROX.commodityDistance, XSD.decimal),
        ("zc_unite", PROX.commodityDistanceUnit, XSD.string),
        ("value", PROX.commodityDisplayValue, XSD.string),
        ("created_at", PROX.commodityCreatedAt, XSD.dateTime),
        ("updated_at", PROX.commodityUpdatedAt, XSD.dateTime),
    ]

    for record in records:

        record_id = record["id"]

        if record_id is None:
            continue

        subject = prox_uri("commodity", record_id)

        graph.add((subject, RDF.type, PROX.ZoneCommodity))

        add_mapped_properties(
            graph,
            subject,
            record,
            mapping
        )

        generated += 1

        source_code = record.get("code_zone")

        if source_code is not None:

            zone = zone_uris.get(str(source_code).strip())

            if zone is not None:
                graph.add((zone, PROX.hasZoneCommodity, subject))
                linked += 1

    print(f"Zone commodities generated: {generated}")
    print(f"Commodities linked to zones: {linked}")


# ---------------------------------------------------------
# 10. GENERATE NEARBY SERVICES
# ---------------------------------------------------------

def generate_services(graph, cursor, zone_uris):

    cursor.execute("SELECT * FROM zone_services")
    records = cursor.fetchall()

    linked = 0
    generated = 0

    mapping = [
        ("id", PROX.serviceRecordId, XSD.nonNegativeInteger),
        ("code_zone", PROX.serviceSourceZoneCode, XSD.integer),
        ("categorie", PROX.serviceCategory, XSD.string),
        ("nom", PROX.serviceName, XSD.string),
        ("lat", PROX.serviceLatitude, XSD.decimal),
        ("lng", PROX.serviceLongitude, XSD.decimal),
        ("distance_km", PROX.serviceDistanceKm, XSD.decimal),
        ("source", PROX.serviceSource, XSD.string),
        ("manuel", PROX.serviceManualFlag, XSD.boolean),
        ("created_at", PROX.serviceCreatedAt, XSD.dateTime),
        ("updated_at", PROX.serviceUpdatedAt, XSD.dateTime),
    ]

    for record in records:

        record_id = record["id"]

        if record_id is None:
            continue

        subject = prox_uri("service", record_id)

        graph.add((subject, RDF.type, AFI.NearbyService))

        add_mapped_properties(
            graph,
            subject,
            record,
            mapping
        )

        generated += 1

        source_code = record.get("code_zone")

        if source_code is not None:

            zone = zone_uris.get(str(source_code).strip())

            if zone is not None:
                graph.add((zone, PROX.hasNearbyService, subject))
                linked += 1

    print(f"Nearby services generated: {generated}")
    print(f"Services linked to zones: {linked}")


# ---------------------------------------------------------
# 11. GENERATE INVESTOR NEEDS
# ---------------------------------------------------------

def generate_investor_needs(graph, cursor):

    cursor.execute("SELECT * FROM chatbot_besoins")
    records = cursor.fetchall()

    generated = 0

    mapping = [
        ("id", INV.needRecordId, XSD.integer),
        ("nb_questions", INV.numberOfQuestions, XSD.integer),
        ("superficie", INV.requestedArea, XSD.integer),
        ("budget", INV.requestedBudgetAmount, XSD.decimal),
        ("analyse_nb", INV.analysisCount, XSD.integer),
        ("langue", INV.preferredLanguage, XSD.string),
        ("analyse_le", INV.analysisDate, XSD.dateTime),
        ("derniere_activite", INV.lastActivityDate, XSD.dateTime),
        ("created_at", INV.recordCreatedAt, XSD.dateTime),
        ("updated_at", INV.recordUpdatedAt, XSD.dateTime),
    ]

    for record in records:

        record_id = record.get("id")

        if record_id is None:
            continue

        subject = inv_uri("need", record_id)

        graph.add((subject, RDF.type, AFI.InvestorNeed))

        add_mapped_properties(
            graph,
            subject,
            record,
            mapping
        )

        generated += 1

    print(f"Investor needs generated: {generated}")


# ---------------------------------------------------------
# 12. GENERATE KNOWLEDGE ENTRIES
# ---------------------------------------------------------

def generate_knowledge_entries(graph, cursor):

    cursor.execute("SELECT * FROM chatbot_connaissances")
    records = cursor.fetchall()

    generated = 0

    mapping = [
        ("id", KN.knowledgeRecordId, XSD.integer),
        ("question", KN.questionText, XSD.string),
        ("reponse", KN.answerText, XSD.string),
        ("mots_cles", KN.keywords, XSD.string),
        ("lang", KN.language, XSD.string),
        ("reponse_directe", KN.directAnswer, XSD.boolean),
        ("actif", KN.isActive, XSD.boolean),
        ("nb_utilisations", KN.usageCount, XSD.integer),
        ("created_at", KN.createdAt, XSD.dateTime),
        ("updated_at", KN.updatedAt, XSD.dateTime),
    ]

    for record in records:

        record_id = record.get("id")

        if record_id is None:
            continue

        subject = kn_uri("entry", record_id)

        graph.add((subject, RDF.type, KN.KnowledgeEntry))

        add_mapped_properties(
            graph,
            subject,
            record,
            mapping
        )

        generated += 1

    print(f"Knowledge entries generated: {generated}")


# ---------------------------------------------------------
# 13. GENERATE SOURCE DOCUMENTS
# ---------------------------------------------------------

def generate_source_documents(graph, cursor):

    cursor.execute("SELECT * FROM chatbot_sources")
    records = cursor.fetchall()

    generated = 0

    mapping = [
        ("id", KN.sourceRecordId, XSD.integer),
        ("source", KN.sourceType, XSD.string),
        ("url", KN.sourceUrl, XSD.anyURI),
        ("titre", KN.sourceTitle, XSD.string),
        ("contenu", KN.sourceContent, XSD.string),
        ("created_at", KN.sourceCreatedAt, XSD.dateTime),
        ("updated_at", KN.sourceUpdatedAt, XSD.dateTime),
    ]

    for record in records:

        record_id = record.get("id")

        if record_id is None:
            continue

        subject = kn_uri("source", record_id)

        graph.add((subject, RDF.type, KN.SourceDocument))

        add_mapped_properties(
            graph,
            subject,
            record,
            mapping
        )

        generated += 1

    print(f"Source documents generated: {generated}")


# ---------------------------------------------------------
# 14. MAIN EXECUTION
# ---------------------------------------------------------

def main():

    graph = Graph()

    graph.bind("afi", AFI)
    graph.bind("prox", PROX)
    graph.bind("inv", INV)
    graph.bind("kn", KN)

    connection = None

    try:

        print("\n=== DALILA RDF GENERATION ===\n")

        # Load all five ontology modules
        load_ontologies(graph)

        print("\nConnecting to AFI database...")

        connection = connect_database()

        print("Database connection successful.\n")

        with connection.cursor() as cursor:

            # Geography
            zone_uris = generate_zones(graph, cursor)

            generate_lots(graph, cursor, zone_uris)

            # Proximity
            generate_commodities(graph, cursor, zone_uris)

            generate_services(graph, cursor, zone_uris)

            # Investment
            generate_investor_needs(graph, cursor)

            # Knowledge
            generate_knowledge_entries(graph, cursor)

            generate_source_documents(graph, cursor)

        # Serialize the complete graph
        graph.serialize(
            destination=str(OUTPUT_FILE),
            format="turtle",
            encoding="utf-8"
        )

        print("\n=== GENERATION COMPLETED ===")
        print(f"Total RDF triples: {len(graph)}")
        print(f"Output file: {OUTPUT_FILE}")

    except Exception as error:

        print("\nERROR:", error)
        sys.exit(1)

    finally:

        if connection:
            connection.close()


if __name__ == "__main__":
    main()
