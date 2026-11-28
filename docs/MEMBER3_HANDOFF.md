# Livraison membre 3 — Agent, langues et RAG

## Périmètre livré

- anonymisation des données personnelles avant tout appel externe ;
- huit langues, avec deux écritures du tunisien ;
- détection d'intention et extraction des critères du projet ;
- RAG hybride multilingue et citations traçables ;
- ingestion contrôlée des fichiers texte, pages web et PDF ;
- apprentissage contrôlé avec validation humaine, journal et rollback ;
- contrôle anti-hallucination des chiffres et faits à risque ;
- fallback déterministe lorsque le LLM ou les sources sont indisponibles.

L'ontologie appartient au membre 1. La voix et l'interface appartiennent au
membre 2. MariaDB reste la source de vérité des prix et disponibilités.

## Validation rapide

Depuis `backend/` :

```powershell
python -m pytest tests -q
python -m app.evaluation
```

La seconde commande ne nécessite ni Internet, ni token, ni crédit LLM. Elle
mesure la détection linguistique et le RAG sur les neuf variantes techniques :
français, anglais, arabe standard, tunisien arabe, tunisien Arabizi, algérien,
libyen, allemand et turc.

## Démonstration recommandée

1. Poser la même question d'acquisition en allemand puis en arabe.
2. Montrer que la même source AFI est retrouvée.
3. Poser une question contenant un email et expliquer l'anonymisation locale.
4. Couper le fournisseur LLM et montrer que le texte reste disponible.
5. Montrer qu'une question sans source crée une proposition `pending`, jamais
   une connaissance directement publiée.
6. Présenter le contrôle qui rejette un prix ou délai absent des sources.

## Limites annoncées

- la détection dialectale est heuristique et doit être enrichie avec des jeux
  de phrases validés par des locuteurs ;
- le corpus de démonstration doit être remplacé par les documents AFI officiels ;
- les prix et disponibilités ne doivent jamais provenir du LLM ou du corpus ;
- le fournisseur LLM local Ollama sera raccordé séparément après installation.
