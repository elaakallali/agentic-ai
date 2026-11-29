# Runtime Validation Report

**Généré le** : 2026-11-29  
**Cible** : Dalila Platform

## Résumé

| Étape | Statut | Code de sortie | Détails |
|---|---:|---:|---|
| Démarrage | PASS | 0 | FastAPI `/api/v1/health`, Angular, Fuseki, MariaDB et Ollama accessibles |
| Tests backend | PASS | 0 | 136 tests réussis |
| Validation Knowledge Graph | PASS | 0 | 156 977 triplets, ontologies et relations valides |
| TypeScript | PASS | 0 | `ngc --noEmit` |
| Build Angular | PASS | 0 | Build de production généré |
| Tests voix | PASS | 0 | 25 tests réussis |
| Parcours navigateur | PASS | 0 | Question arabizi → FastAPI → Fuseki → 10 cartes Sousse affichées |

## Parcours validés

1. Une question en arabizi contenant `soussa` est normalisée vers Sousse.
2. FastAPI récupère les zones et lots depuis Fuseki.
3. Le contrat `/api/v1/chat` renvoie des objets `LotResult` exploitables par Angular.
4. Angular remplace les exemples par les cartes SOUSSE I et SOUSSE II.
5. La réponse et les cartes indiquent que la disponibilité doit être confirmée auprès de l’AFI.
6. Le formulaire `/api/v1/lots` respecte la région et la surface minimale.

## Environnement

- Node.js : disponible (`v26.13.1`).
- Navigateur : parcours Playwright intégré validé.
- Docker : daemon indisponible ; non requis pour cette exécution locale.
- Infrastructure utilisée : MariaDB/XAMPP, Apache Jena Fuseki, Ollama et Whisper locaux.
- Espace disque après nettoyage : environ 1,72 Go libres.

## Verdict

`overall: PASS` — toutes les commandes de validation ont terminé avec le code de sortie `0`.
