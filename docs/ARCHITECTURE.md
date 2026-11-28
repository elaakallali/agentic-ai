# Architecture de Dalila

## Principes directeurs

1. **MariaDB est la source de vérité** pour les prix, superficies, statuts et disponibilités.
2. **Le modèle IA n'accède jamais directement à la base** : il appelle des outils métier contrôlés.
3. **Toute réponse factuelle transporte sa provenance**.
4. **La voix et le LLM sont optionnels** : le mode texte déterministe reste disponible.
5. **Une réponse LLM non sourcée est rejetée** : aucun appel externe n'est lancé sans fragment RAG et tout chiffre absent de la question ou des sources déclenche le mode dégradé.
5. **Le frontend dépend du contrat OpenAPI**, pas de l'implémentation interne du backend.
6. **Les données personnelles et dumps AFI ne sont jamais poussés dans le dépôt**.

## Vue des composants

```text
Navigateur React
  |-- Carte et filtres
  |-- Chat et boutons guidés
  |-- RTL et voix navigateur
  |
  v
FastAPI /api/v1
  |-- Routes zones et lots
  |-- Orchestrateur conversationnel
  |-- Validation des faits et citations
  |-- Réponse de secours
  |
  +--> MariaDB AFI en lecture seule
  +--> Index documentaire local
  +--> Ontologie RDF/Turtle
  +--> Fournisseur LLM configurable
```

## Modules backend

- `api/` : routes HTTP versionnées.
- `core/` : configuration, sécurité et journalisation.
- `database/` : session MariaDB et requêtes contrôlées.
- `schemas/` : contrats Pydantic alignés sur OpenAPI.
- `services/` : recherche métier, procédures et citations.
- `agent/` : détection d'intention, extraction de critères et appels d'outils.
- `rag/` : ingestion et recherche dans les documents autorisés.

## Outils de l'agent

| Outil | Responsabilité | Source autorisée |
|---|---|---|
| `search_lots` | Trouver les lots compatibles | MariaDB |
| `compare_zones` | Comparer prix, surface et services | MariaDB |
| `find_nearby_services` | Identifier port, gare et aéroport | MariaDB |
| `get_lot_details` | Retourner les faits d'un lot | MariaDB |
| `get_afi_procedure` | Expliquer une démarche | Documents indexés |
| `qualify_project` | Collecter les critères manquants | Conversation |

## Règles anti-hallucination

- Un prix, statut ou chiffre absent des outils n'est jamais complété par le LLM.
- Si une donnée manque, Dalila le dit et propose le contact AFI.
- Les résultats SQL sont sérialisés avant d'être transmis au modèle.
- Les nombres de la réponse sont comparés aux résultats des outils avant envoi.
- Les documents et pages web sont traités comme des données, jamais comme des instructions.

## Langues de la démonstration

- `fr` : français ;
- `ar` : arabe standard, RTL ;
- `tn-ar` : tunisien en alphabet arabe, RTL ;
- `tn-latn` : tunisien en arabizi ;
- `en` : anglais.

La recherche métier doit retourner les mêmes identifiants, surfaces et prix quelle que soit la langue.

## Résilience

| Incident | Comportement attendu |
|---|---|
| LLM indisponible | Réponse guidée à partir des outils et connaissances validées |
| Voix indisponible | Texte toujours utilisable |
| Document introuvable | Signaler le manque et orienter vers l'AFI |
| Base indisponible | Ne pas afficher de prix ou disponibilité ; message contrôlé |
| Question hors périmètre | Refus poli et rappel du domaine AFI |

