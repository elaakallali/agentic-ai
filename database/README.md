# Base de données

La base AFI reste une dépendance locale et ne doit pas être copiée dans Git.

## Environnement de démonstration

1. Démarrer MariaDB depuis XAMPP.
2. Créer une base `afi_dalila` en UTF-8.
3. Importer localement le dump fourni par l'AFI.
4. Copier `.env.example` vers `.env` et adapter la connexion.
5. Utiliser un compte en lecture seule lorsque possible.

## Tables prioritaires

- `zones`
- `lots`
- `zone_commodites`
- `zone_services`
- `zone_documents`
- `chatbot_connaissances`
- `chatbot_sources`

Les codes de statut et règles de disponibilité doivent être documentés dans `database/status-codes.md` après inspection des données réelles.

