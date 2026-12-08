# Observatoire Baccalauréat & Parcoursup — Hauts-de-France (2024–2025)

Projet d'analyse de données réalisé par **Close-knit HEROES** pour l'étude des résultats du baccalauréat et des vœux/admissions Parcoursup sur les académies de **Lille** et **Amiens** (sessions **2024** et **2025**).

## Architecture du dépôt

- [app.py](app.py) : point d'entrée de l'application Streamlit multipage (navigation, filtres globaux, export CSV et contrôle d'authentification).
- [auth.py](auth.py) : module d'authentification locale (Argon2id + liste blanche `allowed_users` dans `.streamlit/secrets.toml`) et utilitaire CLI `--hash`.
- [utils.py](utils.py) : chargement des données (`data/staging/*.csv` ou repli Snowflake), filtrage global et palette « Pigeon irisé ».
- `app_pages/` : pages de l'application multipage (`1_Vue_ensemble.py` à `9_Methodologie.py`).
- `Analyse/` : scripts d'exploration SQL/Python, client Snowflake ([snowflake_client.py](Analyse/snowflake_client.py)), contrôles qualité ([verification_qualite.sql](Analyse/verification_qualite.sql)) et prototype autonome ([Apercu_streamlit.py](Analyse/Apercu_streamlit.py)).
- `Nettoyage/` et `Exploration/` : notebooks de préparation, nettoyage et import en base.
- `data/` : jeux de données bruts (`data/raw/`) et nettoyés (`data/staging/`), ainsi que le DDL SQL ([creation_tables.sql](data/creation_tables.sql)).
- `doc/` : documentation méthodologique, dictionnaires de données, choix KPI et charte graphique (« Pigeon irisé »).
- `tests/` : tests unitaires et tests UI Streamlit (`AppTest`).

## Installation

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Configuration

### 1. Authentification Streamlit (obligatoire)

Copiez [.streamlit/secrets.toml.example](.streamlit/secrets.toml.example) vers `.streamlit/secrets.toml` (ce fichier est ignoré par Git), puis générez le hash Argon2id de chaque compte autorisé :

```powershell
.venv\Scripts\python.exe auth.py --hash --username loic
```

Renseignez ensuite `allowed_users` et `[auth.users]` dans `.streamlit/secrets.toml`.

### 2. Connexion Snowflake (optionnelle si les CSV `data/staging/` sont présents)

Créez un fichier `.env` à la racine (ou dans `Analyse/.env`, ignoré par Git) avec :

```dotenv
SNOWFLAKE_ACCOUNT=...
SNOWFLAKE_USER=...
SNOWFLAKE_TOKEN=...
SNOWFLAKE_WAREHOUSE=PARCOURSUP
SNOWFLAKE_DATABASE=PCS_DATA
SNOWFLAKE_SCHEMA=STAGING
```

## Lancement

- **Application multipage principale :**
  ```powershell
  .venv\Scripts\streamlit.exe run app.py
  ```
- **Prototype analytique autonome :**
  ```powershell
  .venv\Scripts\streamlit.exe run Analyse/Apercu_streamlit.py
  ```

## Tests

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```
