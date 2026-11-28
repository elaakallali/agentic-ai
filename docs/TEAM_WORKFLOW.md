# Organisation de l'équipe

## Propriété des zones du dépôt

| Rôle | Dossiers principaux | Évite de modifier |
|---|---|---|
| Data et backend | `backend/`, `database/`, `contracts/` | composants visuels |
| Frontend | `frontend/` | requêtes SQL et agent |
| IA et connaissances | `backend/app/agent/`, `backend/app/rag/`, `documents/`, `knowledge_graph/` | carte et connexion DB |

## Règle de contrat

Le fichier `contracts/openapi.yaml` est le contrat partagé. Un changement de structure JSON doit être validé par les trois membres avant modification.

## Branches suggérées

- `feature/data-api`
- `feature/frontend-map`
- `feature/agent-rag`

Chaque branche reste courte. Intégration toutes les 60 à 90 minutes.

## Definition of Done

Une tâche est terminée lorsque :

- elle respecte le contrat OpenAPI ;
- elle n'introduit aucun secret ou dump dans le dépôt ;
- elle a un test manuel reproductible ;
- elle gère au moins un cas d'erreur ;
- elle ne change pas les faits AFI pendant une traduction.

## Checkpoints

1. **T+15 min** : contrat commun accepté.
2. **T+2 h** : API de recherche, interface simulée et extraction d'intention disponibles.
3. **T+4 h** : parcours chat vers résultats réels intégré.
4. **T+6 h** : langues, citations, voix et secours stabilisés.
5. **T+7 h** : gel des fonctionnalités.
6. **T+8 h** : démonstration et vidéo de secours prêtes.

