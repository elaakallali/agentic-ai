
# Dalila Knowledge Graph

## Overview

The Knowledge Graph module provides a structured RDF representation of AFI Tunisia data.

It uses:
- RDF/Turtle and RDFLib for graph generation.
- OWL ontologies for domain modeling.
- Apache Jena Fuseki for SPARQL querying.
- Python retrieval components for zones, lots, nearby services, commodities, and knowledge entries.
- Sentence Transformers for experimental semantic retrieval.

## Current data coverage

The generated graph currently includes:
- Industrial zones
- Lots
- Nearby services
- Zone commodities
- Investor needs (without personal identifiers or raw free text)
- Knowledge entries
- Source document records

The ontology also defines additional concepts such as procedures, incentives, organizations, investment projects, and AFI services. These are not yet fully populated from authoritative AFI data.

## Database configuration

The generator reads its connection settings from the project-root `.env` file.

Required variables:

DB_HOST
DB_PORT
DB_NAME
DB_USER
DB_PASSWORD

Never commit `.env` or production credentials.

## Generate the graph

From the project root:

```bash
python knowledge_graph/generate_graph.py
```

The generated graph is written to:

`knowledge_graph/data/generated/afi-knowledge-graph.ttl`

## Fuseki

The graph can be loaded into an Apache Jena Fuseki dataset.

Default local endpoints:

- Query: `http://localhost:3030/dalila/sparql`
- Update: `http://localhost:3030/dalila/update`

These are local development endpoints, not a shared production deployment.

## Validation

Run:

```bash
python knowledge_graph/validation/run_all_validations.py
```

## Integration

The retrieval package is intended to be called internally by the existing FastAPI backend.

The Angular frontend should continue communicating with the existing chatbot API. It should not access MariaDB or Fuseki directly.

## Current limitations

- The RDF graph is a database snapshot and is not automatically synchronized.
- Semantic retrieval requires further evaluation, especially for Tunisian Derja and Arabizi.
- Some ontology concepts still need authoritative source data.
- Lot status codes, units, and other undocumented database codes must not be interpreted without confirmation.
- Production deployment requires secured database and Fuseki configuration.
