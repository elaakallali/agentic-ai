# AFI Assistants — Dalila & Touhemi

Une seule application Angular et une seule API FastAPI pour deux assistants de l’AFI : **Dalila** (investissement et terrains) et **Touhemi** (marchés publics).

- Dalila : http://127.0.0.1:5173/#/dalila
- Touhemi : http://127.0.0.1:5173/#/touhemi
- Données Touhemi : `data/touhemi/` ; documentation : [docs/touhemi.md](docs/touhemi.md).

Les sections gardent leur état lorsque vous changez d’assistant. Une dictée en cours s’arrête et se finalise dans le brouillon Dalila lors du changement de section.

## Objectif du hackathon

Livrer un parcours démontrable de bout en bout :

1. comprendre une demande en français, arabe, tunisien, arabizi ou anglais ;
2. rechercher des zones et lots dans les données AFI ;
3. afficher les résultats sur une carte ;
4. expliquer la recommandation sans inventer de prix ni de disponibilité ;
5. guider l'investisseur dans les procédures avec des sources ;
6. fonctionner en texte même si l'IA ou la voix est indisponible.

## Architecture du dépôt

```text
dalila-platform/
|-- backend/             API FastAPI et logique métier
|-- frontend/            Interface Angular, recherche et conversation
|-- contracts/           Contrat OpenAPI partagé entre les équipes
|-- database/            Scripts d'import et requêtes MariaDB
|-- documents/           Pipeline documentaire, sans documents sensibles
|-- knowledge_graph/     Ontologie OWL/RDF et requêtes SPARQL
|-- docs/                Architecture, workflow et scénario de démonstration
|-- tests/               Scénarios transverses et jeux de test
`-- .github/             Modèles de contribution et documentation technique
```

## Démarrage prévu

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Le contrat de référence est [contracts/openapi.yaml](contracts/openapi.yaml). Toute modification d'un endpoint commence dans ce fichier.

## Répartition des trois membres

- Membre 1 : données, MariaDB, API FastAPI et intégration.
- Membre 2 : Angular, carte, expérience utilisateur, RTL et voix.
- Membre 3 : agent, multilingue, documents, citations et ontologie.

Consulter [docs/TEAM_WORKFLOW.md](docs/TEAM_WORKFLOW.md) avant de développer.

