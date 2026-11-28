# Dalila Platform

> Assistante agentique multilingue pour accompagner les investisseurs de
> l’Agence Foncière Industrielle tunisienne.

<p align="center">
  <img src="docs/assets/dalila-mascot.png" alt="Dalila, mascotte virtuelle de l’AFI" width="320" />
</p>

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-TypeScript-61DAFB?logo=react&logoColor=black)
![Ollama](https://img.shields.io/badge/LLM-Ollama_local-black)
![Tests](https://img.shields.io/badge/tests-86_passed-brightgreen)

## Pourquoi Dalila ?

Trouver un terrain industriel demande de comprendre le projet, comparer des
zones, consulter des données fiables et suivre plusieurs procédures. **Dalila**
réunit ces étapes dans une expérience conversationnelle reliée à la carte AFI.

L’assistante peut :

- comprendre une demande dans **8 langues** ;
- gérer le tunisien en alphabet arabe et en Arabizi ;
- extraire la surface, le secteur, la région et la proximité recherchée ;
- retrouver des procédures et documents avec un RAG multilingue ;
- citer les sources utilisées ;
- protéger les données personnelles avant tout appel externe ;
- rejeter les prix, surfaces, dates ou délais inventés par un LLM ;
- continuer à répondre en mode texte si le LLM ou la voix est indisponible.

## Langues prises en charge

| Langue | Code API | Exemple |
|---|---:|---|
| Français | `fr` | Où trouver un terrain industriel ? |
| Arabe standard | `ar` | أين أجد أرضًا صناعية؟ |
| Tunisien — arabe | `tn-ar` | وين نلقى أرض صناعية؟ |
| Tunisien — Arabizi | `tn-latn` | win nal9a terrain industriel? |
| Anglais | `en` | Where can I find industrial land? |
| Algérien | `dz` | واش كاين أرض صناعية؟ |
| Libyen | `ly` | نبي نلقى أرض صناعية |
| Allemand | `de` | Wo finde ich ein Industriegrundstück? |
| Turc | `tr` | Sanayi arsasını nerede bulabilirim? |

Le jury demande huit langues. Le tunisien possède deux variantes d’écriture,
ce qui donne **neuf codes techniques** dans le contrat API.

## Parcours principal

```text
Investisseur
     │
     ▼
Interface React + carte AFI
     │  POST /api/v1/chat
     ▼
API FastAPI
     │
     ├── anonymisation des données personnelles
     ├── détection de langue et d’intention
     ├── extraction des critères du projet
     ├── recherche MariaDB des terrains
     ├── recherche documentaire RAG
     ├── génération locale avec Ollama
     └── contrôle anti-hallucination + citations
            │
            ▼
Réponse, terrains structurés et sources
```

### Principes de confiance

1. **MariaDB est la source de vérité** pour les prix, surfaces, statuts et
   disponibilités.
2. Le LLM formule et explique ; il ne crée jamais un terrain ou un prix.
3. Une réponse LLM sans source RAG est rejetée.
4. Les données personnelles détectées sont masquées avant un appel externe.
5. Une lacune documentaire devient une proposition à valider, jamais une
   connaissance publiée automatiquement.

## Architecture du dépôt

```text
Dalila Platform/
├── backend/             API FastAPI, agent, sécurité et RAG
├── frontend/            React, TypeScript, carte et conversation
├── contracts/           contrat OpenAPI partagé
├── database/            schéma, imports et requêtes MariaDB
├── documents/           sources, ingestion et corpus RAG
├── knowledge_graph/     ontologie OWL/RDF et requêtes SPARQL
├── docs/                architecture, workflow et démonstration
└── tests/               scénarios transverses
```

Documentation utile :

- [Architecture](docs/ARCHITECTURE.md)
- [Contrat OpenAPI](contracts/openapi.yaml)
- [Plan de démonstration](docs/DEMO_PLAN.md)
- [Workflow de l’équipe](docs/TEAM_WORKFLOW.md)
- [Passation du membre 3](docs/MEMBER3_HANDOFF.md)
- [Documents et apprentissage contrôlé](documents/README.md)

## Démarrage rapide

### 1. Prérequis

- Python 3.11 ou plus récent ;
- Node.js 20 ou plus récent ;
- MariaDB pour les données réelles ;
- Ollama pour le modèle local.

### 2. Configuration

Depuis la racine du projet :

```powershell
Copy-Item .env.example .env
```

Ne jamais commiter `.env`. Il peut contenir un mot de passe MariaDB ou un token
de fournisseur externe.

Configuration locale Ollama recommandée :

```env
LLM_PROVIDER=ollama
LLM_MODEL=dalila-qwen
LLM_BASE_URL=http://127.0.0.1:11434/api/chat
LLM_API_KEY=
```

### 3. Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Points d’accès :

| Méthode | URL | Rôle |
|---|---|---|
| `GET` | `/api/v1/health` | état du backend |
| `GET` | `/api/v1/zones` | zones industrielles |
| `GET` | `/api/v1/lots` | recherche structurée de terrains |
| `POST` | `/api/v1/chat` | conversation Dalila |
| `GET` | `/docs` | documentation interactive FastAPI |

### 4. Frontend

Dans un deuxième terminal :

```powershell
cd frontend
npm install
npm run dev
```

L’interface est servie par défaut sur `http://localhost:5173`.

### 5. Ollama

Télécharger puis tester le modèle :

```powershell
ollama pull qwen3:4b
ollama create dalila-qwen -f ollama/Modelfile
ollama run dalila-qwen
```

Ollama répond localement sur `http://127.0.0.1:11434`. Un compte Ollama n’est
pas nécessaire pour le fonctionnement local.

## Exemple de requête

```powershell
$body = @{
  message = "N7eb na3mel usine agroalimentaire, nlawwej 3la terrain 3000 m² 9rib lel port."
  language = "tn-latn"
  history = @()
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri http://localhost:8000/api/v1/chat `
  -ContentType "application/json" `
  -Body $body
```

Réponse contractuelle :

```json
{
  "message": "…",
  "language": "tn-latn",
  "intent": "search_lots",
  "results": [],
  "sources": [],
  "degraded_mode": false
}
```

## RAG et sources AFI

Le pipeline accepte des fichiers texte, des PDF et des URL publiques approuvées.
Chaque fragment conserve son titre, sa référence, sa date, sa page et son lien.

```powershell
cd backend
python -m app.rag.ingestion `
  --config ../documents/sources.json `
  --output ../documents/processed/afi_corpus.json
```

Puis sélectionner le corpus dans `.env` :

```env
RAG_CORPUS_PATH=../documents/processed/afi_corpus.json
```

## Apprentissage contrôlé

Une question sans source pertinente crée une proposition anonymisée `pending`.
Un expert AFI peut l’approuver, la rejeter ou annuler une approbation. Le journal
est append-only afin de préserver l’historique des décisions.

```powershell
cd backend
python -m app.agent.learning `
  --journal ../documents/learning/journal.jsonl `
  list
```

Consulter [documents/README.md](documents/README.md) pour les commandes de revue,
rollback et export.

## Tests et évaluation

### Suite automatisée

```powershell
cd backend
python -m pytest tests -q
```

État actuel : **86 tests réussis**.

### Évaluation jury hors ligne

```powershell
cd backend
python -m app.evaluation
```

Cette commande ne consomme aucun token et vérifie :

- les neuf variantes linguistiques ;
- la récupération de la même source dans plusieurs langues ;
- l’anonymisation des données personnelles ;
- le rejet des chiffres inventés ;
- le rejet d’une réponse sans source ;
- la latence du pipeline local.

## Répartition de l’équipe

| Membre | Responsabilités principales |
|---|---|
| Membre 1 | MariaDB, API métier, ontologie OWL/RDF, SPARQL et intégration |
| Membre 2 | React, carte AFI, expérience utilisateur, RTL et voix |
| Membre 3 | Agent, multilingue, confidentialité, RAG, citations, garde-fous et apprentissage contrôlé |

Les changements du contrat [OpenAPI](contracts/openapi.yaml) doivent être
coordonnés entre les trois membres.

## Limites actuelles

- Les routes zones et lots attendent encore leur raccordement aux données
  MariaDB réelles.
- Le corpus inclus est un corpus de démonstration à remplacer par des sources
  AFI officielles validées.
- La détection des dialectes repose sur des heuristiques transparentes ; elle
  doit être enrichie avec davantage de phrases validées par des locuteurs.
- La voix, la carte finale et l’ontologie complète sont intégrées par les autres
  membres de l’équipe.
- Hugging Face peut nécessiter des crédits ; Ollama assure le mode local sans
  dépendance à ces crédits.

## Sécurité

- `.env`, PDF locaux, dumps SQL et journaux d’apprentissage sont ignorés par Git.
- Les URL RAG privées ou locales sont bloquées.
- Les téléchargements documentaires sont limités à 8 Mo.
- Le contenu récupéré est traité comme une donnée non fiable et ne peut pas
  remplacer les instructions système.
- Les erreurs du LLM, du journal ou de la voix ne doivent jamais bloquer le
  parcours texte.

---

**Dalila — comprendre le projet, retrouver les bonnes informations et guider
l’investisseur sans inventer les faits.**
