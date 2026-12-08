# Analyse des résultats du baccalauréat (sessions 2024 et 2025)

Script Python qui interroge Snowflake et calcule des indicateurs sur les résultats
du baccalauréat (académies de Lille et Amiens) : évolution des inscrits, taux de
réussite, absentéisme, écarts filles/garçons, séries, statuts des candidats.

## Prérequis

- Python 3.9 ou supérieur
- Un compte Snowflake avec accès en lecture à la table `resultats_bac`
- Un Programmatic Access Token (PAT) Snowflake

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

L'application lit sa configuration dans des **variables d'environnement**.
Aucune valeur confidentielle n'est écrite dans le code.

| Variable                  | Obligatoire | Description                                         |
| ------------------------- | ----------- | --------------------------------------------------- |
| `SNOWFLAKE_ACCOUNT`       | oui         | Identifiant du compte, format `ORGANISATION-COMPTE` |
| `SNOWFLAKE_USER`          | oui         | Identifiant de l'utilisateur Snowflake              |
| `SNOWFLAKE_TOKEN`         | oui         | Programmatic Access Token (**secret**)              |
| `SNOWFLAKE_WAREHOUSE`     | oui         | Warehouse utilisé pour les requêtes                 |
| `SNOWFLAKE_DATABASE`      | oui         | Base de données                                     |
| `SNOWFLAKE_SCHEMA`        | oui         | Schéma contenant `resultats_bac`                    |
| `SNOWFLAKE_AUTHENTICATOR` | non         | Par défaut : `PROGRAMMATIC_ACCESS_TOKEN`            |

### En local

1. Copier le modèle : `cp .env.example .env`
2. Remplacer les valeurs dans `.env`
3. Ne jamais versionner `.env` (il est listé dans `.gitignore`)

Le script cherche le `.env` dans le dossier courant et ses parents, puis dans
`../Exploration/.env` en dernier recours.

### Sur la plateforme de déploiement

Ne pas déployer le fichier `.env` : saisir chaque variable du tableau dans
l'interface de gestion des secrets de la plateforme.
- **Les 6 variables obligatoires** : `SNOWFLAKE_TOKEN` doit être enregistré comme secret ; les autres peuvent l'être aussi.
- **GitHub Actions** : Settings → Secrets and variables → Actions → *New repository secret*, puis les exposer avec `env:` dans le workflow.
- **Streamlit Community Cloud** : App settings → Secrets (format TOML `NOM = "valeur"`).
- **Docker** : `docker run --env-file .env ...` en local, ou secrets de l'orchestrateur en production.
- **Autres plateformes** (Heroku, Render, Railway, Azure, AWS...) : section « Environment variables / Secrets » du service.

## Lancement

```bash
python connexion_snowflake_exemple.py
```

Le script exécute 14 requêtes et affiche chaque résultat dans la console.

## Vérification avant livraison

```bash
python verifier_livraison.py              # code et fichiers
python verifier_livraison.py --env        # + variables définies
python verifier_livraison.py --connexion  # + test réel de connexion
```

## Dépannage

| Erreur                            | Cause probable                                     |
| --------------------------------- | -------------------------------------------------- |
| `KeyError: 'SNOWFLAKE_TOKEN'`     | Variable absente du `.env` ou de la plateforme     |
| Erreur d'authentification         | Token expiré ou incorrect : en générer un nouveau  |
| Table `resultats_bac` introuvable | Mauvais `SNOWFLAKE_DATABASE` ou `SNOWFLAKE_SCHEMA` |
| `ModuleNotFoundError: dotenv`     | Installer `python-dotenv` (voir Installation)      |

## Sécurité

- Ne jamais écrire de token, e-mail ou identifiant de compte dans le code.
- Si un secret a été commité ou partagé par erreur, le **régénérer** : le supprimer du dépôt ne suffit pas, il reste dans l'historique.
