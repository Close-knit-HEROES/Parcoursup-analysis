# Méthodologie de l'analyse Bac et Parcoursup

## 1. Objectif de l'étude

Cette étude vise à mieux comprendre les résultats du baccalauréat, l'offre de formation dans l'enseignement supérieur et les conditions d'accès aux formations proposées sur Parcoursup.

Elle permet notamment d'identifier :

- Les évolutions entre 2024 et 2025.
- Les différences entre les académies de Lille et d'Amiens.
- Les formations présentant une forte tension entre l'offre et la demande.
- Les différences observées selon les profils des candidats.
- Les écarts de représentation entre les diplômés du baccalauréat et les admis sur Parcoursup.

## 2. Sources des données

L'étude repose sur des données publiques issues de deux jeux de données :

- Les résultats du baccalauréat par académie.
- Les données Parcoursup des sessions 2024 et 2025.

Les données sont initialement disponibles au format CSV.

Les liens officiels, les licences de réutilisation et les dates de récupération devront être renseignés dans la documentation finale.

## 3. Périmètre de l'étude

| Critère | Périmètre retenu |
|---|---|
| Période | 2024 et 2025 |
| Région | Hauts-de-France |
| Académies | Lille et Amiens |
| Voies du Bac | Générale, technologique et professionnelle |
| Données étudiées | Résultats du Bac et accès à l'enseignement supérieur |

Les données situées en dehors du périmètre retenu ont été exclues afin de concentrer l'analyse sur les deux académies étudiées.

## 4. Préparation et nettoyage des données

Le nettoyage a été réalisé avec Python et la bibliothèque pandas.

### 4.1. Baccalauréat

Les principales opérations réalisées sont :

- Sélection des sessions 2024 et 2025.
- Filtrage des académies de Lille et d'Amiens.
- Suppression des colonnes non nécessaires à l'analyse.
- Normalisation des noms de colonnes.
- Harmonisation des libellés des séries et des catégories.
- Vérification des types de données.
- Recherche des doublons et des valeurs manquantes.
- Contrôle de la cohérence des effectifs.

| Indicateur | Données initiales | Données finales |
|---|---:|---:|
| Nombre de lignes | 43 217 | 1 286 |
| Nombre de colonnes | 22 | 11 |
| Nombre de libellés de séries sur le périmètre étudié | 23 | 11 |

L'harmonisation des séries permet de faciliter la comparaison entre les deux années. Certains regroupements entraînent toutefois une perte de granularité.

### 4.2. Parcoursup

Les données de 2024 et 2025 ont été nettoyées séparément avant leur consolidation.

Les principales opérations concernent :

- La sélection des variables utiles.
- La correction de certaines informations géographiques.
- Le filtrage régional.
- Le traitement des valeurs manquantes.
- La préparation des données pour leur consolidation et leur exploitation.

| Année | Taux initial de valeurs manquantes | Taux final affiché |
|---|---:|---:|
| 2024 | 9,06 % | 0,00 % |
| 2025 | 9,52 % | 0,00 % |

La diminution du taux de valeurs manquantes résulte de l'ensemble des opérations de nettoyage, de sélection et de filtrage.

Elle ne signifie pas que chaque valeur manquante initiale a été corrigée individuellement.

## 5. Modélisation et stockage

Les données ont été structurées dans une base de données relationnelle afin de faciliter leur exploitation.

Le modèle comprend :

- 11 tables consacrées aux données Parcoursup.
- Une table indépendante consacrée aux résultats du baccalauréat.

Les tables Parcoursup sont reliées à l'aide d'une clé composée de l'identifiant de la formation (`cod_aff_form`) et de l'année (`session`).

La table Baccalauréat reste indépendante, car les deux sources ne disposent pas d'un identifiant individuel commun permettant de relier directement les candidats.

Les comparaisons entre ces deux sources sont donc réalisées à un niveau agrégé.

PostgreSQL et DBeaver ont été utilisés lors de la phase initiale de modélisation et d'exploitation SQL. Snowflake est utilisé dans la nouvelle architecture d'accès aux données du projet.

## 6. Contrôles de qualité

Plusieurs contrôles permettent de vérifier la fiabilité des données.

### Baccalauréat

- Le nombre de présents ne doit pas dépasser le nombre d'inscrits.
- Le nombre d'admis ne doit pas dépasser le nombre de présents.
- La somme des admis et des refusés doit correspondre au nombre de présents.

Les 1 286 lignes finales respectent ces trois règles de cohérence.

### Parcoursup

- Vérification des valeurs manquantes.
- Recherche des doublons.
- Vérification des clés de jointure.
- Contrôle de la cohérence des effectifs.
- Identification des valeurs atypiques et des anomalies.
- Vérification de la cohérence des indicateurs calculés.

Certaines anomalies présentes dans les données sources ont été conservées afin de ne pas modifier arbitrairement les données officielles.

Des analyses complémentaires permettent, lorsque cela est nécessaire, de mesurer leur influence sur les résultats.

## 7. Définition des principaux indicateurs

| Indicateur | Méthode de calcul |
|---|---|
| Taux de réussite au Bac | Total des admis / Total des présents × 100 |
| Taux d'échec au Bac | Total des refusés / Total des présents × 100 |
| Taux d'absentéisme | (Inscrits - Présents) / Inscrits × 100 |
| Capacité d'accueil | Somme des places proposées |
| Nombre de vœux | Somme des vœux enregistrés |
| Tension | Nombre de vœux / Capacité d'accueil |
| Ratio de propositions | Nombre de propositions / Nombre de vœux × 100 |
| Part des admissions en phase principale | Admis en phase principale / Total des admis × 100 |
| Part des admissions en phase complémentaire | Admis en phase complémentaire / Total des admis × 100 |
| Taux de classement en phase principale | Nombre de candidats classés / Nombre de candidats en phase principale × 100 |

Les taux globaux sont calculés à partir des sommes des effectifs et non à partir d'une simple moyenne des pourcentages.

Les divisions par zéro sont exclues des calculs de ratios. Pour la tension, les formations sans capacité exploitable sont exclues du numérateur et du dénominateur.

Les évolutions entre deux taux sont exprimées en points de pourcentage.

## 8. Restitution des résultats

Les résultats sont présentés dans une application interactive développée avec Streamlit.

Les visualisations sont réalisées principalement avec Plotly afin de faciliter la lecture, la comparaison et l'exploration des données.

La restitution repose sur :

- Des indicateurs clés de performance (KPI).
- Des graphiques comparatifs.
- Des filtres interactifs.
- Des commentaires d'interprétation.
- Des possibilités d'exploration des données.

Une charte graphique commune, nommée « Pigeon irisé », assure la cohérence visuelle des différentes pages.

## 9. Limites de l'étude

### Absence de suivi individuel

Les données du baccalauréat et de Parcoursup sont agrégées. Il n'est donc pas possible de suivre individuellement le parcours d'un candidat entre l'obtention du Bac et son admission dans l'enseignement supérieur.

### Vœux et candidats

Un candidat peut formuler plusieurs vœux sur Parcoursup. Le nombre de vœux ne correspond donc pas au nombre de candidats uniques.

### Interprétation des ratios

Le ratio entre les propositions et les vœux ne représente pas une probabilité individuelle d'admission.

De même, un nombre élevé de vœux par place indique une forte tension, mais ne permet pas à lui seul de déterminer les chances d'admission d'un candidat.

### Mobilité géographique

Un diplômé d'une académie peut poursuivre ses études dans une autre académie.

Les écarts observés entre le nombre de diplômés et le nombre d'admis ne permettent donc pas de reconstituer précisément les déplacements des étudiants.

### Comparaison des formations

Des formations portant le même intitulé peuvent présenter des capacités, des conditions d'accès et des caractéristiques différentes.

### Corrélation et causalité

Les différences observées selon le genre, le statut de boursier ou la voie du baccalauréat ne permettent pas, à elles seules, d'établir une relation de cause à effet.

### Période étudiée

L'analyse porte uniquement sur deux années. Elle permet d'observer des évolutions à court terme, mais pas d'établir une tendance durable.

## 10. Conclusion méthodologique

La démarche adoptée vise à garantir la cohérence, la transparence et la reproductibilité des analyses.

Les étapes de préparation, de nettoyage, de modélisation, de contrôle et de calcul sont documentées dans les différents fichiers du projet.

Les résultats constituent un outil d'aide à la compréhension et à la décision, dans le respect des limites des données disponibles.