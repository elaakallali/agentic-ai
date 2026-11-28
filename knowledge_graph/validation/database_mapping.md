
# Dalila — MariaDB to OWL/RDF Mapping

## 1. Geographic domain

| SQL table | RDF concept | Mapping |
|---|---|---|
| zones | afi:IndustrialZone | One resource per zone |
| lots | afi:Lot | One resource per lot |
| lots_kml | Lot geometry data | Coordinates associated with a lot |
| zone_kml | Zone geometry data | Geometry associated with a zone |
| zone_documents | afi:SourceDocument | Documents associated with a zone |

Logical relationship:
IndustrialZone -> containsLot -> Lot

## 2. Proximity domain

| SQL table | RDF concept | Mapping |
|---|---|---|
| zone_commodites | afi:ProximityFeature | Amenity or proximity observation |
| zone_services | afi:NearbyService | Nearby service or facility |

Important:
Preserve distance, unit, coordinates, source and other
attributes. Do not discard the original SQL records.

A ProximityRecord intermediate concept may be introduced
to represent the relationship between a zone and a
proximity feature, including its measured distance.

## 3. Industrial indicators

| SQL table | RDF concept | Mapping |
|---|---|---|
| zone_indicateurs | IndustrialZone indicators | Employment information |

## 4. Chatbot domain

| SQL table | RDF concept | Mapping |
|---|---|---|
| chatbot_besoins | afi:InvestorNeed | Investor requirements |
| chatbot_connaissances | afi:KnowledgeEntry | Validated questions and answers |
| chatbot_logs | ChatMessage | Individual chatbot interactions |
| chatbot_rapports | afi:InvestorReport | Investor reports |
| chatbot_sources | afi:SourceDocument | External sources and extracted content |

The session_id field is used to group related interactions.
It does not represent an existing physical SQL table.

## 5. Data integrity considerations

- Preserve original SQL identifiers.
- Preserve raw zone codes as strings in RDF.
- Do not invent meanings for undocumented status or category codes.
- Do not infer lot availability without validating AFI business rules.
- Preserve source provenance for imported knowledge.
- Keep personal investor information out of external learning.
- Do not treat absent SQL foreign keys as enforced relationships.

## 6. Pending verification

- Official meaning of LOT_ETAT and LOT_NATURE.
- Official meaning of zone_type and com_id.
- Governorate dictionary for gouv_id.
- Exact semantics of zone_indicateurs and zone_kml.
- Coordinate reference systems and units of KML data.
- Official interpretation of lot availability and sale status.
