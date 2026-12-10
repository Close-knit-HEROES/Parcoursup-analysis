# Observatoire Baccalauréat & Parcoursup — Hauts-de-France (2024–2025)

**Close-knit HEROES Consulting | Conseil et analyse de données**

## 1. Contexte professionnel

Dans le cadre d'un scénario professionnel fictif, Close-knit HEROES Consulting est une PME spécialisée dans le conseil et l'analyse de données, composée d'une quinzaine de collaborateurs.

Notre équipe de quatre Data Analysts accompagne le ministère de l'Éducation nationale dans l'exploitation des données publiques relatives au baccalauréat et à Parcoursup.

Le ministère souhaite disposer d'un outil d'aide à la décision permettant d'identifier les formations sous tension, les différences territoriales et les profils de candidats nécessitant un accompagnement renforcé.

Notre mission consiste à fournir un tableau de bord fiable, interactif et réservé aux utilisateurs autorisés, ainsi qu'une analyse compréhensible par des décideurs non techniques.

L'objectif est d'éclairer les décisions relatives à l'orientation des élèves, à l'adaptation de l'offre de formation et à l'accès à l'enseignement supérieur dans les Hauts-de-France.

## 2. Problématique métier

**Comment les résultats du baccalauréat, l'offre de formation et les choix d'orientation sur Parcoursup permettent-ils de comprendre les dynamiques d'accès à l'enseignement supérieur dans les académies de Lille et d'Amiens, et quelles actions peuvent être envisagées pour améliorer l'accompagnement des candidats et l'adéquation entre l'offre et la demande ?**

Pour répondre à cette problématique, notre étude s'articule autour de six axes :

- Les résultats et les taux de réussite au baccalauréat.
- L'offre de formation et la demande sur Parcoursup.
- La comparaison des académies de Lille et d'Amiens.
- Le processus d'admission.
- Les profils des candidats et les disparités d'accès aux formations.
- Le croisement des données du baccalauréat et de Parcoursup.

## 3. Sources et périmètre

L'étude repose sur trois jeux de données publics provenant de sources institutionnelles.

| Source                    | Producteur                                                      | Licence             | Date de téléchargement |
| ------------------------- | --------------------------------------------------------------- | ------------------- | ---------------------- |
| Baccalauréat par académie | Ministère de l'Éducation nationale — DEPP                       | Licence Ouverte 2.0 | 23 juin 2026           |
| Parcoursup 2024           | Ministère chargé de l'Enseignement supérieur et de la Recherche | Licence Ouverte 2.0 | 16 janvier 2025        |
| Parcoursup 2025           | Ministère chargé de l'Enseignement supérieur et de la Recherche | Licence Ouverte 2.0 | 9 mars 2026            |

### Liens vers les sources

- [Baccalauréat par académie](https://www.data.gouv.fr/explore/le-baccalaureat-par-academie)
- [Parcoursup 2024](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-parcoursup_2024/view/)
- [Parcoursup 2025](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-parcoursup/view/)

Les caractéristiques des sources, leurs licences et les définitions des variables sont documentées dans les dictionnaires de données du projet.

### Périmètre de l'étude

- Période : sessions 2024 et 2025.
- Territoire : académies de Lille et d'Amiens.
- Voies du baccalauréat : générale, technologique et professionnelle.
- Formations Parcoursup : hors apprentissage.
- Données agrégées, sans identification individuelle des candidats.

## 4. Résultats et réponse à la problématique

### Chiffres clés

| Indicateur               |    2024 |    2025 |   Évolution |
| ------------------------ | ------: | ------: | ----------: |
| Diplômés du baccalauréat |  60 776 |  60 686 |     −0,15 % |
| Taux de réussite au bac  | 90,13 % | 90,47 % | +0,34 point |
| Places Parcoursup        |  75 216 |  74 817 |     −0,53 % |
| Vœux formulés            | 933 586 | 991 787 |     +6,23 % |
| Propositions             | 385 631 | 378 284 |     −1,91 % |
| Admissions               |  62 934 |  64 753 |     +2,89 % |

Sur l'ensemble des deux sessions, notre étude représente :

- 121 462 diplômés du baccalauréat.
- 2 554 formations-sessions.
- 150 033 places disponibles.
- 1 925 373 vœux formulés.
- 763 915 propositions.
- 127 687 admissions.

Ces chiffres sont issus des données nettoyées du projet. Les propositions et admissions correspondent à des agrégats des catégories ou phases disponibles et ne constituent pas un suivi individuel des candidats.

### 4.1. Une réussite au baccalauréat élevée mais inégale selon la voie

Le taux de réussite au baccalauréat progresse légèrement entre 2024 et 2025, passant de 90,13 % à 90,47 %, alors que le nombre de diplômés reste relativement stable.

Les résultats cumulés des deux sessions mettent en évidence des différences importantes selon la voie du baccalauréat.

| Voie            | Taux de réussite |
| --------------- | ---------------: |
| Générale        |          96,16 % |
| Technologique   |          89,75 % |
| Professionnelle |          81,46 % |

L'écart entre les voies générale et professionnelle atteint 14,70 points.

Ces différences montrent que les besoins d'accompagnement scolaire et d'orientation ne sont pas identiques selon les parcours.

**Enjeu métier :** adapter l'accompagnement scolaire et l'information sur les poursuites d'études aux besoins propres à chaque voie, sans assimiler les résultats scolaires à une capacité individuelle à réussir dans l'enseignement supérieur.

### 4.2. Une demande qui augmente plus vite que l'offre

Entre 2024 et 2025, le nombre de vœux augmente de 58 201, tandis que la capacité d'accueil diminue de 399 places.

La demande progresse ainsi de 6,23 %, alors que l'offre diminue de 0,53 %.

Cette évolution traduit une pression croissante sur les capacités d'accueil des formations.

Les admissions augmentent néanmoins de 1 819, soit 2,89 %. Une augmentation de la tension ne signifie donc pas automatiquement une diminution des admissions.

**Enjeu métier :** identifier les formations cumulant une forte demande et une capacité limitée, puis étudier les possibilités d'ajustement de l'offre avec les établissements concernés.

### 4.3. Des différences territoriales entre Lille et Amiens

Les deux académies présentent des niveaux de tension différents.

| Académie | Vœux par place en 2024 | Vœux par place en 2025 |
| -------- | ---------------------: | ---------------------: |
| Lille    |                  12,67 |                  13,70 |
| Amiens   |                  11,48 |                  11,65 |

Ces ratios sont calculés sur les formations disposant d'une capacité d'accueil positive.

L'académie de Lille présente une tension plus importante et une progression plus marquée entre les deux sessions.

L'académie d'Amiens représente environ 22 % des places disponibles sur le périmètre étudié. Son offre pourrait constituer une piste à examiner pour certains candidats, sous réserve de l'adéquation des formations et des contraintes de mobilité.

Ces différences doivent également être interprétées en tenant compte de la composition de l'offre de formation propre à chaque territoire.

**Enjeu métier :** examiner en priorité les formations sous tension à Lille et améliorer la visibilité de l'offre de formation à Amiens.

### 4.4. Des conditions d'accès différentes selon le type de baccalauréat

L'analyse des propositions rapportées aux vœux des phases principale et complémentaire met en évidence des différences selon le type de baccalauréat.

| Type de bac   | Ratio propositions / vœux |
| ------------- | ------------------------: |
| Général       |                   45,16 % |
| Technologique |                   38,20 % |
| Professionnel |                   41,26 % |

Les candidats issus de la voie générale présentent le ratio global le plus élevé.

Cependant, les résultats varient selon les formations. Certaines formations, notamment professionnelles ou technologiques, peuvent présenter des ratios plus favorables pour les candidats issus de ces voies.

Un classement global ne suffit donc pas pour conseiller individuellement un candidat.

Ces ratios ne constituent pas des probabilités individuelles d'admission, car un candidat peut formuler plusieurs vœux.

**Enjeu métier :** renforcer l'information sur les formations adaptées à chaque parcours et accompagner les candidats dans la diversification de leurs choix d'orientation.

### 4.5. Des différences d'orientation selon le sexe

L'analyse des vœux et des admissions montre des différences de représentation entre les femmes et les hommes.

| Indicateur                      |        2024 |        2025 |
| ------------------------------- | ----------: | ----------: |
| Part féminine des vœux          |     56,55 % |     57,04 % |
| Part féminine estimée des admis |     54,94 % |     55,13 % |
| Écart de représentation         | −1,60 point | −1,91 point |

Les écarts sont calculés avant arrondi.

Les femmes représentent une part majoritaire des vœux formulés, mais leur part parmi les admis est légèrement inférieure à leur part parmi les vœux.

Les analyses par formation montrent également des différences dans les choix d'orientation :

- Une présence féminine importante dans les formations de santé, de psychologie et de droit.
- Une présence masculine importante dans certaines formations d'ingénierie, scientifiques et sportives.

Ces résultats mettent en évidence des différences d'orientation et de représentation, sans permettre de conclure à une discrimination.

**Enjeu métier :** développer des actions d'information favorisant la diversité des choix d'orientation et lutter contre les stéréotypes associés aux différentes filières.

### 4.6. Des écarts de classement selon le statut de boursier

L'analyse compare les taux de classement en phase principale des candidats boursiers et non-boursiers selon leur type de baccalauréat.

Afin de limiter les effets liés aux différences de composition de l'offre, une comparaison est également réalisée à formation-session identique.

| Type de bac   | Écart moyen boursiers − non-boursiers | Formations-sessions retenues |
| ------------- | ------------------------------------: | ---------------------------: |
| Général       |                          −6,41 points |                        1 489 |
| Technologique |                          −5,03 points |                        1 330 |
| Professionnel |                          −2,29 points |                        1 046 |

Cette analyse repose sur une moyenne non pondérée des écarts de classement.

Le calcul retient uniquement les formations-sessions présentant au moins dix vœux dans chacun des deux groupes. Une formation-session présentant une anomalie de classement a également été exclue.

Les résultats ont été vérifiés en SQL.

Les candidats boursiers présentent en moyenne des taux de classement inférieurs à ceux des non-boursiers dans les formations-sessions retenues.

Toutefois, ces écarts ne permettent pas d'établir un effet causal du statut de boursier ni de conclure à une discrimination.

**Enjeu métier :** examiner les formations présentant des écarts persistants et renforcer l'accompagnement des candidats boursiers.

### 4.7. Le rôle de la phase complémentaire

Le processus d'admission Parcoursup repose notamment sur une phase principale et une phase complémentaire.

Sur les deux sessions étudiées, la répartition des admissions est la suivante :

| Phase                | Nombre d'admissions |    Part |
| -------------------- | ------------------: | ------: |
| Phase principale     |             115 591 | 90,53 % |
| Phase complémentaire |              12 096 |  9,47 % |
| Total                |             127 687 |   100 % |

En 2025, la phase complémentaire représente 6 106 admissions sur 64 753, soit 9,43 %.

Bien que la majorité des admissions intervienne en phase principale, la phase complémentaire constitue une possibilité supplémentaire d'accès à l'enseignement supérieur.

**Enjeu métier :** mieux informer les candidats sur le fonctionnement et les possibilités offertes par la phase complémentaire, notamment ceux n'ayant pas obtenu de proposition satisfaisante en phase principale.

### 4.8. Croisement des données du baccalauréat et de Parcoursup

Le rapprochement des deux sources par année, académie et voie permet de comparer la répartition des diplômés du baccalauréat avec celle des néobacheliers admis sur Parcoursup.

| Voie            | Part des diplômés du bac | Part des néobacheliers admis |        Écart |
| --------------- | -----------------------: | ---------------------------: | -----------: |
| Générale        |                   52,1 % |                       67,9 % | +15,8 points |
| Technologique   |                   19,8 % |                       19,3 % |   −0,5 point |
| Professionnelle |                   28,1 % |                       12,8 % | −15,3 points |

Les bacheliers généraux sont davantage représentés parmi les néobacheliers admis que parmi les diplômés du baccalauréat.

À l'inverse, les bacheliers professionnels représentent une part plus faible des néobacheliers admis que des diplômés.

Plusieurs hypothèses peuvent être envisagées :

- L'insertion professionnelle directe après le baccalauréat.
- La poursuite d'études en apprentissage, hors du périmètre de notre étude.
- Des différences dans les choix d'orientation.
- Des différences dans les conditions d'accès aux formations.

Ces hypothèses ne peuvent pas être confirmées à partir des seules données étudiées.

Le rapprochement des sources ne permet pas de suivre les mêmes individus. Les candidats peuvent notamment poursuivre leurs études dans une autre académie.

**Enjeu métier :** renforcer les passerelles et l'accompagnement des bacheliers technologiques et professionnels vers les formations adaptées à leurs parcours, notamment les BTS et les BUT.

### 4.9. Conclusion métier — Réponse à la problématique

L'analyse croisée des données du baccalauréat et de Parcoursup met en évidence trois enjeux majeurs pour l'accès à l'enseignement supérieur dans les académies de Lille et d'Amiens.

Premièrement, la demande de formation augmente alors que les capacités d'accueil diminuent légèrement. Cette situation entraîne une pression croissante sur certaines formations, particulièrement dans l'académie de Lille.

Deuxièmement, les résultats du baccalauréat et les conditions d'accès aux formations diffèrent selon les parcours scolaires. Les candidats issus des voies technologique et professionnelle nécessitent une attention particulière dans les actions d'information et d'accompagnement à l'orientation.

Troisièmement, les différences observées selon le sexe et le statut de boursier montrent l'intérêt d'une analyse plus détaillée des profils des candidats et des formations concernées.

La réponse à ces enjeux ne repose donc pas uniquement sur une augmentation des capacités d'accueil. Elle nécessite également une meilleure coordination territoriale, une information plus accessible et un accompagnement adapté aux différents profils.

L'observatoire développé par Close-knit HEROES Consulting permet au ministère de l'Éducation nationale d'identifier ces situations, de suivre leur évolution et de disposer d'indicateurs pour orienter ses décisions.

Les résultats constituent un outil d'aide à la décision et non une démonstration de causalité ou une mesure des chances individuelles d'admission.

## 5. Recommandations à la direction

À partir des résultats obtenus, nous proposons les recommandations suivantes.

| Priorité | Action recommandée                                                                                                      | Indicateur de suivi                          |
| -------- | ----------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| 1        | Examiner les capacités des formations les plus sous tension avant toute décision d'ouverture de places supplémentaires. | Vœux par place, capacités et admissions      |
| 2        | Améliorer la visibilité de l'offre de formation à Amiens, en tenant compte des contraintes de mobilité.                 | Tension et capacités par académie            |
| 3        | Renforcer l'orientation et les passerelles pour les bacheliers technologiques et professionnels.                        | Ratios de propositions par voie et formation |
| 4        | Mieux informer les candidats sur la phase complémentaire.                                                               | Part des admissions en phase complémentaire  |
| 5        | Examiner les écarts de classement des boursiers et cibler les actions d'accompagnement.                                 | Écarts de classement et effectifs comparés   |
| 6        | Favoriser la diversité des choix d'orientation selon le sexe.                                                           | Répartition des vœux et des admissions       |
| 7        | Actualiser l'observatoire à chaque session et évaluer les actions engagées.                                             | Évolution annuelle des indicateurs           |

Ces recommandations doivent être étudiées avec les établissements et les acteurs de l'orientation avant leur mise en œuvre.

## 6. Fiabilité et préparation des données

### 6.1. Exploration et nettoyage

Le nettoyage des données a été réalisé avec Python et Pandas.

Les principales opérations comprennent :

- L'exploration initiale des jeux de données.
- L'identification des valeurs manquantes.
- La recherche de doublons et d'anomalies.
- La sélection des variables pertinentes.
- La limitation des données au périmètre de l'étude.
- L'harmonisation des libellés entre les différentes sessions.
- La vérification des types de données.
- Les contrôles de cohérence des effectifs.

Les données brutes sont conservées séparément des données nettoyées afin de garantir la traçabilité des transformations.

### 6.2. Résultats du nettoyage

| Jeu de données | Données finales                                                |
| -------------- | -------------------------------------------------------------- |
| Baccalauréat   | 1 286 lignes et 11 colonnes conservées                         |
| Parcoursup     | 2 554 formations-sessions et 72 colonnes dans le CSV consolidé |

Le fichier initial du baccalauréat contenait 43 217 lignes et 22 colonnes.

Les transformations, exclusions et corrections sont documentées dans les notebooks, les journaux de nettoyage et les dictionnaires de données.

### 6.3. Modélisation et stockage

Les données sont structurées dans une base relationnelle composée de douze tables :

- Onze tables relatives à Parcoursup.
- Une table indépendante relative aux résultats du baccalauréat.

Les tables Parcoursup sont reliées à partir de la clé composée `(cod_aff_form, session)`, permettant d'identifier une formation pour une session donnée.

PostgreSQL et DBeaver ont été utilisés lors de la modélisation et des premières analyses SQL.

Snowflake constitue la source de données privilégiée de l'application. Un mécanisme de repli sur les fichiers CSV Silver permet également une utilisation locale lorsque la connexion à Snowflake n'est pas disponible.

### 6.4. Contrôles qualité

Des contrôles ont été réalisés afin de vérifier :

- L'unicité des clés formation-session.
- La cohérence des effectifs.
- L'intégrité des relations entre les tables.
- La présence des variables nécessaires aux analyses.
- La cohérence des indicateurs calculés en SQL et en Python.
- La prise en compte des valeurs manquantes et des anomalies.

Les dictionnaires de données décrivent les variables conservées, leurs types, leurs significations et les précautions d'interprétation.

## 7. Application et architecture

### 7.1. Tableau de bord Streamlit

L'application a été développée avec Streamlit et Plotly afin de rendre les résultats accessibles à des utilisateurs non techniques.

Elle comporte neuf pages :

1. Vue d'ensemble.
2. Baccalauréat.
3. Offre et demande.
4. Comparaison des académies.
5. Processus d'admission.
6. Profils et disparités.
7. Croisement Bac / Parcoursup.
8. Exploration des données.
9. Méthodologie et limites.

L'application propose :

- Des indicateurs clés de performance.
- Des graphiques interactifs.
- Des filtres communs par année et académie.
- Des filtres spécifiques adaptés aux analyses.
- Des constats métier et des limites méthodologiques.
- Une fonctionnalité d'exploration des données.
- Des exports CSV respectant les filtres globaux sélectionnés.
- Une authentification réservant l'accès aux utilisateurs autorisés.

La page de comparaison des académies conserve volontairement les deux territoires afin de permettre leur comparaison, indépendamment du filtre global académie.

### 7.2. Charte graphique

Une charte graphique commune, intitulée « Pigeon irisé », a été définie afin d'assurer la cohérence visuelle de l'ensemble du tableau de bord.

Elle repose notamment sur :

- Des couleurs communes pour les académies.
- Des couleurs distinctes pour les voies du baccalauréat.
- Une présentation homogène des indicateurs.
- Des titres et légendes explicites.
- Des graphiques adaptés à la nature des données.
- Une attention portée à la lisibilité et à l'interprétation des résultats.

### 7.3. Authentification et sécurité

L'application intègre un système d'authentification permettant de limiter l'accès aux comptes autorisés.

Les mots de passe sont hachés à l'aide de l'algorithme Argon2id.

Les informations sensibles doivent être conservées dans des fichiers de configuration locaux ou dans les secrets de l'environnement de déploiement.

Les véritables identifiants, mots de passe, hashes de comptes et tokens de connexion ne doivent pas être publiés dans le dépôt GitHub.

### 7.4. Organisation du dépôt

| Élément             | Rôle                                                   |
| ------------------- | ------------------------------------------------------ |
| `app.py`            | Point d'entrée, navigation et filtres globaux          |
| `auth.py`           | Gestion de l'authentification                          |
| `utils.py`          | Chargement des données, filtrage et paramètres communs |
| `1 - Data's/`       | Données brutes et nettoyées                            |
| `2 - Nettoyage/`    | Scripts et notebooks de nettoyage                      |
| `3 - Exploration/`  | Exploration et qualification des données               |
| `4 - Analyse/`      | Analyses SQL et Python                                 |
| `5 - App_pages/`    | Pages du tableau de bord Streamlit                     |
| `6 - Images/`       | Ressources visuelles                                   |
| `7 - Tests/`        | Tests automatisés                                      |
| `8 - Doc/`          | Documentation et dictionnaires de données              |
| `9 - Présentation/` | Livrables de restitution                               |

Le projet prévoit également l'utilisation de Git LFS pour la gestion des fichiers volumineux, de mécanismes de cache pour améliorer les performances et de GitHub Actions pour l'intégration continue.

### 7.5. Organisation agile et travail collaboratif

Le projet a été organisé en deux sprints.

**Sprint 1 — Cadrage, données et modélisation**

- Définition du contexte et de la problématique.
- Recherche et qualification des sources.
- Exploration et nettoyage des données.
- Rédaction des dictionnaires.
- Modélisation et création de la base de données.

**Sprint 2 — Analyse, application et restitution**

- Calcul des indicateurs.
- Analyses SQL et Python.
- Intégration de Snowflake.
- Création des visualisations.
- Développement du tableau de bord Streamlit.
- Mise en place de l'authentification.
- Tests et préparation des livrables.

L'équipe s'appuie sur GitHub Projects pour répartir les tâches et suivre leur avancement.

Des réunions quotidiennes permettent de partager les avancées, les difficultés rencontrées et les prochaines actions.

Le développement collaboratif repose sur des branches individuelles, des commits réguliers et des pull requests vers la branche `dev`.

## 8. Installation et lancement

### Prérequis

- Python.
- Git.
- Les dépendances du fichier `requirements.txt`.
- Une configuration Snowflake pour l'utilisation de la base distante.
- Une configuration locale des comptes autorisés.

### Création de l'environnement virtuel

```bash
python -m venv .venv
```

### Activation de l'environnement

Sur macOS ou Linux :

```bash
source .venv/bin/activate
```

Sur Windows PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

### Installation des dépendances

```bash
pip install -r requirements.txt
```

### Configuration de l'authentification

Configurer localement le fichier `.streamlit/secrets.toml` avec la liste des utilisateurs autorisés et les hashes des mots de passe.

Pour générer un hash :

```bash
python auth.py --hash --username utilisateur
```

Le fichier d'exemple doit uniquement contenir des valeurs fictives.

### Configuration Snowflake

Renseigner les variables nécessaires dans un fichier `.env` local.

```dotenv
SNOWFLAKE_ACCOUNT=...
SNOWFLAKE_USER=...
SNOWFLAKE_TOKEN=...
SNOWFLAKE_WAREHOUSE=PARCOURSUP
SNOWFLAKE_DATABASE=PCS_DATA
SNOWFLAKE_SCHEMA=STAGING
```

### Lancement de l'application

```bash
streamlit run app.py
```

### Exécution des tests automatisés

```bash
python -m unittest discover -s "7 - Tests" -v
```

## 9. Limites méthodologiques

Les résultats doivent être interprétés en tenant compte des limites suivantes.

### Données agrégées

Les données ne permettent pas de suivre individuellement les candidats ni de reconstituer leurs parcours scolaires et universitaires.

### Vœux et candidats

Un candidat peut formuler plusieurs vœux. Le nombre de vœux ne correspond donc pas au nombre de candidats uniques.

Les ratios de tension et de propositions ne constituent pas des probabilités individuelles d'admission.

### Comparaison des populations

Les diplômés du baccalauréat d'une académie ne correspondent pas nécessairement aux néobacheliers admis dans cette même académie.

Les mobilités géographiques, les réorientations et les poursuites d'études hors du périmètre peuvent influencer les résultats.

### Apprentissage

Les formations Parcoursup en apprentissage sont exclues de notre étude.

Cette exclusion doit notamment être prise en compte lors de l'interprétation des résultats des bacheliers professionnels.

### Calcul des indicateurs

Les taux globaux sont calculés à partir des sommes des effectifs afin de tenir compte des différences de volumes.

La moyenne non pondérée des écarts de classement entre boursiers et non-boursiers par formation-session constitue une exception volontaire. Elle permet d'accorder le même poids à chaque formation-session retenue.

Les parts d'admis estimées à partir des pourcentages publiés peuvent également comporter des écarts d'arrondi.

### Faibles effectifs et anomalies

Certaines formations présentent des effectifs réduits ou des anomalies nécessitant des précautions d'interprétation.

Des seuils minimaux et des exclusions documentées sont appliqués lorsque cela est nécessaire.

### Absence de causalité

Les différences observées selon le type de baccalauréat, le sexe, le statut de boursier ou l'académie ne permettent pas d'établir un lien de causalité ni de démontrer une discrimination.

### Périmètre temporel et géographique

L'étude porte uniquement sur deux sessions et deux académies.

Les résultats ne peuvent donc pas être généralisés à l'ensemble du territoire national ni être considérés comme une tendance durable sans analyse complémentaire.

---

**Close-knit HEROES Consulting**

Observatoire Baccalauréat & Parcoursup — Hauts-de-France, 2024–2025.

[Dépôt GitHub du projet](https://github.com/Close-knit-HEROES/Parcoursup-analysis)
