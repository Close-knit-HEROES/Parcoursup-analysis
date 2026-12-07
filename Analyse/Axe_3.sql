-- ============================================================
-- PROJET PARCOURSUP 2024 - 2025
-- BLOC 3 : PROCESSUS D'ADMISSION
-- Issue GitHub : #81
-- Auteur : Emilie Farah
-- ============================================================

-- OBJECTIF :
-- Comprendre comment les voeux évoluent au cours du processus
-- d'admission et identifier les éventuelles difficultés
-- d'accès aux formations.
--
-- Périmètre :
-- Académies de Lille et d'Amiens
-- Sessions 2024 et 2025


-- ============================================================
-- QUESTION 1
-- Quelle proportion des candidats ayant formulé un voeu
-- reçoit une proposition d'admission ?
-- ============================================================

-- Tables utilisées : 
-- effectif_general
-- proposition

-- Requête :
SELECT 
sum(eg.voe_tot)AS total_voeux,
SUM(p.prop_tot_bg + p.prop_tot_bt  + p.prop_tot_bp + p.prop_tot_at) AS total_proposition,
Round(sum(p.prop_tot_bg + p.prop_tot_bt  + p.prop_tot_bp + p.prop_tot_at) *100.0
/NULLIF (sum(eg.voe_tot ),0 ),2) AS taux_proposition
FROM effectif_general eg 
JOIN proposition p 
ON eg.cod_aff_form = p.cod_aff_form 
AND eg."session" = p."session" ;


-- Interprétation des résultats :
--
-- Sur les académies de Lille et d'Amiens, pour les
-- sessions 2024 et 2025 cumulées, on dénombre :
--
-- 1 925 373 voeux formulés.
-- 763 915 candidatures ayant reçu une proposition.
-- Un taux de proposition de 39,68 %.
--
-- Environ quatre candidatures sur dix ont donc reçu
-- une proposition, selon les effectifs disponibles.


-- Vérification de la qualité des données :
--
-- 2 554 lignes après jointure.
-- Aucune valeur NULL dans les cinq colonnes utilisées.
-- Aucun effectif négatif.
--
-- Cependant, 12 formations présentent des propositions
-- malgré un nombre de voeux nul en phase principale
-- et en phase complémentaire.
--
-- Ces formations concernent exclusivement l'année 2024 :
-- 9 formations dans l'académie de Lille.
-- 3 formations dans l'académie d'Amiens.
--
-- Types de formations concernés :
-- 9 FCIL classes passerelles BTS.
-- 2 dispositifs SAS de préparation à l'apprentissage.
-- 1 diplôme d'université CAES.
--
-- Ces 12 formations représentent 121 propositions.
-- Leur particularité pourrait expliquer cette incohérence.
-- Cette hypothèse reste à vérifier dans les données sources.


-- Analyse de sensibilité :
--
-- Une exclusion temporaire des 12 formations concernées
-- a été réalisée afin de mesurer leur impact.
--
-- Nombre de lignes après exclusion : 2 542.
-- Total des voeux : 1 925 373.
-- Total des propositions : 763 794.
--
-- Taux avant exclusion : 39,68 %.
-- Taux après exclusion : 39,67 %.
--
-- L'écart de 0,01 point sur les taux arrondis ne remet
-- pas en cause la conclusion globale.
--
-- Les données sont provisoirement conservées en l'état,
-- dans l'attente d'une décision collective de l'équipe.


-- Limites méthodologiques :
--
-- Les effectifs sont cumulés par formation et par session.
-- Un candidat pouvant formuler plusieurs voeux,
-- il ne s'agit pas d'un taux individuel de proposition.
--
-- Le périmètre exact des phases couvertes par les
-- colonnes de propositions reste à confirmer.
--
-- L'origine des 12 incohérences reste à vérifier
-- dans les données sources.


-- ============================================================
-- QUESTION 2
-- Existe-t-il un écart important entre le nombre de candidats
-- classés, ceux ayant reçu une proposition et ceux ayant
-- accepté une proposition ?
-- ============================================================

-- Tables utilisées :
-- classement_etablissement
-- effectif_phase_complementaire
-- proposition
-- admis

-- Requête :
SELECT
sum(ce.nb_cla_pp) AS total_classes_pp,
sum(epc.nb_cla_pc ) AS total_classes_pc,
sum(p.prop_tot_bg + p.prop_tot_bt + p.prop_tot_bp + p.prop_tot_at) AS total_propositions,
sum(a.acc_pp ) AS total_admis_pp ,
sum(a.acc_pc ) AS total_admis_pc,
sum(a.acc_pp + a.acc_pc ) AS total_admis
FROM classement_etablissement ce 
JOIN effectif_phase_complementaire epc 
ON ce.cod_aff_form = epc.cod_aff_form 
AND ce."session" = epc."session" 
JOIN proposition p 
ON ce.cod_aff_form = p.cod_aff_form 
AND ce."session"  = p."session" 
JOIN admis a 
ON ce.cod_aff_form = a.cod_aff_form 
AND ce."session" = a."session" ;



-- Interprétation des résultats :
--
-- Sur les sessions 2024 et 2025 cumulées, dans les
-- académies de Lille et d'Amiens, on dénombre :
--
-- 1 432 815 candidatures classées en phase principale.
--    36 310 candidatures classées en phase complémentaire.
--   763 915 candidatures ayant reçu une proposition.
--   115 591 admissions en phase principale.
--    12 096 admissions en phase complémentaire.
--   127 687 admissions au total.
--
-- Un écart important apparaît entre les effectifs
-- de classement, de proposition et d'admission.
--
-- Le nombre d'admissions est nettement inférieur
-- au nombre de candidatures ayant reçu une proposition.
--
-- Cet écart peut notamment s'expliquer par le fait
-- qu'un candidat peut recevoir plusieurs propositions
-- mais ne conserver qu'une seule admission.


-- Vérification de la qualité des données :
--
-- 2 554 lignes après jointure.
-- Aucune valeur NULL dans les colonnes utilisées.
-- Aucun effectif négatif.
-- Aucun effectif d'admis supérieur à celui des classés
-- dans une même phase.
-- Aucun total d'admis supérieur au total des propositions.
--
-- Les contrôles de cohérence effectués sont validés.


-- Limites méthodologiques :
--
-- Les effectifs ne correspondent pas à des candidats uniques.
--
-- Les classements des deux phases ne sont pas additionnés
-- afin d'éviter les doubles comptages éventuels.
--
-- Le périmètre exact des phases couvertes par les
-- propositions reste à confirmer.
--
-- Les écarts observés ne permettent pas de mesurer
-- directement les refus ou les abandons individuels.


-- ============================================================
-- QUESTION 3
-- Quelle est la part des admissions réalisées en phase
-- principale et en phase complémentaire ?
-- ============================================================

-- Table utilisée :
-- admis

-- Requête :
SELECT sum(a.acc_pp ) AS total_admis_pp ,
sum(a.acc_pc ) AS total_admis_pc,
sum(a.acc_pp + a.acc_pc ) AS total_admis,
round(sum(a.acc_pp) *100.0 
/NULLIF (sum(a.acc_pp + a.acc_pc),0),2) AS pct_admis_pp,
round(sum(a.acc_pc) * 100.0
/nullif(sum(a.acc_pp + a.acc_pc),0),2) AS pct_admis_pc
FROM admis a ;



-- Interprétation des résultats :
--
-- Sur les sessions 2024 et 2025 cumulées, dans les
-- académies de Lille et d'Amiens, on dénombre :
--
-- 127 687 admissions au total.
-- 115 591 admissions en phase principale (90,53 %).
-- 12 096 admissions en phase complémentaire (9,47 %).
--
-- La grande majorité des admissions est donc réalisée
-- durant la phase principale.
--
-- La phase complémentaire représente néanmoins
-- près d'une admission sur dix.


-- Vérification de la qualité des données :
--
-- Les colonnes acc_pp et acc_pc ont déjà été
-- contrôlées lors de la question 2.
--
-- Aucune valeur NULL.
-- Aucun effectif négatif.
-- La somme des deux pourcentages est égale à 100 %.
-- Les effectifs correspondent aux résultats de la question 2.


-- Limites méthodologiques :
--
-- Les résultats sont agrégés sur les deux académies
-- et les deux années étudiées.
--
-- Cette répartition globale peut masquer des différences
-- importantes selon les formations.
--
-- La part des admissions en phase complémentaire
-- ne permet pas, à elle seule, de déterminer si une
-- formation a rempli sa capacité d'accueil.


-- ============================================================
-- QUESTION 4
-- Quelles formations dépendent le plus de la phase
-- complémentaire pour compléter leurs effectifs ?
-- ============================================================

-- Tables utilisées :
-- admis
-- formation
-- etablissement (si nécessaire)

-- 4A - Part des admissions en phase complémentaire
--      par formation et par session

-- Requête :
   SELECT f.cod_aff_form ,
          f."session" ,
          f.lib_for_voe_ins ,
          e.g_ea_lib_vx ,
          f.capa_fin,
          SUM(a.acc_pp) AS total_admis_pp,
          sum(a.acc_pc ) AS total_admis_pc,
sum(a.acc_pp + a.acc_pc ) AS total_admis,
round(sum(a.acc_pc) * 100.0
/nullif(sum(a.acc_pp + a.acc_pc),0),2) AS pct_admis_pc
   FROM admis a
   JOIN formation f 
   ON a.cod_aff_form = f.cod_aff_form 
   AND a."session" = f."session" 
   JOIN etablissement e 
   ON a.cod_aff_form = e.cod_aff_form
   AND a."session" = e."session" 
   GROUP BY f.cod_aff_form ,f."session" ,f.lib_for_voe_ins ,e.g_ea_lib_vx ,f.capa_fin 
   ORDER BY pct_admis_pc DESC NULLS LAST;


-- 4B - Identification des formations les plus dépendantes
--      de la phase complémentaire

-- Requête :
 SELECT f.cod_aff_form ,
          f."session" ,
          f.lib_for_voe_ins ,
          e.g_ea_lib_vx ,
          f.capa_fin,
          SUM(a.acc_pp) AS total_admis_pp,
          sum(a.acc_pc ) AS total_admis_pc,
sum(a.acc_pp + a.acc_pc ) AS total_admis,
round(sum(a.acc_pc) * 100.0
/nullif(sum(a.acc_pp + a.acc_pc),0),2) AS pct_admis_pc
   FROM admis a
   JOIN formation f 
   ON a.cod_aff_form = f.cod_aff_form 
   AND a."session" = f."session" 
   JOIN etablissement e 
   ON a.cod_aff_form = e.cod_aff_form
   AND a."session" = e."session" 
  GROUP BY f.cod_aff_form, f.session,
         f.lib_for_voe_ins, e.g_ea_lib_vx, f.capa_fin
HAVING SUM(a.acc_pp + a.acc_pc ) >= 20
ORDER BY pct_admis_pc DESC NULLS LAST;
 

-- Interprétation des résultats :
--
-- Après application d'un seuil minimum de 20 admissions,
-- 1 624 formations-sessions sont retenues.
--
-- Parmi elles, 53 réalisent au moins la moitié de leurs
-- admissions durant la phase complémentaire.
--
-- Les formations présentant les proportions les plus
-- élevées sont :
--
-- Licence Portugais à distance - Lille (2024) : 88,10 %.
-- Licence Portail Droit - Boulogne-sur-Mer (2025) : 80 %.
-- Licence Chimie - Beauvais (2025) : 75,51 %.
-- Licence Allemand à distance - Lille (2024) : 75 %.
-- Licence Arabe - Lille (2024) : 74,42 %.
--
-- Plusieurs licences de langues figurent parmi les
-- formations ayant les parts les plus élevées
-- d'admissions en phase complémentaire.
--
-- La phase complémentaire joue donc un rôle important
-- dans le recrutement de certaines formations,
-- malgré sa faible proportion à l'échelle globale.


-- Vérification de la qualité des données :
--
-- 1 624 lignes après application du seuil.
-- Aucune valeur NULL.
-- Aucun doublon sur la clé composite.
-- Aucun effectif négatif.
-- Aucune incohérence dans le total des admissions.
-- Aucune erreur dans le calcul des pourcentages.
--
-- Cependant, 226 formations-sessions présentent
-- un nombre d'admissions supérieur à leur capacité
-- d'accueil.
--
-- L'origine de ces dépassements reste à vérifier.


-- Limites méthodologiques :
--
-- Le seuil de 20 admissions est un choix méthodologique
-- permettant de limiter l'influence des petits effectifs.
--
-- Il ne constitue pas un seuil de significativité
-- statistique.
--
-- Une forte proportion d'admissions en phase
-- complémentaire ne signifie pas nécessairement
-- que la formation rencontre des difficultés
-- de recrutement.
--
-- Cet indicateur ne permet pas non plus de déterminer
-- si la capacité d'accueil a été entièrement remplie.
--
-- Les dépassements de capacité doivent être étudiés
-- avant toute conclusion sur le remplissage.


-- ============================================================
-- QUESTION 5
-- Le processus d'admission a-t-il évolué entre 2024 et 2025 ?
-- ============================================================

-- 5A - Evolution des taux de proposition
SELECT eg."session" ,
sum(eg.voe_tot)AS total_voeux,
SUM(p.prop_tot_bg + p.prop_tot_bt  + p.prop_tot_bp + p.prop_tot_at) AS total_proposition,
Round(sum(p.prop_tot_bg + p.prop_tot_bt  + p.prop_tot_bp + p.prop_tot_at) *100.0
/NULLIF (sum(eg.voe_tot ),0 ),2) AS taux_proposition
FROM effectif_general eg 
JOIN proposition p 
ON eg.cod_aff_form = p.cod_aff_form 
AND eg."session" = p."session"
GROUP BY eg."session"
ORDER BY SESSION ASC ;
-- Interprétation des résultats :
--
-- Entre 2024 et 2025, le nombre de voeux augmente
-- de 58 201, soit une hausse de 6,23 %.
--
-- À l'inverse, le nombre de propositions diminue
-- de 7 347, soit une baisse de 1,91 %.
--
-- Le taux de proposition passe de 41,31 % en 2024
-- à 38,14 % en 2025.
--
-- Cela représente une diminution de 3,17 points
-- de pourcentage.
--
-- Malgré une augmentation du nombre de voeux,
-- les propositions sont moins nombreuses en 2025.


-- Limites méthodologiques :
--
-- Les 12 anomalies identifiées en question 1
-- concernent uniquement la session 2024.
--
-- Leur exclusion ramènerait le taux de proposition
-- de 2024 à environ 41,29 %.
--
-- Leur impact ne remet donc pas en cause
-- la tendance observée.
--
-- Les données sont provisoirement conservées en l'état.
--
-- L'évolution de l'offre de formation, des capacités
-- d'accueil et des choix des candidats peut influencer
-- ces résultats.
--
-- Il ne s'agit pas d'un taux individuel de proposition.
-- Le périmètre des phases couvertes reste à confirmer.

-- 5B - Evolution des taux de classement et d'admission

SELECT
epc."session" ,
sum(ce.nb_cla_pp) AS total_classes_pp,
sum(epc.nb_cla_pc ) AS total_classes_pc,
sum(p.prop_tot_bg + p.prop_tot_bt + p.prop_tot_bp + p.prop_tot_at) AS total_propositions,
sum(a.acc_pp ) AS total_admis_pp ,
sum(a.acc_pc ) AS total_admis_pc,
sum(a.acc_pp + a.acc_pc ) AS total_admis
FROM classement_etablissement ce 
JOIN effectif_phase_complementaire epc 
ON ce.cod_aff_form = epc.cod_aff_form 
AND ce."session" = epc."session" 
JOIN proposition p 
ON ce.cod_aff_form = p.cod_aff_form 
AND ce."session"  = p."session" 
JOIN admis a 
ON ce.cod_aff_form = a.cod_aff_form 
AND ce."session" = a."session" 
GROUP BY epc."session" 
ORDER BY epc."session"  ASC ;

-- Interprétation des résultats :
--
-- Entre 2024 et 2025, le nombre de candidatures
-- classées en phase principale augmente de 42 561,
-- soit une hausse de 6,12 %.
--
-- Le nombre de candidatures classées en phase
-- complémentaire reste relativement stable (+62).
--
-- Le nombre de propositions diminue de 7 347,
-- soit une baisse de 1,91 %.
--
-- Malgré cette diminution, le nombre total
-- d'admissions augmente de 1 819,
-- soit une hausse de 2,89 %.
--
-- Cette augmentation concerne les deux phases :
-- Phase principale : +1 703 admissions.
-- Phase complémentaire : +116 admissions.


-- Vérification de la cohérence des résultats :
--
-- Les effectifs cumulés correspondent aux résultats
-- obtenus dans la question 2.
--
-- Les admissions par année correspondent également
-- aux résultats obtenus dans l'axe 5.


-- Limites méthodologiques :
--
-- Les effectifs ne correspondent pas à des
-- candidats uniques.
--
-- Les classements des deux phases ne sont pas
-- additionnés afin d'éviter les doubles comptages.
--
-- Le périmètre exact des phases couvertes par
-- les propositions reste à confirmer.
--
-- Ces résultats ne permettent pas d'expliquer
-- les causes des évolutions observées.
--
-- Les 12 anomalies de 2024 identifiées en question 1
-- sont toujours incluses dans les propositions.


-- 5C - Evolution de la répartition des admissions
--      entre phase principale et phase complémentaire

SELECT
a."session" ,
sum(a.acc_pp ) AS total_admis_pp ,
sum(a.acc_pc ) AS total_admis_pc,
sum(a.acc_pp + a.acc_pc ) AS total_admis,
round(sum(a.acc_pp) *100.0 
/NULLIF (sum(a.acc_pp + a.acc_pc),0),2) AS pct_admis_pp,
round(sum(a.acc_pc) * 100.0
/nullif(sum(a.acc_pp + a.acc_pc),0),2) AS pct_admis_pc
FROM admis a
GROUP BY a."session" 
ORDER BY a."session" asc;




-- Interprétation des résultats :
--
-- La répartition des admissions entre les deux phases
-- reste relativement stable entre 2024 et 2025.
--
-- La part des admissions en phase principale passe
-- de 90,48 % à 90,57 %, soit une hausse de 0,09 point.
--
-- La part des admissions en phase complémentaire passe
-- de 9,52 % à 9,43 %, soit une baisse de 0,09 point.
--
-- Malgré une augmentation de 116 admissions en phase
-- complémentaire, leur poids dans l'ensemble des
-- admissions diminue légèrement.
--
-- La phase principale reste largement majoritaire
-- pour les deux années étudiées.


-- Vérification de la cohérence des résultats :
--
-- 2024 : 90,48 % + 9,52 % = 100 %.
-- 2025 : 90,57 % + 9,43 % = 100 %.
--
-- Les effectifs correspondent aux résultats
-- obtenus dans les questions 2, 3 et 5B.
--
-- Les contrôles précédemment réalisés sur les
-- colonnes acc_pp et acc_pc restent applicables.


-- Limites méthodologiques :
--
-- Les résultats sont agrégés sur les deux académies.
--
-- La stabilité globale de la répartition des admissions
-- peut masquer des évolutions différentes selon
-- les formations et les établissements.
--
-- Ces résultats ne permettent pas d'expliquer
-- les causes des évolutions observées.



-- ============================================================
-- CONTROLES QUALITE ET ANALYSE DE SENSIBILITE
-- ============================================================
-- ============================================================
-- CONTROLES QUALITE ET ANALYSE DE SENSIBILITE
-- ============================================================

-- 1 - Vérification des valeurs NULL
--
-- Aucune valeur NULL dans les colonnes d'effectifs
-- utilisées pour les questions 1, 2 et 3.
--
-- Pour la question 4A, 34 formations-sessions
-- présentent un pourcentage NULL.
--
-- Ces valeurs correspondent aux formations
-- ne comptabilisant aucune admission.
-- Elles sont justifiées par l'utilisation de NULLIF.


-- 2 - Vérification des effectifs
--
-- Aucun effectif négatif détecté dans les colonnes
-- contrôlées.
--
-- Aucun doublon sur la clé composite
-- cod_aff_form et session dans les exports 4A et 4B.
--
-- Aucun nombre d'admis supérieur au nombre de classés
-- dans une même phase.
--
-- Aucun total d'admis supérieur au total des propositions.
--
-- Les totaux d'admissions sont cohérents entre
-- les différentes requêtes et avec l'axe 5.
--
-- La somme des pourcentages d'admissions en phase
-- principale et complémentaire est égale à 100 %.


-- 3 - Identification des anomalies de proposition
--
-- 12 formations-sessions présentent des propositions
-- malgré un nombre de voeux nul.
--
-- Ces anomalies concernent exclusivement l'année 2024.
--
-- Académie de Lille : 9 formations.
-- Académie d'Amiens : 3 formations.
--
-- Types de formations concernés :
-- 9 FCIL classes passerelles BTS.
-- 2 dispositifs SAS de préparation à l'apprentissage.
-- 1 diplôme universitaire CAES.
--
-- Ces formations représentent 121 propositions.
--
-- Leur mode de recrutement particulier pourrait
-- expliquer cette incohérence.
-- Cette hypothèse reste à vérifier dans les données sources.


-- 4 - Analyse de sensibilité
--
-- Une exclusion temporaire des 12 formations
-- a été réalisée afin de mesurer leur impact.
--
-- Avant exclusion :
-- Nombre de lignes : 2 554.
-- Total des voeux : 1 925 373.
-- Total des propositions : 763 915.
-- Taux de proposition : 39,68 %.
--
-- Après exclusion :
-- Nombre de lignes : 2 542.
-- Total des voeux : 1 925 373.
-- Total des propositions : 763 794.
-- Taux de proposition : 39,67 %.
--
-- L'impact sur le taux global est très faible.
--
-- Les conclusions générales restent inchangées.
--
-- Les données sont provisoirement conservées
-- dans l'attente d'une décision collective.


-- 5 - Dépassements de capacité d'accueil
--
-- Sur les 2 554 formations-sessions de la question 4A,
-- 265 présentent un nombre d'admissions supérieur
-- à leur capacité d'accueil.
--
-- Après application du seuil de 20 admissions,
-- 226 formations-sessions présentent ce dépassement.
--
-- Ces situations ne constituent pas nécessairement
-- des erreurs dans les données.
--
-- Leur origine reste à vérifier avant toute analyse
-- du remplissage des formations.


-- 6 - Choix du seuil minimum d'admissions
--
-- Plusieurs seuils ont été testés pour limiter
-- l'influence des faibles effectifs.
--
-- Seuil de 10 admissions :
-- 2 266 formations-sessions retenues.
-- 88 avec au moins 50 % d'admissions en PC.
--
-- Seuil de 20 admissions :
-- 1 624 formations-sessions retenues.
-- 53 avec au moins 50 % d'admissions en PC.
--
-- Seuil de 30 admissions :
-- 1 113 formations-sessions retenues.
-- 39 avec au moins 50 % d'admissions en PC.
--
-- Le seuil de 20 admissions a été retenu
-- comme compromis méthodologique.
--
-- Il ne constitue pas un seuil de significativité
-- statistique.


-- 7 - Anomalie identifiée dans l'axe 5
--
-- Formation 25331 - Session 2024 - Académie d'Amiens.
--
-- Un effectif de candidats classés issus du bac
-- technologique est supérieur à celui des candidats.
--
-- Cette anomalie concerne un sous-groupe étudié
-- dans l'axe 5.
--
-- Elle ne justifie pas automatiquement une exclusion
-- dans l'axe 3.
--
-- Son origine reste à vérifier avec l'équipe.


-- ============================================================
-- LIMITES METHODOLOGIQUES GENERALES
-- ============================================================

-- Les effectifs cumulés par formation ne correspondent pas
-- nécessairement à des candidats uniques.
--
-- Il convient de distinguer les candidats classés,
-- les candidats ayant reçu une proposition et les admis.
--
-- Les propositions ne sont pas explicitement ventilées
-- par phase dans le dictionnaire de données.
--
-- Les comparaisons doivent porter sur des périmètres
-- et des phases compatibles.
--
-- Les différences d'effectifs et d'offre de formation
-- doivent être prises en compte dans les comparaisons.
--
-- Le périmètre géographique est limité aux académies
-- de Lille et d'Amiens.
-- Les résultats ne sont donc pas généralisables
-- à l'ensemble du territoire national.
--
-- Le seuil de 20 admissions retenu dans la question 4B
-- est un choix méthodologique visant à limiter
-- l'influence des petits effectifs.
-- Il ne constitue pas un seuil de significativité
-- statistique.
--
-- Une forte proportion d'admissions en phase
-- complémentaire ne signifie pas nécessairement
-- une difficulté de recrutement.
--
-- Les dépassements de capacité d'accueil observés
-- nécessitent des vérifications complémentaires.
--
-- La comparaison entre 2024 et 2025 porte sur
-- l'offre disponible chaque année et non sur
-- un ensemble strictement identique de formations.
--
-- Les résultats permettent d'identifier des tendances,
-- mais ne permettent pas d'établir des liens de causalité.


-- ============================================================
-- CONCLUSION GENERALE
-- ============================================================

-- L'analyse du processus d'admission Parcoursup
-- dans les académies de Lille et d'Amiens met en
-- évidence plusieurs tendances entre 2024 et 2025.
--
-- Sur les deux années cumulées, le taux de proposition
-- calculé atteint 39,68 %.
--
-- Un écart important existe entre les effectifs
-- de classement, de proposition et d'admission.
--
-- Entre 2024 et 2025, le nombre de voeux augmente
-- de 6,23 %, tandis que le nombre de propositions
-- diminue de 1,91 %.
--
-- Le taux de proposition passe ainsi de 41,31 %
-- à 38,14 %, soit une baisse de 3,17 points.
--
-- Malgré cette diminution, le nombre total
-- d'admissions augmente de 2,89 %.
--
-- La phase principale concentre 90,53 %
-- des admissions sur les deux années cumulées.
--
-- La phase complémentaire représente 9,47 %
-- des admissions.
--
-- Cette répartition reste relativement stable
-- entre 2024 et 2025.
--
-- Toutefois, la phase complémentaire joue un rôle
-- important dans le recrutement de certaines formations.
--
-- Parmi les 1 624 formations-sessions comptabilisant
-- au moins 20 admissions, 53 réalisent au moins
-- la moitié de leurs admissions en phase complémentaire.
--
-- Plusieurs licences de langues figurent parmi
-- les formations présentant les proportions
-- les plus élevées.
--
-- Les contrôles qualité et l'analyse de sensibilité
-- permettent de conforter les principales tendances,
-- malgré certaines incohérences restant à expliquer.
--
-- Une analyse complémentaire des capacités d'accueil,
-- de l'offre de formation et des profils des candidats
-- permettrait d'approfondir ces observations.


-- Difficultés d'accès aux formations identifiées :
--
-- L'augmentation du nombre de voeux s'accompagne
-- d'une diminution du nombre de propositions.
--
-- Le taux de proposition diminue de 3,17 points
-- entre 2024 et 2025.
--
-- Cette évolution peut traduire une pression accrue
-- sur l'accès à certaines formations.
--
-- Certaines formations réalisent une part importante
-- de leurs admissions en phase complémentaire.
--
-- Ces observations montrent des différences dans
-- le processus d'admission selon les formations.
--
-- Toutefois, les résultats ne permettent pas
-- d'identifier précisément les causes de ces écarts.
-- Recommandations et pistes d'approfondissement :
--
-- Comparer les résultats selon les académies
-- et les types de formations.
--
-- Etudier l'évolution des capacités d'accueil
-- par rapport au nombre de voeux.
--
-- Approfondir l'analyse des formations présentant
-- une forte proportion d'admissions en phase
-- complémentaire.
--
-- Comparer les formations présentes sur les deux
-- années afin de travailler à périmètre constant.
--
-- Croiser les résultats avec les autres axes
-- d'analyse du projet Parcoursup.
--
-- Vérifier l'origine des anomalies identifiées
-- et des dépassements de capacité d'accueil.
--
-- Confirmer le périmètre des propositions
-- dans les données sources.


-- ============================================================
-- FIN DE L'ANALYSE
-- ============================================================