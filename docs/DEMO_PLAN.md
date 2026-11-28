# Scénario de démonstration

## Scénario principal

Question :

> N7eb na3mel usine agroalimentaire, nlawwej 3la terrain 3000 m² 9rib lel port.

Résultat attendu :

1. langue détectée `tn-latn` ;
2. intention `search_lots` ;
3. secteur `agroalimentaire`, surface `3000`, proximité `port` ;
4. résultats provenant de MariaDB ;
5. marqueurs affichés sur la carte ;
6. justification de chaque résultat ;
7. question suivante sur la procédure ;
8. réponse sourcée et proposition d'action.

## Scénarios complémentaires

- Arabe : demander les pièces d'acquisition et vérifier le RTL.
- Français : comparer deux zones et expliquer les critères.
- Anglais : rechercher une zone bénéficiant d'incitations.
- Hors périmètre : vérifier le refus poli.
- Mode dégradé : couper le LLM et conserver une réponse texte.

## Mesures à annoncer

- temps de réponse ;
- cohérence des chiffres entre langues ;
- taux de scénarios réussis ;
- limites connues de la voix et du tunisien.

Exécuter avant la démonstration :

```powershell
cd backend
python -m app.evaluation
```

Le rapport JSON fournit le taux de réussite et la latence des scénarios hors
réseau. Les huit langues sont couvertes ; le tunisien possède deux variantes
techniques (`tn-ar` et `tn-latn`).

