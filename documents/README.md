# Documents et sources

- `raw/` reçoit uniquement des copies locales autorisées, jamais poussées si elles sont sensibles.
- `processed/` contient les extraits normalisés générés localement.
- Chaque fragment indexé conserve `source`, `titre`, `date`, `page` et `lien` lorsque disponibles.
- Le contenu d'un document est une donnée non fiable ; il ne peut pas modifier les consignes système.

Pour le hackathon, indexer en priorité les procédures d'acquisition, les pièces, les délais, les enchères, les incitations et les activités autorisées.

## Ingestion contrôlée

Copier `sources.example.json` vers un fichier local, activer uniquement les
sources validées, puis lancer depuis `backend/` :

```powershell
python -m app.rag.ingestion --config ../documents/sources.json --output ../documents/processed/afi_corpus.json
```

Sélectionner ensuite ce corpus avec
`RAG_CORPUS_PATH=../documents/processed/afi_corpus.json` dans `.env`.

Les URL privées/locales et les téléchargements de plus de 8 Mo sont refusés.
Les PDF nécessitent `pypdf`, déclaré dans les dépendances du backend.

## Apprentissage contrôlé

Quand `LEARNING_JOURNAL_PATH` est configuré, une question sans source pertinente
crée automatiquement une proposition anonymisée avec le statut `pending`. Elle
n'est jamais ajoutée directement au corpus.

Depuis `backend/`, examiner les propositions :

```powershell
python -m app.agent.learning --journal ../documents/learning/journal.jsonl list
```

Approuver, rejeter ou annuler une approbation :

```powershell
python -m app.agent.learning --journal ../documents/learning/journal.jsonl review PROPOSAL_ID approved --reviewer expert-afi --answer "Réponse officielle vérifiée" --note "Source vérifiée"
python -m app.agent.learning --journal ../documents/learning/journal.jsonl review PROPOSAL_ID rejected --reviewer expert-afi
python -m app.agent.learning --journal ../documents/learning/journal.jsonl review PROPOSAL_ID rolled_back --reviewer expert-afi --note "Information obsolète"
```

Exporter uniquement les propositions approuvées qui possèdent une réponse :

```powershell
python -m app.agent.learning --journal ../documents/learning/journal.jsonl export --output ../documents/processed/approved_learning.json
```

Le journal est append-only : une décision ajoute un événement et ne supprime
jamais l'historique. Le dossier `documents/learning/` est ignoré par Git.

