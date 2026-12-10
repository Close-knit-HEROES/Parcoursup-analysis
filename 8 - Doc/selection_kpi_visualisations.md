
# Sélection des indicateurs métier et des visualisations

## 1. Objectif

Sélectionner les indicateurs et les visualisations les plus
pertinents pour répondre à la problématique métier.

Les visualisations s'appuient sur les analyses existantes
et respectent la charte graphique Pigeon irisé.

## 2. Périmètre

- Académies : Lille et Amiens.
- Sessions : 2024 et 2025.
- Sources : Baccalauréat et Parcoursup.
- Bibliothèque de visualisation privilégiée : Plotly.

## 3. Page Baccalauréat

### Question métier

Comment évoluent les résultats du baccalauréat selon
les années, les académies et les profils des candidats ?

### Indicateurs clés (KPI)

- Nombre d'inscrits.
- Nombre de présents.
- Nombre de diplômés.
- Taux de réussite parmi les présents.

### Visualisations retenues

| Analyse | Visualisation | Objectif |
|---|---|---|
| Évolution des effectifs | Barres groupées | Comparer 2024 et 2025 |
| Taux de réussite par académie | Barres groupées | Comparer Lille et Amiens |
| Taux de réussite par voie | Barres horizontales | Identifier les écarts entre les voies |
| Répartition des diplômés par voie | Barres empilées à 100 % | Comprendre les profils des diplômés |
| Répartition des candidats par sexe et série | Barres empilées à 100 % | Identifier les différences d'orientation |

### Filtres

- Année.
- Académie.
- Voie du baccalauréat, si pertinente.

### Précautions d'interprétation

Le taux de réussite est calculé en divisant le nombre
de diplômés par le nombre de présents.

Les taux globaux doivent être calculés à partir des
effectifs cumulés et non d'une moyenne simple des taux.

## 4. Page Parcoursup - Offre et demande

### Question métier

L'offre de formation est-elle adaptée à la demande
dans les académies de Lille et d'Amiens ?

### Indicateurs clés (KPI)

- Nombre d'offres de formation.
- Capacité totale d'accueil.
- Nombre total de vœux.
- Nombre de vœux par place disponible.

### Calcul de la tension

Tension = Nombre de vœux / Capacité d'accueil

Cet indicateur permet de comparer des formations
ayant des capacités d'accueil différentes.

### Visualisations retenues

| Analyse | Visualisation | Objectif |
|---|---|---|
| Évolution des capacités | Barres groupées | Comparer les places disponibles en 2024 et 2025 |
| Évolution des vœux | Barres groupées | Observer l'évolution de la demande |
| Top 10 des formations les plus demandées | Barres horizontales | Identifier les formations les plus attractives en volume |
| Top 10 des formations les plus en tension | Barres horizontales | Identifier les formations les plus sollicitées par place |
| Relation entre capacité et demande | Nuage de points | Identifier les déséquilibres entre offre et demande |

### Filtres

- Année.
- Académie.
- Formation.

### Précautions d'interprétation

- Un vœu ne correspond pas à un candidat unique.
- Le nombre de vœux par place ne représente pas
  une probabilité individuelle d'admission.
- Les capacités nulles ou égales à zéro doivent être
  exclues du calcul de la tension.
- La tension globale est calculée en divisant la somme
  des vœux par la somme des capacités valides correspondantes.
- Le nombre d'offres de formation ne correspond pas
  nécessairement au nombre d'établissements.

## 5. Page Parcoursup - Comparaison des académies

### Question métier

Les conditions d'accès aux formations sont-elles
comparables entre Lille et Amiens ?

### Indicateurs clés (KPI)

- Nombre d'offres de formation par académie.
- Capacité totale d'accueil.
- Nombre total de vœux.
- Nombre de vœux par place.
- Ratio de propositions rapportées aux vœux.

### Visualisations retenues

| Analyse | Visualisation | Objectif |
|---|---|---|
| Capacité d'accueil par académie | Barres groupées | Comparer les places disponibles |
| Nombre de vœux par académie | Barres groupées | Comparer la demande |
| Tension par académie et année | Barres groupées | Comparer la pression de la demande |
| Ratio de propositions par académie | Barres groupées | Comparer l'accès aux propositions |
| Écarts entre formations de même intitulé | Barres divergentes | Identifier les différences entre les académies |

### Filtres

- Année.
- Formation.

Les deux académies doivent rester visibles pour
permettre leur comparaison.

### Conventions graphiques

- Lille : bleu irisé (#206C75).
- Amiens : mauve irisé (#9474B4).

### Précautions d'interprétation

- Les deux académies présentent des volumes et des
  offres de formation différents.
- Les volumes seuls ne permettent pas de comparer
  les conditions d'accès.
- Les comparaisons par formation doivent privilégier
  les intitulés communs aux deux académies.
- Un intitulé identique ne garantit pas des conditions
  d'admission identiques.
- Les ratios globaux doivent être calculés à partir
  des sommes des effectifs correspondants.
- Les indicateurs ne représentent pas des probabilités
  individuelles d'admission.


## 6. Page Parcoursup - Processus d'admission

### Question métier

Comment évoluent les vœux, les propositions et les
admissions entre 2024 et 2025 ?

Quel est le rôle de la phase complémentaire dans
le processus d'admission ?

### Indicateurs clés (KPI)

- Nombre total de vœux.
- Nombre de candidatures classées par phase.
- Nombre total de propositions.
- Nombre total d'admissions.
- Ratio de propositions rapportées aux vœux.
- Part des admissions en phase principale.
- Part des admissions en phase complémentaire.

### Visualisations retenues

| Analyse | Visualisation | Objectif |
|---|---|---|
| Évolution des vœux | Barres comparatives | Mesurer l'évolution de la demande |
| Évolution des propositions et admissions | Barres groupées | Comparer les résultats entre 2024 et 2025 |
| Ratio propositions / vœux | Barres comparatives | Observer l'évolution de l'accès aux propositions |
| Répartition des admissions par phase | Barres empilées à 100 % | Comprendre le rôle de chaque phase |
| Formations recrutant en phase complémentaire | Barres horizontales | Identifier les formations où cette phase joue un rôle important |

### Filtres

- Année.
- Académie.
- Formation.

### Calculs des indicateurs

Ratio de propositions =
Nombre de propositions / Nombre de vœux * 100

Part des admissions en phase principale =
Admissions PP / Admissions totales * 100

Part des admissions en phase complémentaire =
Admissions PC / Admissions totales * 100

### Précautions d'interprétation

- Les données sont agrégées et ne permettent pas
  de suivre individuellement les candidats.
- Un candidat peut formuler plusieurs vœux.
- Les classements des deux phases ne doivent pas
  être assimilés à des candidats uniques.
- Le ratio propositions / vœux ne représente pas
  une probabilité individuelle d'admission.
- Privilégier les graphiques comparatifs plutôt
  qu'un entonnoir de conversion classique.
- Conserver les anomalies documentées et présenter
  leur impact sur les résultats.
- Retenir un minimum de 20 admissions pour le
  classement des formations selon la part des
  admissions en phase complémentaire.

## 7. Page Parcoursup - Profils et disparités

### Question métier

Observe-t-on des différences d'orientation et
d'accès aux formations selon le sexe, la voie
du baccalauréat et le statut de boursier ?

### Indicateurs clés (KPI)

- Part des vœux formulés par les filles.
- Part estimée des filles parmi les admis.
- Écart entre la part des filles dans les vœux
  et leur part parmi les admis.
- Ratio de propositions par voie du baccalauréat.
- Taux de classement des boursiers en phase principale.
- Taux de classement des non-boursiers en phase principale.
- Écart de classement en points de pourcentage.

### Visualisations retenues

| Analyse | Visualisation | Objectif |
|---|---|---|
| Répartition des vœux selon le sexe | Barres empilées à 100 % | Comparer les proportions |
| Répartition des admis selon le sexe | Barres empilées à 100 % | Comparer les profils des admis |
| Formations selon le sexe | Barres horizontales | Identifier les différences d'orientation |
| Propositions selon la voie du Bac et la formation | Heatmap | Identifier les disparités entre les voies |
| Classement des boursiers et non-boursiers | Barres groupées | Comparer les taux de classement |
| Écarts de classement | Barres divergentes | Visualiser les écarts entre les populations |

### Filtres

- Année.
- Académie.
- Formation.
- Voie du baccalauréat, lorsque les données
  le permettent.

### Calculs des indicateurs

Part des filles dans les vœux =
Nombre de vœux féminins / Nombre total de vœux * 100

Taux de classement =
Nombre de candidatures classées en phase principale /
Nombre de candidatures en phase principale * 100

Écart de classement =
Taux des boursiers - Taux des non-boursiers

### Précautions d'interprétation

- Les écarts de taux sont exprimés en points
  de pourcentage.
- La part globale des filles parmi les admis
  doit être pondérée par les effectifs d'admission.
- Le classement ne doit pas être confondu avec
  une proposition ou une admission.
- Les comparaisons doivent utiliser des périmètres
  et des dénominateurs cohérents.
- Les faibles effectifs doivent être signalés.
- Pour les comparaisons par formation, retenir
  au minimum 10 candidatures dans chaque groupe
  comparé.
- Les anomalies identifiées doivent être documentées.
- Les disparités observées ne permettent pas
  d'établir une relation de causalité.

## 8. Page - Du baccalauréat à Parcoursup

### Question métier

La répartition des diplômés du baccalauréat
correspond-elle à celle des néobacheliers admis
sur Parcoursup dans les académies de Lille et
d'Amiens ?

### Indicateurs clés (KPI)

- Nombre de diplômés du baccalauréat.
- Nombre de néobacheliers admis sur Parcoursup.
- Capacité totale d'accueil sur Parcoursup.
- Part des diplômés par voie du Bac.
- Part des néobacheliers admis par voie du Bac.
- Écart de représentation par voie du Bac.
- Part des néobacheliers admis originaires
  de l'académie, selon le périmètre disponible.

### Visualisations retenues

| Analyse | Visualisation | Objectif |
|---|---|---|
| Répartition des diplômés et des néobacheliers admis par voie | Barres empilées à 100 % | Comparer les profils des deux populations |
| Écarts de représentation par voie | Barres divergentes | Identifier les surreprésentations et sous-représentations |
| Diplômés du Bac et capacités d'accueil | Barres groupées | Comparer les volumes par académie |
| Évolution des écarts entre 2024 et 2025 | Barres comparatives | Identifier les évolutions |
| Origine académique des néobacheliers admis | Barres empilées à 100 % | Observer la part des admis originaires de l'académie |

### Filtres

- Année.
- Académie.
- Voie du baccalauréat, pour les analyses
  compatibles avec ce filtre.

### Calculs des indicateurs

Part des diplômés par voie =
Nombre de diplômés de la voie /
Nombre total de diplômés * 100

Part des néobacheliers admis par voie =
Nombre de néobacheliers admis de la voie /
Nombre total de néobacheliers admis * 100

Écart de représentation =
Part parmi les néobacheliers admis -
Part parmi les diplômés du Bac

### Précautions d'interprétation

- Les deux jeux de données sont indépendants.
- Le rapprochement s'effectue après agrégation
  par année, académie et voie du Bac.
- Aucun suivi individuel des candidats
  n'est possible.
- L'académie de diplomation peut être différente
  de l'académie d'admission.
- Les écarts de représentation sont exprimés
  en points de pourcentage.
- Les écarts ne constituent pas des taux
  individuels d'admission.
- Les capacités d'accueil ne sont pas réservées
  aux diplômés de l'académie.
- Les périmètres et les dénominateurs doivent
  être vérifiés avant toute comparaison.

## 9. Page d'accueil - Vue d'ensemble

### Objectif

Présenter le projet, son périmètre et les principaux
indicateurs afin de permettre à la direction de
comprendre rapidement les enjeux étudiés.

### Indicateurs clés (KPI)

- Nombre de diplômés du baccalauréat.
- Capacité totale d'accueil sur Parcoursup.
- Nombre total de vœux.
- Nombre total de propositions.
- Nombre total d'admissions.
- Ratio propositions / vœux.
- Évolution des indicateurs entre 2024 et 2025.

### Visualisations retenues

| Analyse | Visualisation | Objectif |
|---|---|---|
| Indicateurs principaux | Cartes KPI | Donner une vision synthétique |
| Évolution de la demande | Barres comparatives | Identifier les grandes tendances |
| Accès aux différentes analyses | Navigation | Faciliter l'exploration du dashboard |

### Filtres

- Année.
- Académie.

### Contenu complémentaire

- Présentation du contexte du projet.
- Problématique métier.
- Périmètre géographique et temporel.
- Présentation des sources de données.
- Navigation vers les différentes pages.
- Accès à la méthodologie.

### Précautions d'interprétation

- Distinguer les indicateurs Bac et Parcoursup.
- Respecter les définitions communes des KPI.
- Exprimer les évolutions de taux en points
  de pourcentage.
- Adapter les comparaisons aux filtres sélectionnés.
- Ne pas surcharger la page d'accueil.
- Privilégier la lisibilité et l'accessibilité.

## 10. Conclusion

Ce document constitue le guide de référence
pour la conception des pages Streamlit.

Les indicateurs, visualisations et filtres proposés
doivent respecter la charte graphique commune,
les définitions métier et les limites des données.

Les choix pourront être ajustés collectivement
lors de l'intégration et des tests de l'application.

