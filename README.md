# Observatoire Baccalauréat & Parcoursup — Hauts-de-France (2024–2025)

Projet d'analyse de données et d'application web interactive réalisé par l'équipe **Close-knit HEROES** (**Diakemba, Émilie, Hélène et Loïc**).

Il étudie les **résultats du baccalauréat** et l'**accès à l'enseignement supérieur via Parcoursup** (hors apprentissage) dans les académies de **Lille** et d'**Amiens** pour les sessions **2024** et **2025**, afin d'objectiver les tensions offre/demande, comparer les territoires, analyser les disparités selon les profils de candidats et dégager des axes d'amélioration pour l'Éducation nationale.

---

## Sommaire

- [Périmètre de l'étude](#périmètre-de-létude)
- [Stack technique](#stack-technique)
- [Architecture du dépôt](#architecture-du-dépôt)
- [Pipeline de données & modélisation](#pipeline-de-données--modélisation)
- [Application Streamlit multipage](#application-streamlit-multipage)
- [Indicateurs clés & charte graphique](#indicateurs-clés--charte-graphique)
- [Installation locale](#installation-locale)
- [Configuration (Authentification & Snowflake)](#configuration-authentification--snowflake)
- [Lancement en local](#lancement-en-local)
- [Déploiement sur Streamlit Community Cloud (avec Snowflake)](#déploiement-sur-streamlit-community-cloud-avec-snowflake)
- [Tests & Intégration Continue (CI)](#tests--intégration-continue-ci)
- [Documentation & livrables](#documentation--livrables)
- [Limites méthodologiques](#limites-méthodologiques)
- [Sécurité](#sécurité)

---

## Périmètre de l'étude

| Critère | Périmètre retenu |
|---|---|
| **Période** | Sessions **2024** et **2025** |
| **Région** | **Hauts-de-France** |
| **Académies** | **Lille** et **Amiens** |
| **Voies du Baccalauréat** | Générale, Technologique et Professionnelle |
| **Sources Open Data** | Résultats du Baccalauréat par académie (`data.gouv.fr`) & Parcoursup 2024/2025 (`data.enseignementsup-recherche.gouv.fr`) |

---

## Stack technique

- **Langage & Data Science** : Python 3.12+ (testé jusqu'à Python 3.14), `pandas`, `numpy`, `pyarrow`, `pillow`
- **Visualisation & Web App** : `streamlit` (`st.navigation`, `AppTest`, `st.secrets`), `plotly`
- **Base de données & Cloud** : **Snowflake** (`snowflake-connector-python[pandas]`, authentification PAT, cache Parquet d'1 h) ; modélisation relationnelle initiale sous **drawDB / PostgreSQL / DBeaver**
- **Déploiement** : **Streamlit Community Cloud** (`share.streamlit.io`) connecté à **Snowflake** (`PCS_DATA.STAGING`) avec repli automatique local sur CSV Silver
- **Sécurité & Authentification** : `argon2-cffi` (hachage Argon2id + liste blanche `allowed_users` + mode *fail-closed*), `python-dotenv`
- **Qualité & CI** : `unittest`, `streamlit.testing.v1.AppTest`, GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)), Git LFS

---

## Architecture du dépôt

```text
Parcoursup-analysis/
├── app.py                            # Point d'entrée de l'application Streamlit multipage
├── auth.py                           # Authentification locale (Argon2id, liste blanche, CLI --hash)
├── utils.py                          # Chargement Snowflake/CSV, filtres globaux, palette « Pigeon irisé »
├── requirements.txt                  # Dépendances légères compatibles Linux (Streamlit Cloud) & Windows
├── .streamlit/
│   ├── config.toml                   # Thème Streamlit « Pigeon irisé »
│   └── secrets.toml.example          # Modèle de configuration [auth], [auth.users] et [snowflake]
├── .github/workflows/
│   └── ci.yml                        # Pipeline CI (garde-fou pages/, syntaxe, 13 tests)
├── 1 - Data/
│   ├── creation_tables.sql           # DDL relationnel (11 tables Parcoursup + 1 table Bac)
│   ├── raw/                          # Jeux de données bruts (CSV suivis via Git LFS)
│   └── staging/                      # Jeux de données nettoyés / couche Silver (CSV)
├── 2 - Nettoyage/                    # Notebooks ETL de préparation et d'import en base
│   ├── nettoyage_baccalaureat.ipynb
│   ├── preparation_import_baccalaureat.ipynb
│   ├── parcoursup_2024.ipynb
│   ├── parcoursup_2025.ipynb
│   └── import_db.ipynb
├── 3 - Exploration/                  # Exploration initiale des données brutes et Silver
│   ├── exploration_baccalaureat.ipynb
│   └── exploration_parcoursup_silver.py
├── 4 - Analyse/                      # Scripts analytiques SQL/Python, client Snowflake & prototype
│   ├── snowflake_client.py           # Client Snowflake (st.secrets / .env, PAT, cache Parquet 1 h)
│   ├── verification_qualite.sql      # Requêtes SQL de contrôle qualité
│   ├── PCS_BAC.py                    # Prototype analytique Streamlit autonome
│   ├── 1_BAC.py … 6_PCS_BAC.py       # Scripts thématiques d'analyse par axe métier
│   ├── graphiques_nettoyage_*.py     # Visualisations avant/après nettoyage
│   └── affichage.py                  # Mise en forme console des DataFrames
├── 5 - App_pages/                    # 9 pages de l'application Streamlit
│   ├── 1_Vue_ensemble.py
│   ├── 2_Baccalaureat.py
│   ├── 3_Offre_et_demande.py
│   ├── 4_Comparaison_academies.py
│   ├── 5_Processus_admission.py
│   ├── 6_Profils_et_disparites.py
│   ├── 7_Croisement_Bac_Parcoursup.py
│   ├── 8_Exploration.py
│   └── 9_Methodologie.py
├── 6 - Images/                       # Logo Close-knit HEROES et bannière d'accueil
├── 7 - Tests/                        # Tests unitaires et tests UI Streamlit (AppTest)
│   ├── test_auth.py
│   └── test_utils.py
├── 8 - Doc/                          # Documentation méthodologique, dictionnaires et charte
└── 9 - Présentation/                 # Mémo projet, compte rendu et présentation PowerPoint
```

---

## Pipeline de données & modélisation

### 1. Nettoyage et préparation (`2 - Nettoyage/`)

Les données brutes (`1 - Data/raw/`) sont nettoyées de manière reproductible avec Python et `pandas` avant leur mise en couche Silver (`1 - Data/staging/`) :

- **Baccalauréat** (`1 - Data/staging/bac_silver.csv`) : filtrage sur 2024–2025 et Lille/Amiens, normalisation des colonnes, harmonisation du sexe et des séries, contrôle à 100 % de cohérence des effectifs (**43 217 → 1 286 lignes**, **22 → 11 colonnes**, **23 → 11 libellés de séries**).
- **Parcoursup** (`1 - Data/staging/parcoursup_2024_silver.csv`, `parcoursup_2025_silver.csv`, consolidés dans `parcoursup_silver.csv`) : nettoyage séparé par session, sélection des variables utiles (**118 → 72 colonnes**), corrections géographiques documentées et traitement des valeurs manquantes (taux de valeurs manquantes ramené de **9,06 %** en 2024 et **9,52 %** en 2025 à **0,00 %** sur les **2 554 lignes** consolidées).

### 2. Modèle relationnel (`1 - Data/creation_tables.sql`)

La base de données comprend **12 tables** :

- **11 tables Parcoursup** reliées par la clé primaire composite `(cod_aff_form, session)` et des clés étrangères vers `localisation` :
  `localisation`, `etablissement`, `formation`, `effectif_general`, `effectif_phase_principale`, `effectif_phase_complementaire`, `classement_etablissement`, `proposition`, `admis`, `pourcentage_admis`, `acces`.
- **1 table indépendante** pour le baccalauréat : `resultats_bac` (les deux sources ne partagent pas d'identifiant individuel ; le croisement s'effectue donc à un niveau agrégé).

### 3. Accès hybride Snowflake + repli local (`utils.py` & `4 - Analyse/snowflake_client.py`)

Au chargement de l'application :
1. **Priorité Snowflake SQL** : interrogation de `PCS_DATA.STAGING` via `SnowflakeClient` (authentification `PROGRAMMATIC_ACCESS_TOKEN` lue depuis `st.secrets["snowflake"]` sur le Cloud ou `.env` en local + cache Parquet local d'1 h + cache Streamlit `@st.cache_data(ttl=3600)`).
2. **Repli automatique local** : si Snowflake n'est pas configuré ou temporairement indisponible, chargement transparent des fichiers Silver `1 - Data/staging/bac_silver.csv` et `1 - Data/staging/parcoursup_silver.csv`.

Les contrôles d'intégrité SQL sont regroupés dans [4 - Analyse/verification_qualite.sql](4%20-%20Analyse/verification_qualite.sql).

---

## Application Streamlit multipage

Point d'entrée : [app.py](app.py).

### Fonctionnalités transverses

- **Accès protégé** : écran de connexion obligatoire avec vérification Argon2id, liste blanche `allowed_users` et verrouillage des routes `st.navigation` ([auth.py](auth.py)).
- **Filtres globaux** dans la barre latérale : sélection de l'**Année** (`Toutes les années`, `2024`, `2025`) et de l'**Académie** (`Toutes les académies`, `Lille`, `Amiens`), partagée entre toutes les pages via `st.session_state`.
- **Export CSV** : téléchargement direct du jeu de données filtré (`Baccalauréat` ou `Parcoursup`) au format CSV (`;`, encodage `utf-8-sig`).

### Pages disponibles (`5 - App_pages/`)

| # | Page | Fichier | Contenu principal |
|---:|---|---|---|
| 1 | 🏠 Vue d'ensemble | [1_Vue_ensemble.py](5%20-%20App_pages/1_Vue_ensemble.py) | Synthèse des KPI globaux Bac & Parcoursup et évolutions 2024–2025 |
| 2 | 🎓 Baccalauréat | [2_Baccalaureat.py](5%20-%20App_pages/2_Baccalaureat.py) | Inscrits, présents, réussite, absentéisme, répartition par voie et série |
| 3 | 📊 Offre et demande | [3_Offre_et_demande.py](5%20-%20App_pages/3_Offre_et_demande.py) | Capacités d'accueil, volume de vœux, tension par formation et secteur |
| 4 | 📍 Comparaison des académies | [4_Comparaison_academies.py](5%20-%20App_pages/4_Comparaison_academies.py) | Comparaison directe Lille vs Amiens (hors filtre académique) |
| 5 | 📈 Processus d'admission | [5_Processus_admission.py](5%20-%20App_pages/5_Processus_admission.py) | Phase principale vs phase complémentaire, classement et rythme des propositions |
| 6 | 👥 Profils et disparités | [6_Profils_et_disparites.py](5%20-%20App_pages/6_Profils_et_disparites.py) | Écarts selon la voie du Bac, le genre (Filles/Garçons) et le statut de boursier |
| 7 | 🔗 Croisement Bac / Parcoursup | [7_Croisement_Bac_Parcoursup.py](5%20-%20App_pages/7_Croisement_Bac_Parcoursup.py) | Mise en regard agrégée diplômés du Bac vs admis Parcoursup par voie et académie |
| 8 | 🔍 Exploration des données | [8_Exploration.py](5%20-%20App_pages/8_Exploration.py) | Consultation interactive tabulaire des jeux de données filtrés |
| 9 | 📚 Méthodologie et limites | [9_Methodologie.py](5%20-%20App_pages/9_Methodologie.py) | Sources, nettoyage, formules d'indicateurs et limites d'interprétation |

Un prototype analytique autonome est également disponible dans [4 - Analyse/PCS_BAC.py](4%20-%20Analyse/PCS_BAC.py).

---

## Indicateurs clés & charte graphique

### Principaux KPI calculés

Les taux globaux sont calculés à partir des **sommes d'effectifs** (jamais par moyenne simple de pourcentages), en excluant les divisions par zéro :

- **Taux de réussite au Bac** : `admis / présents × 100`
- **Taux d'absentéisme** : `(inscrits − présents) / inscrits × 100`
- **Tension Parcoursup** : `nombre de vœux / capacité d'accueil`
- **Ratio de propositions** : `propositions totales / vœux totaux × 100`
- **Part phase principale / complémentaire** : `admis de la phase / admis totaux × 100`
- **Taux de classement (phase principale)** : `candidats classés / candidats en phase principale × 100`

### Charte graphique « Pigeon irisé »

Définie dans [8 - Doc/charte_graphique.md](8%20-%20Doc/charte_graphique.md), [.streamlit/config.toml](.streamlit/config.toml) et [utils.py](utils.py) :

- **Académies** : Lille `#206C75` (bleu irisé) · Amiens `#9474B4` (mauve irisé)
- **Sessions** : 2024 `#454B56` (gris ardoise) · 2025 `#C34E83` (rose framboise)
- **Voies du Bac** : Général `#456BA8` · Technologique `#C58B45` · Professionnel `#398F83`

---

## Installation locale

### Prérequis

- **Python 3.12+**
- **Git LFS** (recommandé lors du clonage pour récupérer les fichiers CSV volumineux)

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

*(Si PowerShell bloque l'activation du script, exécutez une fois : `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.)*

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Configuration (Authentification & Snowflake)

### 1. Authentification Streamlit (obligatoire)

Copiez [.streamlit/secrets.toml.example](.streamlit/secrets.toml.example) vers `.streamlit/secrets.toml` (fichier ignoré par Git) :

```powershell
Copy-Item .streamlit\secrets.toml.example .streamlit\secrets.toml
```

Générez un hash Argon2id pour chaque utilisateur (y compris un compte `formateur` pour le jury / les formateurs) :

```powershell
.\.venv\Scripts\python.exe auth.py --hash --username formateur
```

Renseignez ensuite `allowed_users` et `[auth.users]` dans `.streamlit/secrets.toml`. Tout utilisateur absent de `allowed_users` est refusé, même avec un mot de passe valide :

```toml
[auth]
allowed_users = ["loic", "emilie", "diakemba", "helene", "formateur"]

[auth.users]
loic = "$argon2id$v=19$..."
formateur = "$argon2id$v=19$..."
```

### 2. Connexion Snowflake

- **Option A — Via `.streamlit/secrets.toml` (recommandée pour l'uniformité local / Cloud) :**
  ```toml
  [snowflake]
  account = "ORGANISATION-COMPTE"
  user = "votre_utilisateur"
  token = "votre_programmatic_access_token"
  warehouse = "PARCOURSUP"
  database = "PCS_DATA"
  schema = "STAGING"
  ```
- **Option B — Via un fichier `.env` à la racine du dépôt (ou dans `4 - Analyse/.env`, ignoré par Git) :**
  ```dotenv
  SNOWFLAKE_ACCOUNT=ORGANISATION-COMPTE
  SNOWFLAKE_USER=votre_utilisateur
  SNOWFLAKE_TOKEN=votre_programmatic_access_token
  SNOWFLAKE_WAREHOUSE=PARCOURSUP
  SNOWFLAKE_DATABASE=PCS_DATA
  SNOWFLAKE_SCHEMA=STAGING
  ```

*(Si aucun identifiant Snowflake n'est configuré, l'application bascule automatiquement sur les CSV Silver de `1 - Data/staging/`.)*

---

## Lancement en local

- **Application multipage principale :**
  ```powershell
  .\.venv\Scripts\streamlit.exe run app.py
  ```
  *(ou `streamlit run app.py` si l'environnement `.venv` est activé)*

- **Prototype analytique autonome :**
  ```powershell
  .\.venv\Scripts\streamlit.exe run "4 - Analyse/PCS_BAC.py"
  ```

- **Scripts d'analyse individuels (ex. indicateurs Bac / Parcoursup) :**
  ```powershell
  .\.venv\Scripts\python.exe "4 - Analyse/1_BAC.py"
  ```

---

## Déploiement sur Streamlit Community Cloud (avec Snowflake)

Le dépôt est prêt pour un déploiement direct sur [Streamlit Community Cloud](https://share.streamlit.io/) :

### 1. Prérequis GitHub (Organisation)

Si le dépôt appartient à l'organisation **`Close-knit-HEROES`**, GitHub restreint par défaut l'accès aux applications OAuth tierces :
- **Option 1 (Recommandée)** : un *Owner* de l'organisation autorise **Streamlit** dans *Organization Settings → Third-party Access → OAuth application policy* (ou valide la demande depuis *Request*).
- **Option 2** : forker le dépôt vers un compte GitHub personnel et déployer depuis ce fork.

### 2. Création de l'application sur `share.streamlit.io`

1. Connectez-vous sur [share.streamlit.io](https://share.streamlit.io/) avec GitHub et cliquez sur **Create app → Deploy a public app from GitHub**.
2. Renseignez :
   - **Repository** : `Close-knit-HEROES/Parcoursup-analysis` *(ou votre fork)*
   - **Branch** : `dev` *(ou `main`)*
   - **Main file path** : `app.py`
3. Cliquez sur **Advanced settings… → Secrets** (ou après déploiement : **Manage app → ⋮ → Settings → Secrets**) et collez votre configuration TOML complète :
   ```toml
   [auth]
   allowed_users = ["loic", "emilie", "diakemba", "helene", "formateur"]

   [auth.users]
   loic = "$argon2id$v=19$..."
   emilie = "$argon2id$v=19$..."
   diakemba = "$argon2id$v=19$..."
   helene = "$argon2id$v=19$..."
   formateur = "$argon2id$v=19$..."

   [snowflake]
   account = "ORGANISATION-COMPTE"
   user = "votre_utilisateur"
   token = "votre_programmatic_access_token"
   warehouse = "PARCOURSUP"
   database = "PCS_DATA"
   schema = "STAGING"
   ```
4. Cliquez sur **Save** puis **Deploy!** : Streamlit Cloud installe automatiquement les 9 paquets de [requirements.txt](requirements.txt) et démarre l'application.

### 3. Vérification post-déploiement

- Sans secrets configurés, l'application applique un verrouillage *fail-closed* et bloque l'accès.
- Une fois les secrets enregistrés, connectez-vous (par ex. avec le compte `formateur`) et vérifiez dans la barre latérale la mention :  
  **`Source : Snowflake SQL (PCS_DATA.STAGING — cache 1 h)`**.

---

## Tests & Intégration Continue (CI)

### Exécuter la suite de tests en local

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s "7 - Tests" -v
```

La suite comprend **13 tests** répartis en deux modules :
- [7 - Tests/test_auth.py](7%20-%20Tests/test_auth.py) : hachage/vérification Argon2id et SHA-256 salé, respect de la liste blanche, échec fermé en l'absence de secrets, et tests UI `AppTest` de connexion/navigation/déconnexion sur `app.py` et `4 - Analyse/PCS_BAC.py`.
- [7 - Tests/test_utils.py](7%20-%20Tests/test_utils.py) : chargement des données Silver locales, bascule sur le fallback CSV si Snowflake échoue, lecture de `st.secrets["snowflake"]` sans `.env` (mode Cloud), filtres globaux et cache Parquet de `SnowflakeClient`.

### Workflow GitHub Actions

Sur chaque `push` et `pull_request` vers `dev` et `main`, [.github/workflows/ci.yml](.github/workflows/ci.yml) vérifie :
1. L'absence du dossier legacy `pages/` (remplacé par `5 - App_pages/` avec `st.navigation`).
2. La compilation syntaxique (`py_compile`) de l'ensemble des scripts `.py` du dépôt.
3. L'exécution complète des 13 tests unitaires et `AppTest`.

---

## Documentation & livrables

### Documentation technique et métier (`8 - Doc/`)

- [8 - Doc/methodologie.md](8%20-%20Doc/methodologie.md) — Démarche complète, nettoyage, contrôles qualité, formules KPI et limites
- [8 - Doc/charte_graphique.md](8%20-%20Doc/charte_graphique.md) — Identité visuelle « Pigeon irisé », palette et règles d'accessibilité
- [8 - Doc/selection_kpi_visualisations.md](8%20-%20Doc/selection_kpi_visualisations.md) — Choix des indicateurs et des visualisations par page
- [8 - Doc/dictionnaire_baccalaureat.md](8%20-%20Doc/dictionnaire_baccalaureat.md) — Dictionnaire des variables Baccalauréat
- [8 - Doc/dictionnaire_parcoursup.md](8%20-%20Doc/dictionnaire_parcoursup.md) — Dictionnaire des variables Parcoursup
- [8 - Doc/journal_nettoyage_baccalaureat.md](8%20-%20Doc/journal_nettoyage_baccalaureat.md) — Journal détaillé du nettoyage Baccalauréat
- [8 - Doc/doc_suppression_parcoursup.md](8%20-%20Doc/doc_suppression_parcoursup.md) — Justification des colonnes supprimées sur Parcoursup
- [8 - Doc/preparation_analyse.md](8%20-%20Doc/preparation_analyse.md) — Cadrage et préparation des axes d'analyse
- [8 - Doc/Organisation_préliminaire.md](8%20-%20Doc/Organisation_préliminaire.md) — Organisation agile, sprints et livrables de l'équipe

### Supports de soutenance (`9 - Présentation/`)

- [9 - Présentation/1 - Memo](9%20-%20Pr%C3%A9sentation/1%20-%20Memo) — Mémo complet du cycle de vie du projet
- [9 - Présentation/compte_rendu.md](9%20-%20Pr%C3%A9sentation/compte_rendu.md) — Compte rendu synthétique du projet
- [9 - Présentation/2 - Présentation.pptx](9%20-%20Pr%C3%A9sentation/2%20-%20Pr%C3%A9sentation.pptx) — Support PowerPoint de soutenance

---

## Limites méthodologiques

- **Données agrégées** : aucun identifiant individuel ne permet de suivre un candidat entre le Bac et Parcoursup.
- **Vœux ≠ candidats** : un même candidat formule plusieurs vœux sur Parcoursup.
- **Proposition ≠ acceptation ≠ inscription** : le nombre d'admis ne correspond pas nécessairement aux inscrits définitifs à la rentrée (taux de remplissage apparent).
- **Interprétation des ratios** : le ratio propositions/vœux et la tension ne mesurent pas une probabilité individuelle d'admission.
- **Mobilité géographique** : un bachelier d'une académie peut candidater et être admis dans une autre académie.
- **Corrélation ≠ causalité** : les écarts selon le genre, la bourse ou la voie ne suffisent pas à établir un lien causal.
- **Horizon temporel** : deux sessions (2024 et 2025) permettent d'observer des évolutions à court terme, non une tendance structurelle.

---

## Sécurité

- Ne jamais committer `.streamlit/secrets.toml` ni `.env` (tous deux listés dans [.gitignore](.gitignore)).
- Laisser uniquement des valeurs factices dans [.streamlit/secrets.toml.example](.streamlit/secrets.toml.example).
- Les mots de passe doivent être stockés exclusivement sous forme de hash **Argon2id** générés via `auth.py --hash`.
- En cas d'exposition accidentelle d'un token Snowflake (`SNOWFLAKE_TOKEN`), le révoquer et le régénérer immédiatement dans Snowflake.
