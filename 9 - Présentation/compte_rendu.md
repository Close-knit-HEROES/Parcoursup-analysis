# Observatoire Baccalauréat & Parcoursup — Hauts-de-France (2024–2025)

**Close-knit HEROES | Conseil et analyse de données**

## 1. Contexte professionnel

Dans le cadre d'un scénario professionnel fictif, Close-knit HEROES est une PME de conseil en analyse de données d'une quinzaine de collaborateurs. Notre équipe de trois Data Analysts accompagne la région académique Hauts-de-France dans l'exploitation des données publiques relatives au baccalauréat et à Parcoursup.

Le commanditaire fictif est la direction régionale chargée de l'orientation et de la coordination de l'offre de formation. Elle souhaite identifier les formations sous tension, les différences territoriales et les profils nécessitant un accompagnement renforcé, afin de mieux orienter ses actions et d'éclairer les discussions avec les établissements d'enseignement supérieur.

Notre mission consiste à fournir un tableau de bord fiable, interactif et réservé aux utilisateurs autorisés, ainsi qu'une analyse compréhensible par des décideurs non techniques.

## 2. Problématique métier

**Comment les résultats du baccalauréat, l'offre de formation et les choix d'orientation sur Parcoursup permettent-ils de comprendre les dynamiques d'accès à l'enseignement supérieur dans les académies de Lille et d'Amiens, et quelles actions peuvent être envisagées pour améliorer l'accompagnement des candidats et l'adéquation entre l'offre et la demande ?**

## 3. Sources et périmètre

L'étude porte sur les sessions 2024 et 2025, les académies de Lille et d'Amiens et les voies générale, technologique et professionnelle. Les données Parcoursup étudiées sont hors apprentissage.

| Source publique           | Lien                                                                                               | Licence et date de récupération     |
| ------------------------- | -------------------------------------------------------------------------------------------------- | ----------------------------------- |
| Baccalauréat par académie | [data.gouv.fr](https://www.data.gouv.fr/explore/le-baccalaureat-par-academie)                      | À confirmer sur la fiche officielle |
| Parcoursup 2024           | [MESR](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-parcoursup_2024/view/) | À confirmer sur la fiche officielle |
| Parcoursup 2025           | [MESR](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-parcoursup/view/)      | À confirmer sur la fiche officielle |

## 4. Résultats et réponse à la problématique

### Chiffres clés

| Indicateur              |    2024 |    2025 |   Évolution |
| ----------------------- | ------: | ------: | ----------: |
| Diplômés du bac         |  60 776 |  60 686 |     −0,15 % |
| Taux de réussite au bac | 90,13 % | 90,47 % | +0,34 point |
| Places Parcoursup       |  75 216 |  74 817 |     −0,53 % |
| Vœux                    | 933 586 | 991 787 |     +6,23 % |
| Propositions            | 385 631 | 378 284 |     −1,91 % |
| Admissions              |  62 934 |  64 753 |     +2,89 % |

Ces chiffres sont issus des CSV Silver du projet. Les propositions et admissions sont des agrégats des catégories ou phases disponibles, et non un suivi individuel.

### 4.1. Une réussite au bac élevée mais inégale selon la voie

Le taux de réussite progresse légèrement entre 2024 et 2025, alors que le nombre de diplômés reste presque stable. Sur les deux sessions, la réussite atteint 96,16 % en voie générale, 89,75 % en voie technologique et 81,46 % en voie professionnelle. L'écart entre les voies générale et professionnelle atteint environ 14,7 points.

**Enjeu métier :** adapter l'accompagnement scolaire et l'information sur les poursuites d'études aux besoins propres à chaque voie, sans assimiler les résultats scolaires à une capacité individuelle à réussir dans le supérieur.

### 4.2. Une demande qui augmente plus vite que l'offre

Entre les deux sessions, le nombre de vœux augmente de 58 201 tandis que la capacité diminue de 399 places. Cette divergence indique une pression croissante sur l'offre. Les admissions augmentent néanmoins de 1 819 : une hausse de tension ne signifie donc pas automatiquement une baisse des admissions.

**Enjeu métier :** repérer les formations cumulant une forte demande et une capacité limitée, puis étudier les possibilités d'ajustement de l'offre avec les établissements.

### 4.3. Des différences territoriales

La tension, calculée sur les formations disposant d'une capacité positive, passe de 12,67 à 13,70 vœux par place à Lille, contre 11,48 à 11,65 à Amiens. Lille connaît ainsi une progression plus marquée de la pression sur les places disponibles.

Ces ratios ne sont pas des probabilités d'admission. La comparaison doit aussi tenir compte de la composition de l'offre et des formations comparables.

**Enjeu métier :** prioriser l'examen des formations sous tension à Lille, sans négliger les besoins propres à Amiens.

### 4.4. Des conditions d'accès différentes selon le type de bac

Le ratio agrégé de propositions rapportées aux vœux des phases principale et complémentaire atteint environ 45,16 % pour les bacs généraux, 38,20 % pour les bacs technologiques et 41,26 % pour les bacs professionnels. Les résultats varient selon la formation : un classement global ne suffit donc pas pour conseiller un candidat.

**Enjeu métier :** renforcer l'information sur les formations adaptées à chaque parcours et diversifier les choix d'orientation.

### 4.5. Des différences d'orientation selon le sexe

La part féminine des vœux passe de 56,55 % en 2024 à 57,04 % en 2025. La part féminine estimée des admis est respectivement de 54,94 % et 55,13 %. L'écart de représentation est donc d'environ −1,60 puis −1,91 point (calcul avant arrondi). Les analyses par formation montrent également des orientations différenciées.

**Enjeu métier :** développer des actions d'information favorisant la diversité des choix, notamment dans les filières où un sexe est fortement sous-représenté. Ces écarts ne prouvent pas une discrimination.

### 4.6. Des écarts de classement selon le statut de boursier

En phase principale, la moyenne non pondérée des écarts de taux de classement entre boursiers et non-boursiers, à formation-session identique, est la suivante :

| Type de bac   | Écart boursiers − non-boursiers | Formations-sessions retenues |
| ------------- | ------------------------------: | ---------------------------: |
| Général       |                    −6,41 points |                        1 489 |
| Technologique |                    −5,03 points |                        1 330 |
| Professionnel |                    −2,29 points |                        1 046 |

Le calcul retient au moins dix vœux dans chacun des deux groupes et exclut une formation-session présentant une anomalie de classement. Ces résultats ont été vérifiés en SQL lors du développement. Ils diffèrent des taux globaux pondérés et ne démontrent pas un effet causal du statut de boursier.

**Enjeu métier :** examiner les formations présentant des écarts persistants et renforcer l'accompagnement des candidats boursiers.

### 4.7. Croisement Bac et Parcoursup

Le rapprochement des sources par année, académie et voie permet de comparer les profils des diplômés et ceux des néobacheliers admis. Il ne permet pas de suivre les mêmes individus : les candidats peuvent se déplacer entre académies, et les populations des deux sources ne coïncident pas nécessairement.

### Conclusion métier

L'offre de formation apparaît soumise à une pression croissante, particulièrement à Lille. Les différences selon la voie du bac, le sexe et le statut de boursier justifient un accompagnement ciblé et une analyse plus fine des formations. Les résultats ne permettent toutefois ni d'établir des causes individuelles ni de déterminer directement le nombre de places supplémentaires nécessaires.

## 5. Recommandations à la direction

| Priorité | Action proposée                                                                                                          | Indicateur de suivi                              |
| -------- | ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------ |
| 1        | Examiner les formations les plus sous tension avec les établissements avant toute décision d'augmentation des capacités. | Vœux par place, capacités, admissions            |
| 2        | Renforcer l'information et l'accompagnement des lycéens technologiques et professionnels.                                | Ratios de propositions par voie et formation     |
| 3        | Étudier les écarts de classement des boursiers et cibler les actions d'accompagnement.                                   | Écarts en points, effectifs comparés             |
| 4        | Favoriser la diversité des choix d'orientation.                                                                          | Répartition des vœux et admissions selon le sexe |
| 5        | Actualiser l'observatoire à chaque session et évaluer les actions engagées.                                              | Évolution annuelle des indicateurs               |

## 6. Fiabilité et préparation des données

Le nettoyage est réalisé avec Python et Pandas : sélection du périmètre, harmonisation des libellés, sélection des variables, traitement des valeurs manquantes et contrôles de cohérence. Les fichiers bruts sont conservés séparément des fichiers nettoyés.

- Baccalauréat : 43 217 lignes et 22 colonnes initiales, 1 286 lignes et 11 colonnes finales.
- Parcoursup : 2 554 formations-sessions et 72 colonnes dans le CSV consolidé ; aucune clé formation-session dupliquée dans ce fichier.
- Les règles de nettoyage et leurs justifications sont documentées dans les notebooks et les fichiers du dossier `doc/`.

La base relationnelle comprend onze tables Parcoursup reliées par la clé composée `(cod_aff_form, session)` et une table Baccalauréat indépendante. PostgreSQL/DBeaver ont servi à la modélisation et aux analyses initiales ; l'application privilégie désormais Snowflake et utilise les CSV Silver en repli.

## 7. Application et architecture

L'application Streamlit comporte neuf pages : vue d'ensemble, baccalauréat, offre et demande, comparaison des académies, processus d'admission, profils et disparités, croisement Bac/Parcoursup, exploration et méthodologie. Elle propose des filtres communs année/académie, des sélecteurs spécifiques, des graphiques Plotly, des constats métier et des exports CSV. La comparaison territoriale conserve volontairement les deux académies.

| Élément                                         | Rôle                                                     |
| ----------------------------------------------- | -------------------------------------------------------- |
| `app.py`                                        | Navigation, filtres globaux, export, authentification    |
| `auth.py`                                       | Authentification Argon2id et liste des comptes autorisés |
| `utils.py`                                      | Chargement, filtrage et palette commune                  |
| `app_pages/`                                    | Pages Streamlit                                          |
| `Analyse/`                                      | Analyses SQL/Python et contrôles qualité                 |
| `Nettoyage/`, `Exploration/`                    | Notebooks et scripts de préparation                      |
| `data/raw/`, `data/staging/`                    | Données brutes et nettoyées                              |
| [creation_tables.sql](data/creation_tables.sql) | Structure SQL                                            |
| `doc/`                                          | Documentation et dictionnaires                           |
| `tests/`                                        | Tests automatisés                                        |

Documentation : [méthodologie](doc/methodologie.md), [dictionnaire Bac](doc/dictionnaire_baccalaureat.md), [dictionnaire Parcoursup](doc/dictionnaire_parcoursup.md), [journal de nettoyage Bac](doc/journal_nettoyage_baccalaureat.md), [nettoyage Parcoursup](doc/doc_suppression_parcoursup.md), [indicateurs](doc/selection_kpi_visualisations.md), [charte graphique](doc/charte_graphique.md).

## 8. Installation et lancement

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell : .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Configurer localement `.streamlit/secrets.toml` avec la liste `allowed_users` et les hashes des comptes dans `[auth.users]`. Générer un hash avec :

```bash
python auth.py --hash --username utilisateur
```

Ne jamais publier de véritables identifiants, tokens ou hashes de comptes. Le fichier d'exemple doit contenir uniquement des valeurs fictives.

Pour Snowflake, renseigner dans un fichier `.env` local :

```dotenv
SNOWFLAKE_ACCOUNT=...
SNOWFLAKE_USER=...
SNOWFLAKE_TOKEN=...
SNOWFLAKE_WAREHOUSE=PARCOURSUP
SNOWFLAKE_DATABASE=PCS_DATA
SNOWFLAKE_SCHEMA=STAGING
```

```bash
streamlit run app.py
python -m unittest discover -s tests -v
```

Lien de l'application en ligne : à compléter après validation du déploiement.

## 9. Limites méthodologiques

- Les vœux ne représentent pas des candidats uniques ; les ratios de propositions ou de tension ne sont pas des probabilités individuelles.
- Les sources sont agrégées et ne permettent pas de suivre les parcours individuels.
- Les parts d'admis estimées à partir de pourcentages publiés peuvent comporter des écarts d'arrondi.
- Les faibles effectifs et anomalies nécessitent des précautions ; les exclusions doivent être documentées.
- Deux sessions ne suffisent pas à établir une tendance durable ou une causalité.
- Les résultats concernent le périmètre étudié, pas l'ensemble de la France.

Dépôt : [Close-knit-HEROES/Parcoursup-analysis](https://github.com/Close-knit-HEROES/Parcoursup-analysis).
