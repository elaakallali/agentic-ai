<p align="center">
  <img src="docs/assets/dalila-mascot.png" alt="Dalila, assistante virtuelle de l’AFI" width="220" />
</p>

<h1 align="center">Dalila Platform</h1>

<p align="center">
  <strong>Multilingual, source-grounded AI assistant for industrial land investment in Tunisia.</strong><br />
  Dalila accompagne les investisseurs dans la recherche de foncier industriel et les démarches de l’Agence Foncière Industrielle (AFI), avec des réponses traçables et une IA locale open source.
</p>

<p align="center">
  <a href="#fonctionnalités">Fonctionnalités</a> ·
  <a href="#architecture">Architecture</a> ·
  <a href="#installation-locale-sous-windows">Installation</a> ·
  <a href="#scénario-de-démonstration">Démonstration</a>
</p>

<p align="center">
  <img alt="Angular 21" src="https://img.shields.io/badge/Angular-21-DD0031?logo=angular&logoColor=white" />
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white" />
  <img alt="Local LLM" src="https://img.shields.io/badge/LLM-Gemma_3%3A1b_local-111827" />
  <img alt="Whisper" src="https://img.shields.io/badge/Voice-faster--whisper_base-4A90E2" />
  <img alt="RDF and Fuseki" src="https://img.shields.io/badge/Knowledge_Graph-RDF%20%2F%20Fuseki-F28C28" />
  <img alt="136 backend tests" src="https://img.shields.io/badge/backend_tests-136_passed-22A06B" />
</p>

## Pourquoi Dalila ?

| Multilingue | Fiable | Agentique | Local-first |
|---|---|---|---|
| Français, arabe, tunisien et Arabizi | Réponses sourcées, garde-fous et confirmation AFI | Détection d’intention, extraction de critères et outils spécialisés | Gemma, Whisper et recherche sémantique exécutables localement |

> **Projet réalisé pendant le Hackathon AGENTIC AFI** — Angular, FastAPI, RAG documentaire, Knowledge Graph RDF/Fuseki, Ollama, Whisper et assistant documentaire Touhemi.

## Sommaire

- [Objectif](#objectif)
- [Fonctionnalités](#fonctionnalités)
- [Architecture](#architecture)
- [Langues](#langues-prises-en-charge)
- [Structure du dépôt](#structure-du-dépôt)
- [Installation](#installation-locale-sous-windows)
- [Lancement](#lancement-de-la-plateforme)
- [API](#api-fastapi)
- [RAG](#rag-documentaire)
- [Knowledge Graph](#knowledge-graph-afi)
- [Voix locale](#dictée-vocale-locale)
- [Sécurité](#sécurité-et-confidentialité)
- [Tests](#tests-et-validation)
- [Démonstration](#scénario-de-démonstration)
- [Limites](#limites-actuelles)

## Objectif

Dalila centralise dans une seule interface :

- la recherche de terrains et de zones industrielles ;
- l’explication des procédures et des documents nécessaires ;
- la consultation de sources AFI ;
- une conversation multilingue adaptée au contexte tunisien ;
- la saisie texte ou vocale ;
- la protection des données personnelles ;
- la génération locale des réponses avec un modèle open source.

Le projet a été reconstruit pendant le Hackathon AGENTIC. Le dépôt contient une application Angular, une API FastAPI, un agent conversationnel, un RAG documentaire, une dictée Whisper locale, un module documentaire Touhemi et un Knowledge Graph AFI.

## Fonctionnalités

### Dalila — assistant investisseur

- conversation via `POST /api/v1/chat` ;
- détection automatique de la langue ;
- détection de l’intention ;
- extraction de la région, de la surface et d’autres critères ;
- conservation du contexte de conversation ;
- recherche RAG dans le corpus documentaire ;
- génération locale avec Gemma via Ollama ;
- réponses accompagnées de sources ;
- mode dégradé si le LLM est indisponible ;
- refus des demandes hors périmètre AFI ;
- garde-fous contre les informations non confirmées ;
- interface inspirée de l’identité visuelle AFI ;
- affichage responsive et prise en charge RTL.

### Recherche foncière

- filtre par région et surface minimale ;
- résultats structurés sous forme de cartes ;
- distinction entre données de démonstration et données validées ;
- aucune disponibilité ni aucun prix garanti sans source officielle.

### Dictée vocale locale

- capture du microphone dans Angular ;
- sélection de la langue de dictée ;
- transcription par `faster-whisper` ;
- modèle `whisper-base` stocké localement ;
- décodage avec FFmpeg en mono 16 kHz ;
- aucun envoi automatique du texte au chatbot ;
- texte transcrit modifiable avant l’envoi ;
- sérialisation des inférences pour limiter la consommation CPU/RAM.

### Touhemi — documents et marchés publics

- second assistant dans la navigation Angular ;
- import contrôlé de PDF, DOCX et XLSX ;
- consultation des documents et du texte extrait ;
- recherche dans les documents ;
- vérification des modèles locaux disponibles.

### Knowledge Graph AFI

- ontologie OWL/RDF modulaire ;
- génération du graphe depuis MariaDB ;
- client Apache Jena Fuseki ;
- requêtes SPARQL ;
- retrievers pour les zones, lots, services, commodités, connaissances, besoins investisseurs et sources ;
- première recherche sémantique multilingue ;
- scripts de validation de l’ontologie et des données.

## Architecture

```text
Utilisateur
    │
    ▼
Angular 21 — interface Dalila / Touhemi
    │ HTTP / JSON — /api/v1/*
    ▼
FastAPI
    ├── confidentialité et anonymisation
    ├── détection de langue et d’intention
    ├── extraction d’entités et contexte conversationnel
    ├── RAG documentaire et recherche zones / lots
    ├── dictée faster-whisper + FFmpeg
    ├── documents Touhemi
    └── orchestrateur agentique
            │
            ▼
       Ollama — Gemma 3:1b

Knowledge Graph
    MariaDB → génération RDF → Apache Jena Fuseki
                               └── RetrievalEngine / SPARQL
```

### Parcours d’une question

```text
Question utilisateur
  → masquage des données personnelles
  → détection de la langue et de l’intention
  → extraction des critères
  → recherche RAG ou structurée
  → construction du contexte avec sources
  → génération Gemma locale
  → contrôles de fiabilité
  → réponse structurée à Angular
```

Le Knowledge Graph est raccordé à FastAPI par un adaptateur interne avec repli automatique vers le RAG documentaire lorsque Fuseki est indisponible. Le point d’entrée public reste `/api/v1/chat` : le frontend n’interroge jamais directement MariaDB ou Fuseki.

## Langues prises en charge

| Langue | Code | Exemple |
|---|---|---|
| Français | `fr` | Quels documents faut-il pour déposer une demande ? |
| Arabe | `ar` | ما هي الوثائق المطلوبة لتقديم المطلب؟ |
| Tunisien en arabe | `tn-ar` | شنوة الأوراق اللازمة باش نقدّم مطلب؟ |
| Tunisien en Arabizi | `tn-latn` | Chnouma les documents bech n9adem demande ? |
| Anglais | `en` | Which documents are required for an application? |

La détection du tunisien et de l’Arabizi repose sur des heuristiques transparentes complétées par le LLM. Les résultats doivent continuer à être évalués avec des exemples réels.

## Principes de confiance

1. Le LLM formule les réponses ; il ne constitue pas une source officielle.
2. Les sources AFI, MariaDB et le Knowledge Graph fournissent les faits.
3. La présence d’un lot dans le graphe ne signifie pas qu’il est actuellement disponible.
4. Les prix, statuts et disponibilités doivent être confirmés auprès de l’AFI.
5. Une information non trouvée doit être signalée, jamais inventée.
6. Les informations personnelles sont masquées avant les traitements qui n’en ont pas besoin.
7. Une panne d’Ollama, de Fuseki ou de la voix ne doit pas empêcher le parcours texte minimal.

## Structure du dépôt

```text
Dalila Platform/
├── backend/                 API FastAPI et logique métier
│   ├── app/
│   │   ├── agent/           langues, intentions, entités, sécurité, orchestration
│   │   ├── api/routes/      chat, santé, zones, lots, voix et Touhemi
│   │   ├── core/            configuration
│   │   ├── rag/             ingestion et retrieval documentaire
│   │   └── schemas/         contrats Pydantic
│   ├── models/              modèles locaux ignorés par Git
│   └── tests/               tests automatisés backend
├── frontend/                application Angular 21
├── knowledge_graph/
│   ├── ontology/            cinq ontologies Turtle
│   ├── client/              client Fuseki
│   ├── queries/             requêtes SPARQL
│   ├── retrieval/           DalilaRetrievalEngine et retrievers
│   ├── semantic/            recherche sémantique expérimentale
│   └── validation/          scripts de validation
├── documents/               corpus, sources et journal d’apprentissage
├── database/                scripts et documentation MariaDB
├── contracts/               contrat OpenAPI
├── docs/                    architecture, démo et workflow
├── .env.example             exemple sans secrets
└── package.json             scripts npm Angular
```

Documentation complémentaire :

- [Architecture](docs/ARCHITECTURE.md)
- [Contrat OpenAPI](contracts/openapi.yaml)
- [Plan de démonstration](docs/DEMO_PLAN.md)
- [Workflow de l’équipe](docs/TEAM_WORKFLOW.md)
- [Passation Agent/RAG](docs/MEMBER3_HANDOFF.md)
- [Corpus documentaire](documents/README.md)
- [Knowledge Graph](knowledge_graph/README.md)

## Installation locale sous Windows

### Prérequis

- Git ;
- Python 3.12 recommandé ;
- Node.js LTS et npm ;
- Ollama ;
- FFmpeg pour la voix ;
- MariaDB pour les données réelles et la régénération RDF ;
- Java et Apache Jena Fuseki pour le Knowledge Graph local.

### 1. Cloner et ouvrir le projet

```powershell
git clone https://github.com/elaakallali/agentic-ai.git
cd agentic-ai
```

La branche d’intégration utilisée pendant le hackathon est `feature/agent-rag`.

### 2. Créer l’environnement Python

```powershell
py -3.12 -m venv .venv-win
.\.venv-win\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
```

### 3. Configurer l’application

```powershell
Copy-Item .env.example .env
```

Configuration locale principale :

```env
APP_ENV=development
FRONTEND_ORIGIN=http://localhost:5173

LLM_PROVIDER=ollama
LLM_MODEL=gemma3:1b
LLM_BASE_URL=http://127.0.0.1:11434/api/chat
LLM_API_KEY=
LLM_TIMEOUT_SECONDS=60
LLM_NUM_CTX=1024
LLM_NUM_PREDICT=512
LLM_NUM_GPU=99

RAG_CORPUS_PATH=../documents/processed/afi_demo.json
LEARNING_JOURNAL_PATH=../documents/learning/journal.jsonl
WHISPER_MODEL_PATH=models/whisper-base

DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=afi_dalila
DB_USER=root
DB_PASSWORD=

FUSEKI_BASE_URL=http://127.0.0.1:3030
FUSEKI_DATASET=dalila
FUSEKI_TIMEOUT_SECONDS=10

SEMANTIC_SEARCH_ENABLED=true
SEMANTIC_MODEL_NAME=paraphrase-multilingual-MiniLM-L12-v2
SEMANTIC_TOP_K=3
SEMANTIC_THRESHOLD=0.35
```

Ne jamais commiter `.env` : il peut contenir des identifiants MariaDB ou des clés privées.

### 4. Installer Ollama et Gemma

Installer Ollama depuis <https://ollama.com/download>, puis :

```powershell
ollama pull gemma3:1b
ollama list
```

Le modèle est servi localement sur `http://127.0.0.1:11434`.

### 5. Installer FFmpeg

```powershell
winget install --id Gyan.FFmpeg.Essentials --exact
ffmpeg -version
```

Le backend sait aussi détecter une installation WinGet lorsque VS Code possède encore un ancien `PATH`.

### 6. Télécharger Whisper Base

Le modèle est ignoré par Git. Depuis la racine :

```powershell
.\.venv-win\Scripts\python.exe -c "from huggingface_hub import snapshot_download; snapshot_download(repo_id='Systran/faster-whisper-base', local_dir='backend/models/whisper-base')"
```

Fichiers essentiels :

```text
backend/models/whisper-base/model.bin
backend/models/whisper-base/config.json
backend/models/whisper-base/tokenizer.json
```

`whisper-base` limite l’espace disque et la RAM. `whisper-large-v3-turbo` est plus précis mais beaucoup plus lourd.

### 7. Installer la recherche sémantique

La dépendance `sentence-transformers` est incluse dans `backend/requirements.txt`. Le modèle multilingue est téléchargé automatiquement lors de la première génération de l’index. Fuseki et le dataset `dalila` doivent être accessibles avant cette commande :

```powershell
.\.venv-win\Scripts\python.exe knowledge_graph\semantic\knowledge_index.py
```

Le fichier généré est `knowledge_graph/data/generated/knowledge_embeddings.json`. Le modèle et l’index restent locaux et ne doivent pas être commités.

### 8. Installer le frontend

```powershell
npm install
```

## Lancement de la plateforme

Quatre services doivent rester ouverts simultanément. MariaDB n’est nécessaire à l’exécution que pour régénérer le RDF ; le chatbot interroge ensuite Fuseki.

### Terminal 1 — Apache Jena Fuseki

Depuis le dossier dans lequel Fuseki a été extrait :

```powershell
.\fuseki-server.bat
```

Vérification : <http://127.0.0.1:3030/>

Le dataset doit porter exactement le nom `dalila`. Si la machine n’est pas encore préparée :

1. ouvrir l’interface Fuseki ;
2. choisir **Manage datasets**, puis **Add new dataset** ;
3. créer le dataset persistant `dalila` ;
4. ouvrir **upload data** et importer `knowledge_graph/data/generated/afi-knowledge-graph.ttl` ;
5. vérifier que le graphe contient environ **156 977 triplets**.

### Terminal 2 — Ollama

```powershell
ollama list
```

### Terminal 3 — Backend

```powershell
cd "C:\chemin\vers\Dalila Platform\backend"
..\.venv-win\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Vérification : <http://127.0.0.1:8000/docs>

Un `404` sur `http://127.0.0.1:8000/` est normal : l’API n’expose pas de page d’accueil.

### Terminal 4 — Frontend

Depuis la racine :

```powershell
npm run dev
```

- Dalila : <http://127.0.0.1:5173/#/dalila>
- Touhemi : <http://127.0.0.1:5173/#/touhemi>

Le proxy Angular transmet `/api/*` vers `http://127.0.0.1:8000`.

## API FastAPI

Base locale : `http://127.0.0.1:8000/api/v1`

| Méthode | Route | Rôle |
|---|---|---|
| `GET` | `/health` | santé du backend |
| `GET` | `/zones` | liste des zones |
| `GET` | `/lots` | recherche de lots |
| `POST` | `/chat` | conversation Dalila |
| `POST` | `/voice/transcribe` | transcription locale |
| `GET` | `/touhemi/health` | santé de Touhemi |
| `GET` | `/touhemi/models` | modèles locaux disponibles |
| `GET` | `/touhemi/documents` | documents importés |
| `POST` | `/touhemi/documents` | import documentaire |
| `GET` | `/touhemi/documents/{id}` | texte extrait |
| `GET` | `/touhemi/documents/{id}/original` | document original |
| `GET` | `/touhemi/search` | recherche documentaire |
| `GET` | `/docs` | Swagger UI, hors `/api/v1` |

### Exemple Chat

```powershell
$body = @{
  message = "Nlawwej 3la terrain industriel fi Sousse, surface 3000 m²."
  language = "tn-latn"
  history = @()
} | ConvertTo-Json -Depth 5

Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/api/v1/chat `
  -ContentType "application/json" `
  -Body $body
```

```json
{
  "message": "…",
  "language": "tn-latn",
  "intent": "search_lots",
  "results": [
    {
      "id": 1,
      "zone_id": "930601",
      "zone_name": "SOUSSE I",
      "lot_number": "1",
      "surface_m2": 44220,
      "price_per_m2": null,
      "status": "unverified",
      "latitude": null,
      "longitude": null,
      "reasons": ["Disponibilité actuelle à confirmer auprès de l’AFI."]
    }
  ],
  "sources": [
    {
      "title": "Knowledge Graph AFI — SOUSSE I",
      "reference": "KG:zone:930601",
      "url": null
    }
  ],
  "degraded_mode": true
}
```

Le tableau `results` alimente directement les cartes Angular. `degraded_mode: true` indique que la formulation générative a été remplacée par une réponse déterministe sûre ; les faits récupérés depuis Fuseki restent disponibles.

## RAG documentaire

Le RAG recherche les fragments pertinents avant d’appeler Gemma :

```text
Question → normalisation → recherche de fragments → contexte + sources
         → Gemma → réponse contrôlée → citations
```

Corpus de démonstration : `documents/processed/afi_demo.json`.

```powershell
cd backend
..\.venv-win\Scripts\python.exe -m app.rag.ingestion `
  --config ..\documents\sources.json `
  --output ..\documents\processed\afi_corpus.json
```

Les réponses du corpus de démonstration ne constituent pas une procédure officielle. Elles doivent être remplacées progressivement par des sources AFI validées.

## Knowledge Graph AFI

Le travail de la branche `hamma` est intégré dans le dépôt.

### Ontologie

Les cinq modules sont dans `knowledge_graph/ontology/` :

- `dalila-core.ttl` ;
- `dalila-geography.ttl` ;
- `dalila-proximity.ttl` ;
- `dalila-investment.ttl` ;
- `dalila-knowledge.ttl`.

État validé :

- 553 triples d’ontologie ;
- 21 classes OWL ;
- 15 propriétés objet ;
- 93 propriétés de données ;
- aucune erreur détectée.

### Données du graphe de développement

| Entité | Volume observé |
|---|---:|
| Zones industrielles | 185 |
| Lots | 6 579 |
| Commodités | 1 501 |
| Services de proximité | 1 628 |
| Besoins investisseurs | 38 |
| Entrées de connaissance | 85 |
| Sources | 150 |

Le graphe contenait environ 156 977 triples. Les RDF générés sont exclus de Git.

### Génération RDF

Après configuration de MariaDB dans `.env` :

```powershell
.\.venv-win\Scripts\python.exe knowledge_graph\generate_graph.py
```

Sortie : `knowledge_graph/data/generated/afi-knowledge-graph.ttl`.

### Fuseki

Endpoints locaux de développement :

```text
http://localhost:3030/
http://localhost:3030/dalila/sparql
http://localhost:3030/dalila/update
```

Ces URL ne représentent pas un serveur partagé. L’endpoint de mise à jour ne doit pas être exposé publiquement sans authentification.

### RetrievalEngine

`knowledge_graph/retrieval/retrieval_engine.py` expose `DalilaRetrievalEngine` pour :

- `zones` ;
- `lots` ;
- `services` ;
- `commodities` ;
- `knowledge` ;
- `investor_needs` ;
- `sources`.

### État d’intégration

Terminé : ontologies, génération RDF, client Fuseki configurable, SPARQL, retrievers, validations, adaptateur FastAPI, provenance dans `/chat`, recherche sémantique multilingue, repli vers le RAG documentaire et alimentation des cartes Angular avec les objets `LotResult` issus de Fuseki.

Le parcours **Angular → FastAPI → Fuseki → Ollama** est validé. Une requête Arabizi contenant `soussa`, `sousa` ou `susa` est normalisée vers Sousse et peut afficher les lots de SOUSSE I et SOUSSE II. Chaque carte et chaque réponse rappellent que la disponibilité doit être confirmée auprès de l’AFI.

Pour une mise en production, il reste à déployer un Fuseki partagé et authentifié, puis à élargir l’évaluation multilingue sur des requêtes réelles.

Il ne faut pas créer une deuxième API ou un deuxième chatbot.

### Qualité des données connue

- 24 lots sans zone correspondante ;
- 103 commodités sans correspondance ;
- 83 lots avec superficie nulle ;
- 30 lots avec superficie négative liée à une valeur source nulle ;
- codes métier et statuts à ne pas interpréter sans dictionnaire officiel.

## Dictée vocale locale

```text
Navigateur → MediaRecorder → POST /voice/transcribe
           → FFmpeg → PCM mono 16 kHz
           → faster-whisper-base → brouillon modifiable
```

La conversion FFmpeg contourne les incompatibilités entre certaines versions de PyAV et `faster-whisper`.

| Statut | Signification |
|---|---|
| `200` | transcription réussie |
| `400` | audio vide, illisible ou rejeté |
| `415` | format audio non accepté |
| `422` | aucune parole fiable détectée |
| `429` | moteur occupé |
| `503` | modèle ou moteur local indisponible |

Le premier appel peut être plus lent pendant le chargement du modèle.

## Sécurité et confidentialité

- `.env`, modèles, dumps SQL, PDF et artefacts générés ignorés par Git ;
- masquage des e-mails, téléphones et données personnelles ;
- aucune conversation utilisée pour entraîner automatiquement le modèle ;
- Ollama et Whisper exécutés localement ;
- limites de taille sur fichiers et enregistrements ;
- validation du type et de l’en-tête des médias ;
- erreurs internes non exposées au navigateur ;
- accès direct du frontend à MariaDB et Fuseki interdit ;
- endpoint d’update Fuseki à protéger ;
- réponses sensibles accompagnées de prudence et de provenance.

## Apprentissage contrôlé

Une question sans source pertinente peut créer une proposition anonymisée en attente de validation. Le journal est append-only.

```powershell
cd backend
..\.venv-win\Scripts\python.exe -m app.agent.learning `
  --journal ..\documents\learning\journal.jsonl `
  list
```

Voir [documents/README.md](documents/README.md).

## Tests et validation

### Backend

```powershell
cd backend
..\.venv-win\Scripts\python.exe -m pytest -q
```

État validé après l’intégration Knowledge Graph, du branchement sémantique et des cartes Angular alimentées par Fuseki : **136 tests réussis**.

Le détail des contrôles est disponible dans [le rapport de validation runtime](docs/runtime-validation-report.md).

### Voix

```powershell
cd backend
..\.venv-win\Scripts\python.exe -m pytest tests\test_voice.py -q
```

### Ontologies

```powershell
.\.venv-win\Scripts\python.exe knowledge_graph\validation\validate_all_ontologies.py
```

### Frontend

```powershell
npm run typecheck
npm run build
npm --workspace frontend run test:speech
```

### Validation manuelle minimale

- une question dans chacune des cinq langues ;
- une recherche par région et surface ;
- une procédure avec source ;
- une question hors périmètre ;
- une demande contenant un e-mail et un téléphone ;
- une indisponibilité temporaire d’Ollama ;
- une dictée française, arabe ou anglaise ;
- l’affichage mobile et RTL.

## Scénario de démonstration

1. Ouvrir Dalila et montrer le choix de langue.
2. Envoyer : `Chneya les terrains disponibles fi soussa, surface 3000 m² ?`
3. Montrer la détection de l’Arabizi, l’intention et les sources.
4. Demander : `ما هي الوثائق المطلوبة لتقديم مطلب؟`
5. Tester le microphone avec une phrase de 4 à 8 secondes.
6. Montrer que la transcription reste modifiable.
7. Montrer Touhemi et l’import documentaire.
8. Présenter l’ontologie et les résultats récupérés depuis Fuseki par `/api/v1/chat`.
9. Préciser qu’un prix ou une disponibilité non confirmés ne sont jamais garantis.

## Workflow Git

Branches utilisées :

- `main` : version stable ;
- `elaa` : contribution frontend ;
- `hamma` : Knowledge Graph ;
- `feature/agent-rag` : branche d’intégration.

Ne jamais commiter `.env`, les modèles, dumps ou graphes générés.

## Limites actuelles

- corpus principal encore démonstratif ;
- routes foncières raccordées au Fuseki local, mais pas encore à un service AFI centralisé garantissant l’état en temps réel ;
- Fuseki reste local et doit être démarré séparément pour chaque démonstration ;
- recherche `sentence-transformers` branchée mais dépendante d’un modèle local non versionné ;
- Arabizi et tunisien à évaluer sur davantage de données ;
- `whisper-base` léger mais moins précis sur les dialectes ;
- anomalies documentées dans les données de lots ;
- statuts, prix et disponibilités à confirmer auprès de l’AFI ;
- déploiement, authentification Fuseki et persistance de production à réaliser.

## Équipe et responsabilités

| Domaine | Responsabilités |
|---|---|
| Frontend | Angular, expérience AFI, responsive, RTL, affichage des sources |
| Agent IA | multilingue, intentions, entités, contexte, confidentialité, RAG, Ollama |
| Voix | capture navigateur, FFmpeg, faster-whisper, brouillon modifiable |
| Knowledge Graph | ontologie, RDF, Fuseki, SPARQL, retrieval, validation |
| Données | MariaDB, qualité, actualisation et sources officielles |
| Intégration | contrat API, tests de bout en bout et gestion des erreurs |

---

**Dalila — comprendre le projet, retrouver les informations pertinentes et guider l’investisseur sans inventer les faits.**
