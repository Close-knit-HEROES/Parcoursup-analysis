# Mémo complet du projet — Observatoire Baccalauréat & Parcoursup (Hauts-de-France, 2024–2025)

Ce mémo retrace **l'ensemble du parcours du projet**, de l'exploration initiale des fichiers bruts et des arbitrages d'équipe jusqu'au nettoyage, à la modélisation, au déploiement Streamlit sécurisé et à la préparation de la présentation finale (`2 - Présentation`, soutenance de 20 minutes).

---

## 1. Contexte, équipe et organisation Agile

- **Cabinet fictif** : **Close-knit HEROES**, PME spécialisée en analyse de données (**Diakemba, Émilie, Hélène et Loïc**).
- **Commanditaire** : Ministère de l'Éducation nationale.
- **Mission** : analyser les résultats du baccalauréat et l'accès à l'enseignement supérieur via Parcoursup (hors apprentissage) dans les **Hauts-de-France** (académies de **Lille** et d'**Amiens**, sessions **2024** et **2025**), afin d'identifier les tensions et points de friction et proposer des axes d'amélioration concrets.
- **Organisation Agile** :
  - **Daily quotidiens** (*hier / aujourd'hui / blocages*) et préparation de la journée du lendemain.
  - **Kanban** (*Ready / Done*), **Planning Poker** (estimation 1 à 8), **Scrum Master tournant** chaque jour.
  - **Workflow Git collaboratif** : une branche par membre (`dia`, `emilie`, `loic`, etc.), commits quotidiens même en cours de travail, `git pull origin dev` systématique et intégration par Pull Requests (`#156` à `#170`) sur `dev`.
  - **2 Sprints** :
    - **Sprint 1 (24–30 nov.)** : cadrage, exploration, revue collaborative, nettoyage Python, modélisation drawDB / PostgreSQL / DBeaver + démo de 10 min et rétrospective de 15 min.
    - **Sprint 2 (1–10 déc.)** : migration Snowflake, contrôles qualité SQL, analyses thématiques, dashboard Streamlit multipage collaboratif, sécurisation, tests & CI, réorganisation du dépôt et soutenance finale.

---

## 2. Frise chronologique des étapes clés

| Date | Jalons & décisions majeures |
|---|---|
| **24/11** | Cadrage métier (Close-knit HEROES / Éducation nationale) et récupération des 3 jeux Open Data officiels (Bac + Parcoursup 2024 & 2025). |
| **25/11** | **Phase 1 — Exploration sans rien corriger** : inspection des CSV (`describe()`, valeurs distinctes, anomalies), revue collégiale des colonnes sur **Google Sheets**, définition du **MVP** (Hauts-de-France 2024 + 2025), rédaction des dictionnaires (`.docx` → `.md`) et première maquette relationnelle sur **drawDB**. |
| **26/11** | Vérification croisée dictionnaire ↔ schéma **drawDB**, arbitrages collectifs sur les colonnes (retrait des mentions Parcoursup, conservation de `session`, discussion `selectivite`), contrôle des contraintes PostgreSQL (`NULL`/`NOT NULL`, types, limite de **63 caractères** des noms de colonnes). Répartition : 3 personnes sur le nettoyage Python, 1 personne sur la préparation DBeaver. |
| **27/11** | Nettoyage Python approfondi des valeurs vides (`str.strip() == ""`), corrections géographiques documentées (Corse 2A/2B, communes, TOM/Étranger), harmonisation finale du nommage SQL et passage des champs en `NOT NULL`. |
| **30/11** | **Pipeline PostgreSQL / DBeaver** : exécution de `creation_tables.sql`, import via `import_db.ipynb`, suppression finale de `selectivite` (`ALTER TABLE`), contrôle de volumétrie SQL (`UNION ALL` des `COUNT(*)` sur les 12 tables) + **Démo Sprint 1**. |
| **01/12** | Vérifications SQL post-import et **migration vers Snowflake** (`PCS_DATA.STAGING`) pour centraliser l'accès aux données de l'équipe. |
| **03–09/12** | Conventions des scripts d'analyse (`[chapitre]_BAC.py` / `[chapitre]_PCS.py`), rédaction du **guide de développement collaboratif Streamlit**, développement parallèle des 9 pages sur la charte **« Pigeon irisé »**, authentification sécurisée (`auth.py`), 12 tests automatisés et pipeline GitHub Actions + Git LFS. |
| **10/12** | Réorganisation complète du dépôt en **9 dossiers numérotés** (`1 - Data's` à `9 - Présentation`), mise à jour de l'ensemble des chemins/tests/CI/README, et préparation de la soutenance finale. |

---

## 3. Étape 1 — Sources Open Data et exploration initiale (sans correction)

**Dossiers** : `1 - Data's/raw/` et `3 - Exploration/`

### 3.1. Sources officielles retenues
- **Baccalauréat par académie** (`data.gouv.fr/explore/le-baccalaureat-par-academie`) : **43 217 lignes × 22 colonnes**.
- **Parcoursup 2024** (`data.enseignementsup-recherche.gouv.fr/.../fr-esr-parcoursup_2024/`, du 17 janvier au 12 septembre 2024, hors apprentissage) : **14 079 lignes × 118 colonnes** (**9,06 %** de valeurs manquantes).
- **Parcoursup 2025** (`data.enseignementsup-recherche.gouv.fr/.../fr-esr-parcoursup/`, du 15 janvier au 10 septembre 2025, hors apprentissage) : **14 252 lignes × 118 colonnes** (**9,52 %** de valeurs manquantes).

### 3.2. Constats d'exploration (`exploration_baccalaureat.ipynb`, Google Sheets collaboratifs)
Avant d'écrire la moindre règle de correction, l'équipe a observé et recensé les pièges des données brutes :
- **Sexe côté Bac** : 4 modalités pour 2 catégories (`GARCONS`/`MASCULIN`, `FILLES`/`FEMININ`).
- **Académies** : 33 académies côté Parcoursup contre 30 côté Bac (libellés en majuscules côté Bac vs casse mixte côté Parcoursup).
- **Petits effectifs** : de nombreuses lignes Bac comptent 5 inscrits ou moins → nécessité d'agréger avant de calculer des taux.
- **Colonnes très lacunaires sur Parcoursup** : plusieurs variables dépassent 90 % de vides (internat CPGE, concours communs, identifiants Paysage, groupes 2 et 3).
- **Piège des moyennes de pourcentages** : une moyenne simple des taux par formation fausse le taux réel d'un territoire → obligation de pondérer par les effectifs (somme des numérateurs / somme des dénominateurs).
- **Revue collaborative** : mise en ligne des fichiers Parcoursup 2024 et 2025 sur **Google Sheets** pour visualiser et valider en groupe le tri des colonnes, puis formalisation dans les dictionnaires (`8 - Doc/dictionnaire_baccalaureat.md` et `dictionnaire_parcoursup.md`) et automatisation complète en Python pour la reproductibilité.

---

## 4. Étape 2 — Nettoyage reproductible en Python (couche Silver)

**Dossiers** : `2 - Nettoyage/` → sorties dans `1 - Data's/staging/`  
**Justifications & visuels** : `8 - Doc/journal_nettoyage_baccalaureat.md`, `8 - Doc/doc_suppression_parcoursup.md`, `4 - Analyse/graphiques_nettoyage_bac.py` et `graphiques_nettoyage_parcoursup.py`.

### 4.1. Baccalauréat (`nettoyage_baccalaureat.ipynb`, `preparation_import_baccalaureat.ipynb`)
- **Filtrage sur le périmètre MVP** : sessions **2024** et **2025**, académies de **Lille** et d'**Amiens** (exclusion des lignes hors Hauts-de-France).
- **Suppression de 11 colonnes non pertinentes** : `Code académie` (absent de Parcoursup et redondant), spécialités, détail 1er/2nd groupe et détail des mentions.
- **Harmonisation et normalisation** :
  - Noms de colonnes en `snake_case`, minuscules, sans accents ni espaces.
  - Académies : `LILLE` → `Lille`, `AMIENS` → `Amiens`.
  - Sexe unifié : `GARCONS`/`MASCULIN` → `Masculin`, `FILLES`/`FEMININ` → `Féminin`.
  - Séries harmonisées (ex. `BAC STMG` → `STMG`) : **23 → 11 libellés** sur le périmètre.
- **Contrôle des doublons, valeurs nulles et cohérence des effectifs (100 % conformes sur 1 286 lignes)** :
  1. `nb_presents <= nb_inscrits`
  2. `nb_admis_totaux <= nb_presents`
  3. `nb_admis_totaux + nb_refuses_totaux == nb_presents`

| Jeu Baccalauréat | Lignes | Colonnes | Libellés de séries | Valeurs manquantes |
|---|---:|---:|---:|---:|
| Brut (`raw`) | 43 217 | 22 | 23 | 0,00 % |
| Silver (`bac_silver.csv`) | **1 286** | **11** | **11** | **0,00 %** |

### 4.2. Parcoursup 2024 & 2025 (`parcoursup_2024.ipynb`, `parcoursup_2025.ipynb`)
Les deux millésimes ont été nettoyés séparément puis consolidés :
- **Sélection des variables utiles (118 → 72 colonnes)** :
  - Retrait des doublons de filières (détaillée, très détaillée, agrégée, bis), des colonnes hors périmètre (internat CPGE, identifiants Paysage, liens URL, coordonnées, concours communs, détail des mentions pour rester cohérent avec le Bac) et des colonnes trop vides (rangs/regroupements groupes 2 et 3, admis du même établissement, `lib_grp1` : 737 vides au national / 61 en HDF, `taux_acces_ens` : 91 vides / 17 en HDF).
  - **Arbitrages d'équipe** : conservation de `session` (indispensable pour comparer 2024 et 2025 et construire la clé composite) et retrait final de `selectivite` (`ALTER TABLE public.formation DROP COLUMN selectivite`).
- **Corrections géographiques explicites avant filtrage régional** (détection des chaînes vides via `str.strip() == ""`) :
  - `dep` : correction des codes Corse (`2A`, `2B`) et complétion de **72 valeurs vides** à partir de `dep_lib`.
  - `dep_lib` : remplissage des valeurs manquantes (**2 en 2024**, **1 en 2025** → `Haute-Corse`) et distinction de « Corse » via `ville_etab` (`Sarrola-Carcopino` → `Corse-du-Sud`, `Borgo` → `Haute-Corse`).
  - `region_etab_aff` : complétion de **91 valeurs vides en 2024** (`99` → `Étranger`, `987` → `Polynésie française`) et **97 en 2025** (`988` → `Nouvelle-Calédonie`, `99` → `Étranger`, `987` → `Polynésie française`).
- **Filtrage régional** sur Lille et Amiens, puis **consolidation** dans `1 - Data's/staging/parcoursup_silver.csv`.

| Jeu Parcoursup | Lignes | Colonnes | Taux de valeurs manquantes |
|---|---:|---:|---:|
| 2024 brut | 14 079 | 118 | 9,06 % |
| 2024 Silver (`parcoursup_2024_silver.csv`) | **1 282** | **72** | **0,00 %** |
| 2025 brut | 14 252 | 118 | 9,52 % |
| 2025 Silver (`parcoursup_2025_silver.csv`) | **1 272** | **72** | **0,00 %** |
| **Consolidé (`parcoursup_silver.csv`)** | **2 554** | **72** | **0,00 %** |

*(Précision méthodologique : le passage à 0,00 % provient de l'effet combiné des corrections géographiques, de la suppression des colonnes lacunaires/hors périmètre et du filtrage sur les Hauts-de-France.)*

---

## 5. Étape 3 — Modélisation relationnelle (drawDB → PostgreSQL/DBeaver → Snowflake)

**Fichiers** : `1 - Data's/creation_tables.sql`, `2 - Nettoyage/import_db.ipynb`, `4 - Analyse/snowflake_client.py`, `utils.py`

1. **Conception sur drawDB & contraintes PostgreSQL** :
   - Alignement strict des noms de colonnes CSV ↔ SQL en respectant la **limite de 63 caractères** imposée par PostgreSQL.
   - Validation des types (`TEXT`, `INTEGER`, `NUMERIC`) et passage de l'ensemble des colonnes retenues en `NOT NULL` après nettoyage.
   - Découpage en **12 tables** :
     - **11 tables Parcoursup** liées par la **clé primaire composite `(cod_aff_form, session)`** et des clés étrangères vers `localisation` : `localisation`, `etablissement`, `formation`, `effectif_general`, `effectif_phase_principale`, `effectif_phase_complementaire`, `classement_etablissement`, `proposition`, `admis`, `pourcentage_admis`, `acces`.
     - **1 table indépendante `resultats_bac`** (absence d'identifiant candidat commun entre Bac et Parcoursup → croisements uniquement à un niveau agrégé).
2. **Déploiement & vérification sous PostgreSQL / DBeaver** :
   - Exécution de `creation_tables.sql` dans DBeaver, alimentation des 12 tables via `import_db.ipynb` (`SQLAlchemy`), puis contrôle SQL des comptages (`UNION ALL` de `COUNT(*)` sur les 12 tables).
3. **Migration Cloud sur Snowflake (`PCS_DATA.STAGING`)** :
   - Centralisation de la base dans Snowflake afin que les 4 membres et le dashboard interrogent la même source SQL.
   - Client Python `4 - Analyse/snowflake_client.py` (`SnowflakeClient`) avec authentification **Programmatic Access Token (PAT)** via `.env`, **cache Parquet local d'1 h** (`.cache_snowflake/`) + cache Streamlit `@st.cache_data(ttl=3600)`.
   - **Repli automatique local (`fallback`)** dans `utils.py` : si Snowflake est indisponible ou sans `.env`, l'application bascule automatiquement sur les CSV Silver (`1 - Data's/staging/`).

---

## 6. Étape 4 — Contrôles qualité SQL, analyses métier et chiffres clés

**Dossier** : `4 - Analyse/`

### 6.1. Contrôle qualité SQL (`verification_qualite.sql`)
- Vérification des séries du Baccalauréat, absence de doublons sur `(cod_aff_form, session)`, structure et inventaire des colonnes, détection des `NULL` (candidatures, classements), suivi des intitulés de formations et des formations communes entre Lille et Amiens, contrôle de cohérence des effectifs et détection des valeurs atypiques.
- **Principe de transparence** : les anomalies intrinsèques aux données officielles sont documentées et conservées sans retouche arbitraire.

### 6.2. Analyses thématiques (`1_BAC.py` … `6_PCS_BAC.py`, `PCS_BAC.py`)
- Scripts organisés par axe métier selon la convention `[chapitre]_BAC.py` / `[chapitre]_PCS.py` / `[chapitre]_PCS_BAC.py`.
- Règles de calcul communes : taux calculés sur les **sommes d'effectifs**, exclusion des divisions par zéro (formations sans capacité exploitable exclues du numérateur et du dénominateur pour la tension), écarts entre taux exprimés en **points de pourcentage**.

### 6.3. Chiffres clés vérifiés à retenir pour l'oral

- **Baccalauréat (Lille + Amiens)** :
  - **2024** : 67 834 inscrits · 67 431 présents · 60 776 admis · **90,13 %** de réussite · 0,59 % d'absentéisme.
  - **2025** : 67 481 inscrits · 67 080 présents · 60 686 admis · **90,47 %** de réussite (+0,34 pt) · 0,59 % d'absentéisme.
  - **Académies (cumul 2024–2025)** : **Lille** 92 837 inscrits, **90,74 %** de réussite vs **Amiens** 42 478 inscrits, **89,34 %** de réussite.
  - **Voies (cumul 2024–2025)** : Général **96,16 %** (52,05 % des bacheliers) · Technologique **89,75 %** (19,82 %) · Professionnel **81,46 %** (28,13 %).

- **Parcoursup (Lille + Amiens)** :
  - **2024** : 1 282 formations · 75 216 places · 933 586 vœux · 62 934 admis (**90,48 %** en phase principale, **9,52 %** en phase complémentaire) · tension **12,41 vœux/place** · ratio propositions/vœux **41,31 %**.
  - **2025** : 1 272 formations · 74 817 places (−0,53 %) · 991 787 vœux (+6,23 %) · 64 753 admis (**90,57 %** PP, **9,43 %** PC) · tension **13,26 vœux/place** (+0,85) · ratio propositions/vœux **38,14 %** (−3,17 pts).
  - **Académies (cumul 2024–2025)** : **Lille** concentre ~78 % des places (117 123 places, 1 544 688 vœux, tension **13,19**) vs **Amiens** (32 910 places, 380 685 vœux, tension **11,57**).

- **Croisement Bac ↔ Parcoursup (2024–2025)** :
  - **Voie générale** : 52,05 % des bacheliers → **67,87 %** des néobacheliers admis sur Parcoursup (+15,82 pts).
  - **Voie technologique** : 19,82 % des bacheliers → **19,30 %** des néobacheliers admis (quasi-équilibre).
  - **Voie professionnelle** : 28,13 % des bacheliers → **12,82 %** des néobacheliers admis (−15,31 pts : insertion directe, apprentissage hors Parcoursup et accès plus sélectif dans le supérieur).

---

## 7. Étape 5 — Application Streamlit multipage et charte « Pigeon irisé »

**Fichiers** : `app.py`, `utils.py`, `5 - App_pages/`, `6 - Images/`, `.streamlit/config.toml`, `8 - Doc/charte_graphique.md`

### 7.1. Architecture collaborative
Un guide interne a encadré le travail parallèle des 4 membres :
- **`app.py`** : point d'entrée unique, authentification, navigation `st.navigation`, filtres globaux (Année, Académie) et export CSV filtré (`;`, `utf-8-sig`).
- **`utils.py`** : chargement hybride Snowflake/CSV, colonnes calculées communes (`academie`, `source`, `admis_total`, `propositions_totales`, `secteur`), fonction `appliquer_filtres()` et palettes centralisées.
- **`st.session_state`** : partage des données filtrées (`df_bac_filtre`, `df_pcs_filtre`) et complètes (`df_bac`, `df_pcs`) à toutes les pages — avec gestion du cas particulier de la page *Comparaison des académies* qui conserve Lille et Amiens même si une seule académie est sélectionnée dans la barre latérale.

### 7.2. Charte graphique commune « Pigeon irisé »
- **Académies** : Lille `#206C75` (bleu irisé) · Amiens `#9474B4` (mauve irisé).
- **Sessions** : 2024 `#454B56` (gris ardoise) · 2025 `#C34E83` (rose framboise).
- **Voies du Bac** : Général `#456BA8` · Technologique `#C58B45` · Professionnel `#398F83`.
- **Identité & accessibilité** : logo **Close-knit HEROES** dans la barre latérale, bannière d'accueil (`6 - Images/`), contrastes vérifiés, conventions françaises des nombres, valeurs systématiquement accompagnées de libellés.

### 7.3. Les 9 pages (`5 - App_pages/`)
1. `1_Vue_ensemble.py` — Accueil, contexte, KPI globaux Bac & Parcoursup et évolutions 2024–2025.
2. `2_Baccalaureat.py` — Inscrits, présents, réussite, absentéisme, répartition par voie et série + interprétations dynamiques.
3. `3_Offre_et_demande.py` — Capacités, vœux, tension par formation et secteur Public/Privé.
4. `4_Comparaison_academies.py` — Face-à-face direct Lille vs Amiens (hors filtre académique).
5. `5_Processus_admission.py` — Phase principale vs complémentaire, taux de classement et rythme des propositions.
6. `6_Profils_et_disparites.py` — Écarts selon la voie du Bac, le genre (Filles/Garçons) et le statut de boursier.
7. `7_Croisement_Bac_Parcoursup.py` — Mise en regard agrégée diplômés du Bac vs admis Parcoursup (requêtes Snowflake dédiées + repli CSV).
8. `8_Exploration.py` — Consultation tabulaire interactive des jeux filtrés + export CSV.
9. `9_Methodologie.py` — Sources, nettoyage, formules KPI et limites d'interprétation.

---

## 8. Étape 6 — Sécurisation, qualité logicielle, CI/CD et rangement final

**Fichiers** : `auth.py`, `7 - Tests/`, `.github/workflows/ci.yml`, `.gitignore`, `.gitattributes`, `README.md`

- **Authentification sécurisée (`auth.py`)** :
  - Initialement envisagée via OAuth Google, l'authentification a été implémentée de manière autonome, reproductible et sans dépendance externe : hachage **Argon2id** (`argon2-cffi`) avec utilitaire CLI (`python auth.py --hash --username ...`), **liste blanche (`allowed_users`)**, mode **fail-closed** si `.streamlit/secrets.toml` manque, et verrouillage des routes `st.navigation` avant connexion.
  - Exclusion stricte des secrets (`.streamlit/secrets.toml`, `.env`, `.cache_snowflake/`) via `.gitignore` ; modèle fourni dans `.streamlit/secrets.toml.example`.
- **Git LFS** (`.gitattributes`) : suivi propre des fichiers CSV volumineux.
- **Suite de 12 tests automatisés (`7 - Tests/`)** :
  - `test_auth.py` : tests unitaires (Argon2id, SHA-256 salé, liste blanche, fail-closed) + tests UI `AppTest` de connexion, blocage des sous-pages, navigation et déconnexion sur `app.py` et `4 - Analyse/PCS_BAC.py`.
  - `test_utils.py` : chargement Silver, bascule fallback CSV si Snowflake échoue, filtres globaux et cache Parquet de `SnowflakeClient`.
- **Intégration continue GitHub Actions (`.github/workflows/ci.yml`)** :
  - Sur chaque `push` / `pull_request` vers `dev` et `main` : checkout Git LFS, garde-fou anti-dossier legacy `pages/`, compilation syntaxique (`py_compile`) de tous les scripts `.py`, exécution des 12 tests.
- **Structuration finale du dépôt** :
  - Rangement en **9 dossiers numérotés** (`1 - Data's` à `9 - Présentation`), suppression des fichiers redondants (`Apercu_streamlit.py`, `Exemple snowflake/`), mise à jour complète des chemins (code, notebooks, tests, CI, `README.md`) et validation complète (32 scripts `.py` compilés, 6 notebooks JSON valides, 12/12 tests verts).

---

## 9. Étape 7 — Limites, points de vigilance, recommandations et soutenance

### 9.1. Limites de l'analyse (recensées par l'équipe)
1. **Vœux ≠ candidats uniques** : un même candidat formule plusieurs vœux ; on ne peut pas additionner les vœux des formations pour obtenir un nombre de candidats.
2. **Proposition ≠ acceptation** : recevoir une proposition d'admission ne signifie pas qu'elle a été acceptée.
3. **Admis ≠ inscrit à la rentrée** : le nombre d'admis Parcoursup ne correspond pas toujours aux inscriptions administratives effectives (parler de *taux de remplissage apparent*).
4. **Offre différente selon les académies** et **évolution de certains intitulés** de formations entre 2024 et 2025.
5. **Statut boursier** : indicateur partiel de la situation sociale des candidats.
6. **Absence de suivi individuel** entre Bac et Parcoursup : données agrégées ; tous les bacheliers ne poursuivent pas sur Parcoursup et tous les admis ne sont pas néobacheliers.
7. **Mobilité géographique** : les candidats peuvent postuler et être admis hors de leur académie d'origine.
8. **Motivations non observées** : proximité, transports, logement, coût des études, réputation des établissements.
9. **Périmètre restreint** : Lille et Amiens sur 2024–2025 → résultats non généralisables au national et évolution à court terme uniquement.
10. **Corrélation ≠ causalité** : un écart observé ne prouve pas directement une cause ou une discrimination.

### 9.2. Points de vigilance appliqués dans nos analyses
- Distinguer rigoureusement **vœux**, **candidats classés**, **propositions** et **admissions**.
- Parler de **taux de remplissage apparent** et non de taux d'inscription définitif.
- Comparer les académies à **formations équivalentes** en tenant compte des **capacités d'accueil** et des changements d'intitulés 2024 → 2025.
- Toujours vérifier les effectifs et dénominateurs ; ne jamais faire de **moyenne simple de pourcentages**.
- Utiliser systématiquement la clé composite **`(cod_aff_form, session)`** pour toute jointure Parcoursup.
- Comparer Bac et Parcoursup uniquement à un niveau **agrégé**.

### 9.3. Recommandations proposées à l'Éducation nationale (Hauts-de-France)
- **Adapter les capacités d'accueil aux formations en tension** : les vœux augmentent (+6,23 %) alors que les places reculent légèrement (−0,53 %), faisant monter la tension régionale de 12,41 à **13,26 vœux/place**.
- **Rééquilibrer l'attractivité territoriale Lille / Amiens** : valoriser et renforcer l'offre de l'académie d'Amiens (22 % des capacités, tension plus modérée à 11,57 vs 13,19 à Lille).
- **Soutenir l'orientation et la réussite des bacheliers professionnels et technologiques** : renforcer les passerelles, l'accompagnement en terminale et les places dédiées en BTS/BUT pour réduire l'écart entre part des diplômés Bac Pro (28,13 %) et part des néobacheliers admis sur Parcoursup (12,82 %).
- **Rendre plus lisible la phase complémentaire (~9,5 % des admissions)** et le calendrier des propositions afin de réduire l'autocensure, en particulier chez les élèves boursiers.

### 9.4. Trame conseillée pour la soutenance (20 minutes)
1. **Introduction & présentation de Close-knit HEROES** (2 min) : entreprise, commanditaire, problématique, périmètre Hauts-de-France 2024–2025, organisation Agile.
2. **De la donnée brute à la donnée fiable** (4 min) : exploration sans correction (Google Sheets + notebooks), règles de nettoyage documentées, chiffres avant/après (43 217 → 1 286 ; 9,06 % / 9,52 % → 0,00 % de vides), modélisation drawDB → 12 tables PostgreSQL/DBeaver → Snowflake + cache Parquet + fallback CSV.
3. **Qualité logicielle, design & sécurité** (3 min) : charte « Pigeon irisé », authentification Argon2id + liste blanche + fail-closed, 12 tests automatisés + GitHub Actions CI + Git LFS.
4. **Démonstration live de l'application Streamlit** (6 min) : connexion, Vue d'ensemble, comparaison Lille vs Amiens, Offre & demande, Profils & disparités, Croisement Bac/Parcoursup, Exploration & export CSV.
5. **Enseignements clés, limites & recommandations** (4 min) : chiffres marquants, transparence méthodologique, 4 axes d'amélioration pour l'Éducation nationale.
6. **Conclusion & perspectives** (1 min) : suivi pluriannuel (2026+), intégration de données d'apprentissage et d'insertion, analyse fine par spécialité.
