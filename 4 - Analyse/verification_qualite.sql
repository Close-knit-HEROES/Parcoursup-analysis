-- ============================================================
-- PROJET PARCOURSUP 2024 - 2025
-- CONTROLES QUALITE ET VERIFICATION DES DONNEES
-- Auteur : Emilie Farah
-- Académies de Lille et d'Amiens
-- Sessions 2024 et 2025
-- ============================================================

-- OBJECTIF :
--
-- Vérifier la qualité, la cohérence et la fiabilité
-- des données utilisées dans les différents axes
-- d'analyse du projet Parcoursup.
--
-- Identifier les éventuelles anomalies,
-- mesurer leur impact sur les indicateurs
-- et documenter les limites méthodologiques.

-- DECISION METHODOLOGIQUE VALIDEE PAR LE FORMATEUR :
--
-- Les anomalies identifiées sont conservées
-- dans les données et les analyses principales.
--
-- Elles doivent être identifiées, documentées
-- et présentées dans les contrôles qualité.
--
-- Les exclusions temporaires réalisées dans ce script
-- servent uniquement aux analyses de sensibilité.
--
-- Aucune modification ni suppression des données
-- sources n'est effectuée.


-- ============================================================
-- PARTIE 1 - VERIFICATIONS GENERALES DE LA BASE
-- ============================================================


-- ============================================================
-- 1.1 - Vérification des séries du baccalauréat
-- ============================================================

-- Objectif :
-- Identifier les différentes séries présentes
-- dans les données du baccalauréat par session.

-- Table utilisée :
-- resultats_bac

SELECT DISTINCT session, serie
FROM public.resultats_bac
ORDER BY session, serie;

-- Utilité :
-- Vérifier les catégories disponibles avant
-- de réaliser les analyses par type de bac.


-- ============================================================
-- 1.2 - Vérification des doublons
-- ============================================================

-- Objectif :
-- Vérifier l'unicité de la clé composite
-- cod_aff_form et session.

-- Table utilisée :
-- localisation

SELECT
    cod_aff_form,
    session,
    COUNT(*) AS nb_doublons
FROM public.localisation
GROUP BY cod_aff_form, session
HAVING COUNT(*) > 1;

-- Résultat attendu :
-- Aucune ligne retournée.
--
-- La clé composite permet d'identifier une formation
-- pour une session donnée.
--
-- Ce contrôle porte uniquement sur localisation.


-- ============================================================
-- 1.3 - Vérification de la structure des tables
-- ============================================================

-- Objectif :
-- Identifier les colonnes et leurs types de données.

-- Source utilisée :
-- information_schema.columns

SELECT
    table_name,
    column_name,
    data_type
FROM information_schema.columns
WHERE table_schema = 'public'
ORDER BY table_name, ordinal_position;

-- Utilité :
-- Vérifier les types de données après importation
-- et faciliter la construction des requêtes SQL.


-- ============================================================
-- 1.4 - Inventaire des colonnes par table
-- ============================================================

-- Objectif :
-- Obtenir une vision synthétique des colonnes
-- disponibles dans chaque table.

SELECT
    table_name,
    STRING_AGG(
        column_name, ', ' ORDER BY ordinal_position
    ) AS colonnes
FROM information_schema.columns
WHERE table_schema = 'public'
GROUP BY table_name
ORDER BY table_name;


-- ============================================================
-- 1.5 - Identification des intitulés de formation
-- ============================================================

-- Objectif :
-- Identifier les différents intitulés de formation
-- présents dans la base.

-- Table utilisée :
-- formation

SELECT DISTINCT lib_for_voe_ins
FROM formation
ORDER BY lib_for_voe_ins;

-- Point de vigilance :
-- Des différences de casse ou de libellé peuvent
-- entraîner la distinction de formations similaires.
--
-- Les comparaisons reposent sur les intitulés
-- présents dans les données.


-- ============================================================
-- 1.6 - Formations communes aux deux académies
-- ============================================================

-- Objectif :
-- Identifier les intitulés de formation présents
-- dans les académies de Lille et d'Amiens
-- pour une même session.

-- Tables utilisées :
-- formation
-- localisation

SELECT
    f.lib_for_voe_ins,
    f.session,
    COUNT(DISTINCT l.acad_mies) AS nb_academies
FROM formation f
JOIN localisation l
    ON f.cod_aff_form = l.cod_aff_form
    AND f.session = l.session
WHERE l.acad_mies IN ('Lille', 'Amiens')
GROUP BY f.lib_for_voe_ins, f.session
HAVING COUNT(DISTINCT l.acad_mies) = 2
ORDER BY f.lib_for_voe_ins, f.session;

-- Utilité :
-- Faciliter les comparaisons entre académies
-- sur des intitulés de formation communs.
--
-- Limite :
-- Un intitulé identique ne garantit pas des
-- capacités d'accueil ou des conditions identiques.
--
-- Cette requête identifie les intitulés communs
-- par session, et non nécessairement sur les
-- deux années simultanément.


-- ============================================================
-- PARTIE 2 - AXE 5 : DISPARITES SOCIALES ET DE GENRE
-- Issue GitHub : #83
-- ============================================================


-- ============================================================
-- 2.1 - Vérification des valeurs NULL dans les candidatures
-- ============================================================

-- Objectif :
-- Vérifier la présence de valeurs manquantes
-- dans les effectifs de candidats selon le type
-- de baccalauréat et le statut de boursier.

-- Table utilisée :
-- effectif_phase_principale

SELECT
    COUNT(*) - COUNT(nb_voe_pp_bg) AS null_bg,
    COUNT(*) - COUNT(nb_voe_pp_bg_brs) AS null_bg_brs,
    COUNT(*) - COUNT(nb_voe_pp_bt) AS null_bt,
    COUNT(*) - COUNT(nb_voe_pp_bt_brs) AS null_bt_brs,
    COUNT(*) - COUNT(nb_voe_pp_bp) AS null_bp,
    COUNT(*) - COUNT(nb_voe_pp_bp_brs) AS null_bp_brs
FROM effectif_phase_principale;

-- Résultat obtenu :
-- Aucune valeur NULL dans les six colonnes contrôlées.


-- ============================================================
-- 2.2 - Vérification des valeurs NULL dans les classements
-- ============================================================

-- Objectif :
-- Vérifier la présence de valeurs manquantes
-- dans les effectifs de candidats classés.

-- Table utilisée :
-- classement_etablissement

SELECT
    COUNT(*) - COUNT(nb_cla_pp_bg) AS null_bg,
    COUNT(*) - COUNT(nb_cla_pp_bg_brs) AS null_bg_brs,
    COUNT(*) - COUNT(nb_cla_pp_bt) AS null_bt,
    COUNT(*) - COUNT(nb_cla_pp_bt_brs) AS null_bt_brs,
    COUNT(*) - COUNT(nb_cla_pp_bp) AS null_bp,
    COUNT(*) - COUNT(nb_cla_pp_bp_brs) AS null_bp_brs
FROM classement_etablissement;

-- Résultat obtenu :
-- Aucune valeur NULL dans les six colonnes contrôlées.


-- ============================================================
-- 2.3 - Cohérence des effectifs boursiers parmi les candidats
-- ============================================================

-- Objectif :
-- Vérifier que le nombre de candidats boursiers
-- ne dépasse pas le nombre total de candidats
-- pour chaque type de baccalauréat.

-- Table utilisée :
-- effectif_phase_principale

SELECT COUNT(*) AS nb_anomalies
FROM effectif_phase_principale
WHERE nb_voe_pp_bg_brs > nb_voe_pp_bg
   OR nb_voe_pp_bt_brs > nb_voe_pp_bt
   OR nb_voe_pp_bp_brs > nb_voe_pp_bp;

-- Résultat obtenu :
-- 0 anomalie.
--
-- Les effectifs boursiers sont cohérents
-- avec les effectifs totaux.


-- ============================================================
-- 2.4 - Cohérence des effectifs boursiers parmi les classés
-- ============================================================

-- Objectif :
-- Vérifier que le nombre de candidats boursiers
-- classés ne dépasse pas le nombre total de classés.

-- Table utilisée :
-- classement_etablissement

SELECT COUNT(*) AS nb_anomalies
FROM classement_etablissement
WHERE nb_cla_pp_bg_brs > nb_cla_pp_bg
   OR nb_cla_pp_bt_brs > nb_cla_pp_bt
   OR nb_cla_pp_bp_brs > nb_cla_pp_bp;

-- Résultat obtenu :
-- 0 anomalie.


-- ============================================================
-- 2.5 - Cohérence entre candidats et candidats classés
-- ============================================================

-- Objectif :
-- Vérifier que le nombre de candidats classés
-- ne dépasse pas le nombre de candidats.
--
-- Contrôle réalisé pour chaque type de bac,
-- pour les effectifs totaux, les boursiers
-- et les non-boursiers.

-- Tables utilisées :
-- effectif_phase_principale
-- classement_etablissement

SELECT *
FROM effectif_phase_principale epp
JOIN classement_etablissement ce
    ON epp.cod_aff_form = ce.cod_aff_form
    AND epp.session = ce.session
WHERE ce.nb_cla_pp_bg > epp.nb_voe_pp_bg
   OR ce.nb_cla_pp_bt > epp.nb_voe_pp_bt
   OR ce.nb_cla_pp_bp > epp.nb_voe_pp_bp
   OR ce.nb_cla_pp_bg_brs > epp.nb_voe_pp_bg_brs
   OR ce.nb_cla_pp_bt_brs > epp.nb_voe_pp_bt_brs
   OR ce.nb_cla_pp_bp_brs > epp.nb_voe_pp_bp_brs
   OR ce.nb_cla_pp_bg - ce.nb_cla_pp_bg_brs
      > epp.nb_voe_pp_bg - epp.nb_voe_pp_bg_brs
   OR ce.nb_cla_pp_bt - ce.nb_cla_pp_bt_brs
      > epp.nb_voe_pp_bt - epp.nb_voe_pp_bt_brs
   OR ce.nb_cla_pp_bp - ce.nb_cla_pp_bp_brs
      > epp.nb_voe_pp_bp - epp.nb_voe_pp_bp_brs;

-- Résultat obtenu :
-- 1 formation-session présente une anomalie.
--
-- Code formation : 25331.
-- Session : 2024.
--
-- Bac technologique :
-- Nombre total de candidats : 70.
-- Nombre total de classés : 71.
--
-- Candidats boursiers : 18.
-- Classés boursiers : 18.
--
-- Candidats non-boursiers : 52.
-- Classés non-boursiers : 53.
--
-- Le taux de classement des non-boursiers
-- atteint donc 101,92 %.
--
-- Cette situation constitue une incohérence
-- entre les effectifs de candidatures et de classement.


-- ============================================================
-- 2.6 - Identification de la formation concernée
-- ============================================================

-- Table utilisée :
-- formation

SELECT *
FROM formation
WHERE cod_aff_form = '25331'
AND session = 2024;

-- Résultat obtenu :
-- Licence - Arts plastiques -
-- Parcours Histoire de l'Art et Archéologie.


-- ============================================================
-- 2.7 - Identification de l'académie concernée
-- ============================================================

-- Table utilisée :
-- localisation

SELECT
    cod_aff_form,
    session,
    acad_mies
FROM localisation
WHERE cod_aff_form = '25331'
AND session = 2024;

-- Résultat obtenu :
-- Académie d'Amiens.


-- ============================================================
-- 2.8 - Vérification des effectifs négatifs
-- ============================================================

-- Objectif :
-- Vérifier qu'aucun effectif de candidats
-- ou de candidats classés n'est négatif.

-- Tables utilisées :
-- effectif_phase_principale
-- classement_etablissement

SELECT COUNT(*) AS anomalies_negatives
FROM effectif_phase_principale epp
JOIN classement_etablissement ce
    ON epp.cod_aff_form = ce.cod_aff_form
    AND epp.session = ce.session
WHERE epp.nb_voe_pp_bg < 0
   OR epp.nb_voe_pp_bg_brs < 0
   OR epp.nb_voe_pp_bt < 0
   OR epp.nb_voe_pp_bt_brs < 0
   OR epp.nb_voe_pp_bp < 0
   OR epp.nb_voe_pp_bp_brs < 0
   OR ce.nb_cla_pp_bg < 0
   OR ce.nb_cla_pp_bg_brs < 0
   OR ce.nb_cla_pp_bt < 0
   OR ce.nb_cla_pp_bt_brs < 0
   OR ce.nb_cla_pp_bp < 0
   OR ce.nb_cla_pp_bp_brs < 0;

-- Résultat obtenu :
-- 0 effectif négatif dans les colonnes contrôlées.


-- ============================================================
-- 2.9 - Analyse de sensibilité de l'anomalie de classement
-- ============================================================

-- Objectif :
-- Mesurer l'impact de l'anomalie identifiée
-- sur les taux globaux de classement.
--
-- La formation 25331 de la session 2024
-- est temporairement exclue du calcul.
--
-- Cette exclusion ne modifie pas les données sources.

-- Tables utilisées :
-- effectif_phase_principale
-- classement_etablissement

SELECT
    ROUND(
        SUM(ce.nb_cla_pp_bg_brs) * 100.0
        / NULLIF(SUM(epp.nb_voe_pp_bg_brs), 0), 2
    ) AS boursiers_bac_general,
    ROUND(
        SUM(ce.nb_cla_pp_bg - ce.nb_cla_pp_bg_brs) * 100.0
        / NULLIF(
            SUM(epp.nb_voe_pp_bg - epp.nb_voe_pp_bg_brs), 0
        ), 2
    ) AS non_boursiers_bac_general,
    ROUND(
        SUM(ce.nb_cla_pp_bt_brs) * 100.0
        / NULLIF(SUM(epp.nb_voe_pp_bt_brs), 0), 2
    ) AS boursiers_bac_technologique,
    ROUND(
        SUM(ce.nb_cla_pp_bt - ce.nb_cla_pp_bt_brs) * 100.0
        / NULLIF(
            SUM(epp.nb_voe_pp_bt - epp.nb_voe_pp_bt_brs), 0
        ), 2
    ) AS non_boursiers_bac_technologique,
    ROUND(
        SUM(ce.nb_cla_pp_bp_brs) * 100.0
        / NULLIF(SUM(epp.nb_voe_pp_bp_brs), 0), 2
    ) AS boursiers_bac_professionnel,
    ROUND(
        SUM(ce.nb_cla_pp_bp - ce.nb_cla_pp_bp_brs) * 100.0
        / NULLIF(
            SUM(epp.nb_voe_pp_bp - epp.nb_voe_pp_bp_brs), 0
        ), 2
    ) AS non_boursiers_bac_professionnel
FROM effectif_phase_principale epp
JOIN classement_etablissement ce
    ON epp.cod_aff_form = ce.cod_aff_form
    AND epp.session = ce.session
WHERE NOT (
    epp.cod_aff_form = '25331'
    AND epp.session = 2024
);

-- Résultats avant exclusion :
--
-- Bac général :
-- Boursiers : 84,59 %.
-- Non-boursiers : 84,58 %.
--
-- Bac technologique :
-- Boursiers : 73,43 %.
-- Non-boursiers : 79,93 %.
--
-- Bac professionnel :
-- Boursiers : 75,97 %.
-- Non-boursiers : 79,58 %.
--
-- Résultats après exclusion temporaire :
--
-- Bac général :
-- Boursiers : 84,58 %.
-- Non-boursiers : 84,57 %.
--
-- Bac technologique :
-- Boursiers : 73,42 %.
-- Non-boursiers : 79,93 %.
--
-- Bac professionnel :
-- Boursiers : 75,97 %.
-- Non-boursiers : 79,57 %.
--
-- Interprétation :
-- La variation maximale des taux globaux arrondis
-- est de 0,01 point de pourcentage.
--
-- L'anomalie ne remet pas en cause les principales
-- tendances observées à l'échelle globale.
--
-- Décision méthodologique :
-- La formation est conservée dans les analyses
-- principales conformément aux recommandations
-- du formateur.
--
-- L'anomalie reste documentée et son origine
-- doit être vérifiée.


-- ============================================================
-- SYNTHESE DES CONTROLES - AXE 5
-- ============================================================

-- Aucune valeur NULL dans les effectifs contrôlés.
-- Aucun effectif négatif détecté.
-- Aucun effectif boursier supérieur à l'effectif total.
--
-- Une incohérence de classement identifiée :
-- Formation 25331, session 2024, académie d'Amiens.
--
-- L'analyse de sensibilité montre un impact très
-- faible sur les taux globaux de classement.
--
-- L'anomalie est conservée et documentée.
--
-- Les contrôles spécifiques aux indicateurs de genre
-- restent à compléter.


-- ============================================================
-- PARTIE 3 - AXE 3 : PROCESSUS D'ADMISSION
-- Issue GitHub : #81
-- ============================================================


-- ============================================================
-- 3.1 - Vérification des valeurs NULL
-- Question 1 : taux de proposition
-- ============================================================

-- Objectif :
-- Vérifier la présence de valeurs manquantes
-- dans les effectifs de voeux et de propositions.

-- Tables utilisées :
-- effectif_general
-- proposition

SELECT
    COUNT(*) AS nb_lignes,
    COUNT(*) - COUNT(eg.voe_tot) AS null_voeux,
    COUNT(*) - COUNT(p.prop_tot_bg) AS null_bg,
    COUNT(*) - COUNT(p.prop_tot_bt) AS null_bt,
    COUNT(*) - COUNT(p.prop_tot_bp) AS null_bp,
    COUNT(*) - COUNT(p.prop_tot_at) AS null_at
FROM effectif_general eg
JOIN proposition p
    ON eg.cod_aff_form = p.cod_aff_form
    AND eg.session = p.session;

-- Résultat obtenu :
-- 2 554 lignes.
-- Aucune valeur NULL dans les colonnes contrôlées.


-- ============================================================
-- 3.2 - Vérification de la cohérence des propositions
-- ============================================================

-- Objectif :
-- Vérifier l'absence d'effectifs négatifs.
--
-- Identifier les formations pour lesquelles
-- le nombre de propositions dépasse le nombre
-- total de voeux.

-- Tables utilisées :
-- effectif_general
-- proposition

SELECT
    eg.cod_aff_form,
    eg.session,
    eg.voe_tot,
    p.prop_tot_bg,
    p.prop_tot_bt,
    p.prop_tot_bp,
    p.prop_tot_at,
    (
        p.prop_tot_bg + p.prop_tot_bt
        + p.prop_tot_bp + p.prop_tot_at
    ) AS total_propositions
FROM effectif_general eg
JOIN proposition p
    ON eg.cod_aff_form = p.cod_aff_form
    AND eg.session = p.session
WHERE eg.voe_tot < 0
   OR p.prop_tot_bg < 0
   OR p.prop_tot_bt < 0
   OR p.prop_tot_bp < 0
   OR p.prop_tot_at < 0
   OR (
       p.prop_tot_bg + p.prop_tot_bt
       + p.prop_tot_bp + p.prop_tot_at
   ) > eg.voe_tot;

-- Résultat obtenu :
-- 12 formations-sessions présentent une incohérence.
--
-- Toutes concernent la session 2024.
--
-- Ces formations présentent un nombre de voeux nul
-- malgré la présence de propositions d'admission.
--
-- Aucun effectif négatif observé.


-- ============================================================
-- 3.3 - Identification détaillée des formations atypiques
-- ============================================================

-- Objectif :
-- Identifier les formations et les académies
-- concernées par les incohérences.
--
-- Vérifier si des voeux sont présents dans
-- les données des phases principale et complémentaire.

-- Tables utilisées :
-- effectif_general
-- proposition
-- formation
-- localisation
-- effectif_phase_principale
-- effectif_phase_complementaire

SELECT
    eg.cod_aff_form,
    eg.session,
    f.lib_for_voe_ins,
    l.acad_mies,
    eg.voe_tot,
    epp.nb_voe_pp,
    epc.nb_voe_pc,
    p.prop_tot_bg + p.prop_tot_bt
    + p.prop_tot_bp + p.prop_tot_at AS total_propositions
FROM effectif_general eg
JOIN proposition p
    ON eg.cod_aff_form = p.cod_aff_form
    AND eg.session = p.session
JOIN formation f
    ON eg.cod_aff_form = f.cod_aff_form
    AND eg.session = f.session
JOIN localisation l
    ON eg.cod_aff_form = l.cod_aff_form
    AND eg.session = l.session
JOIN effectif_phase_principale epp
    ON eg.cod_aff_form = epp.cod_aff_form
    AND eg.session = epp.session
JOIN effectif_phase_complementaire epc
    ON eg.cod_aff_form = epc.cod_aff_form
    AND eg.session = epc.session
WHERE eg.voe_tot = 0
AND (
    p.prop_tot_bg + p.prop_tot_bt
    + p.prop_tot_bp + p.prop_tot_at
) > 0;

-- Résultat obtenu :
--
-- 12 formations concernées en 2024.
--
-- Répartition géographique :
-- Académie de Lille : 9 formations.
-- Académie d'Amiens : 3 formations.
--
-- Types de formations :
-- 9 FCIL classes passerelles BTS.
-- 2 dispositifs SAS de préparation à l'apprentissage.
-- 1 diplôme universitaire CAES.
--
-- Pour ces formations :
-- Nombre total de voeux : 0.
-- Voeux en phase principale : 0.
-- Voeux en phase complémentaire : 0.
--
-- Nombre total de propositions : 121.
--
-- Codes des formations concernées :
-- 42692, 22295, 22305, 22337,
-- 22516, 25721, 22301, 22303,
-- 22518, 22297, 22307, 22514.
--
-- Hypothèse :
-- Le mode de recrutement particulier de ces
-- formations pourrait expliquer cette situation.
--
-- Cette hypothèse n'est pas confirmée et nécessite
-- une vérification dans les données sources.


-- ============================================================
-- 3.4 - Analyse de sensibilité du taux de proposition
-- ============================================================

-- Objectif :
-- Mesurer l'impact des 12 formations atypiques
-- sur le taux global de proposition.
--
-- Exclusion temporaire des formations présentant
-- des propositions malgré un nombre de voeux nul.
--
-- Aucune suppression des données sources.

-- Tables utilisées :
-- effectif_general
-- proposition

SELECT
    COUNT(*) AS nb_lignes,
    SUM(eg.voe_tot) AS total_voeux,
    SUM(
        p.prop_tot_bg + p.prop_tot_bt
        + p.prop_tot_bp + p.prop_tot_at
    ) AS total_proposition,
    ROUND(
        SUM(
            p.prop_tot_bg + p.prop_tot_bt
            + p.prop_tot_bp + p.prop_tot_at
        ) * 100.0
        / NULLIF(SUM(eg.voe_tot), 0), 2
    ) AS taux_proposition
FROM effectif_general eg
JOIN proposition p
    ON eg.cod_aff_form = p.cod_aff_form
    AND eg.session = p.session
WHERE NOT (
    eg.voe_tot = 0
    AND (
        p.prop_tot_bg + p.prop_tot_bt
        + p.prop_tot_bp + p.prop_tot_at
    ) > 0
);

-- Résultats avant exclusion :
--
-- Nombre de lignes : 2 554.
-- Total des voeux : 1 925 373.
-- Total des propositions : 763 915.
-- Taux de proposition : 39,68 %.
--
-- Résultats après exclusion temporaire :
--
-- Nombre de lignes : 2 542.
-- Total des voeux : 1 925 373.
-- Total des propositions : 763 794.
-- Taux de proposition : 39,67 %.
--
-- Interprétation :
-- La différence entre les taux arrondis
-- est de 0,01 point de pourcentage.
--
-- L'impact sur le taux global est très faible.
--
-- Décision méthodologique :
-- Les 12 formations sont conservées dans
-- les analyses principales.
--
-- Les anomalies sont documentées conformément
-- aux recommandations du formateur.


-- ============================================================
-- 3.5 - Vérification des valeurs NULL
-- Question 2 : classement, proposition et admission
-- ============================================================

-- Objectif :
-- Vérifier les valeurs manquantes dans les
-- effectifs de classement et d'admission.

-- Tables utilisées :
-- classement_etablissement
-- effectif_phase_complementaire
-- proposition
-- admis

SELECT
    COUNT(*) AS nb_lignes,
    COUNT(*) - COUNT(ce.nb_cla_pp) AS null_classes_pp,
    COUNT(*) - COUNT(epc.nb_cla_pc) AS null_classes_pc,
    COUNT(*) - COUNT(a.acc_pp) AS null_admis_pp,
    COUNT(*) - COUNT(a.acc_pc) AS null_admis_pc
FROM classement_etablissement ce
JOIN effectif_phase_complementaire epc
    ON ce.cod_aff_form = epc.cod_aff_form
    AND ce.session = epc.session
JOIN proposition p
    ON ce.cod_aff_form = p.cod_aff_form
    AND ce.session = p.session
JOIN admis a
    ON ce.cod_aff_form = a.cod_aff_form
    AND ce.session = a.session;

-- Résultat obtenu :
-- 2 554 lignes.
-- Aucune valeur NULL dans les colonnes contrôlées.
--
-- Les colonnes de propositions ont déjà été
-- contrôlées dans la section 3.1.


-- ============================================================
-- 3.6 - Vérification de la cohérence des admissions
-- ============================================================

-- Objectif :
-- Vérifier l'absence d'effectifs négatifs.
--
-- Vérifier que le nombre d'admis ne dépasse pas
-- le nombre de classés dans une même phase.
--
-- Vérifier que le total des admissions ne dépasse
-- pas le total des propositions.

-- Tables utilisées :
-- classement_etablissement
-- effectif_phase_complementaire
-- proposition
-- admis

SELECT
    ce.cod_aff_form,
    ce.session,
    ce.nb_cla_pp,
    epc.nb_cla_pc,
    a.acc_pp,
    a.acc_pc,
    p.prop_tot_bg + p.prop_tot_bt
    + p.prop_tot_bp + p.prop_tot_at AS total_propositions
FROM classement_etablissement ce
JOIN effectif_phase_complementaire epc
    ON ce.cod_aff_form = epc.cod_aff_form
    AND ce.session = epc.session
JOIN proposition p
    ON ce.cod_aff_form = p.cod_aff_form
    AND ce.session = p.session
JOIN admis a
    ON ce.cod_aff_form = a.cod_aff_form
    AND ce.session = a.session
WHERE ce.nb_cla_pp < 0
   OR epc.nb_cla_pc < 0
   OR a.acc_pp < 0
   OR a.acc_pc < 0
   OR a.acc_pp > ce.nb_cla_pp
   OR a.acc_pc > epc.nb_cla_pc
   OR (a.acc_pp + a.acc_pc) > (
       p.prop_tot_bg + p.prop_tot_bt
       + p.prop_tot_bp + p.prop_tot_at
   );

-- Résultat obtenu :
-- Aucune ligne retournée.
--
-- Aucun effectif négatif détecté.
-- Aucun nombre d'admis supérieur au nombre
-- de classés dans une même phase.
-- Aucun total d'admis supérieur au total
-- des propositions.
--
-- Limite :
-- Le périmètre exact des phases couvertes par
-- les propositions reste à confirmer.


-- ============================================================
-- PARTIE 4 - CONTROLES COMPLEMENTAIRES
-- AXE 3 : VERIFICATIONS DES EXPORTS CSV
-- ============================================================

-- Les contrôles suivants ont été rapportés lors
-- de l'analyse des exports CSV des questions 4A et 4B.
--
-- Les requêtes SQL correspondantes ne figurent pas
-- encore dans le présent script.
--
-- Les résultats doivent être reproduits en SQL
-- pour garantir leur traçabilité.


-- ============================================================
-- 4.1 - Vérification de l'export de la question 4A
-- ============================================================

-- Analyse de la part des admissions réalisées
-- en phase complémentaire par formation et session.
--
-- Résultats rapportés :
--
-- Nombre de lignes : 2 554.
-- Nombre de colonnes : 9.
-- Doublons : 0.
-- Effectifs négatifs : 0.
-- Formations sans admission : 34.
-- Pourcentages NULL : 34.
-- Incohérences dans le total des admissions : 0.
--
-- Formations avec au moins une admission
-- en phase complémentaire : 1 358.
--
-- Formations présentant un nombre d'admissions
-- supérieur à la capacité d'accueil : 265.
--
-- Interprétation :
-- Les valeurs NULL correspondent aux formations
-- ne comptabilisant aucune admission.
--
-- Elles sont justifiées par l'utilisation de NULLIF.
--
-- Les dépassements de capacité d'accueil ne sont
-- pas nécessairement des erreurs.
--
-- Leur origine reste à vérifier.


-- ============================================================
-- 4.2 - Analyse de sensibilité du seuil d'admissions
-- ============================================================

-- Objectif :
-- Limiter l'influence des faibles effectifs
-- dans l'identification des formations recrutant
-- principalement en phase complémentaire.
--
-- Trois seuils ont été comparés.
--
-- Résultats rapportés :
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
-- Décision méthodologique :
-- Le seuil de 20 admissions a été retenu
-- comme compromis pour l'analyse de la question 4B.
--
-- Il ne constitue pas un seuil de significativité
-- statistique.
--
-- Ce filtre définit le périmètre de l'analyse.
-- Il ne supprime aucune donnée de la base.


-- ============================================================
-- 4.3 - Vérification de l'export de la question 4B
-- ============================================================

-- Résultats rapportés :
--
-- Nombre de lignes : 1 624.
-- Nombre de colonnes : 9.
-- Minimum d'admissions : 20.
-- Valeurs NULL : 0.
-- Doublons : 0.
-- Effectifs négatifs : 0.
-- Incohérences dans les totaux : 0.
-- Erreurs de calcul des pourcentages : 0.
--
-- Formations avec au moins 50 % d'admissions
-- en phase complémentaire : 53.
--
-- Dépassements de capacité d'accueil : 226.
--
-- Les dépassements de capacité constituent
-- un point de vigilance et non une erreur confirmée.


-- ============================================================
-- PARTIE 5 - COHERENCE ENTRE LES AXES D'ANALYSE
-- ============================================================

-- Objectif :
-- Vérifier que les indicateurs communs aux
-- différents axes présentent les mêmes résultats.


-- ============================================================
-- 5.1 - Cohérence des effectifs de voeux
-- ============================================================

-- Résultats obtenus dans les axes 3 et 5 :
--
-- Session 2024 : 933 586 voeux.
-- Session 2025 : 991 787 voeux.
--
-- Total : 1 925 373 voeux.
--
-- Les résultats sont cohérents entre les deux axes.


-- ============================================================
-- 5.2 - Cohérence des effectifs d'admission
-- ============================================================

-- Résultats obtenus dans les axes 3 et 5 :
--
-- Session 2024 :
-- Admissions en phase principale : 56 944.
-- Admissions en phase complémentaire : 5 990.
-- Total : 62 934 admissions.
--
-- Session 2025 :
-- Admissions en phase principale : 58 647.
-- Admissions en phase complémentaire : 6 106.
-- Total : 64 753 admissions.
--
-- Total des deux sessions : 127 687 admissions.
--
-- Les résultats sont cohérents entre les deux axes.


-- ============================================================
-- 5.3 - Cohérence des pourcentages d'admission
-- ============================================================

-- Session 2024 :
-- Phase principale : 90,48 %.
-- Phase complémentaire : 9,52 %.
-- Total : 100 %.
--
-- Session 2025 :
-- Phase principale : 90,57 %.
-- Phase complémentaire : 9,43 %.
-- Total : 100 %.
--
-- Sessions cumulées :
-- Phase principale : 90,53 %.
-- Phase complémentaire : 9,47 %.
-- Total : 100 %.
--
-- Les pourcentages calculés sont cohérents
-- avec les effectifs d'admission.


-- ============================================================
-- PARTIE 6 - SYNTHESE GENERALE DES ANOMALIES
-- ============================================================

-- ANOMALIE 1 - AXE 5
--
-- Formation : 25331.
-- Session : 2024.
-- Académie : Amiens.
--
-- 71 candidats classés issus du bac technologique
-- pour 70 candidats.
--
-- Taux de classement des non-boursiers : 101,92 %.
--
-- Impact global après exclusion temporaire :
-- Variation maximale de 0,01 point sur les taux
-- de classement arrondis.
--
-- Statut : anomalie conservée et documentée.


-- ANOMALIE 2 - AXE 3
--
-- 12 formations présentent des propositions
-- malgré un nombre de voeux nul.
--
-- Toutes concernent la session 2024.
--
-- Lille : 9 formations.
-- Amiens : 3 formations.
--
-- Total : 121 propositions.
--
-- Impact sur le taux global de proposition :
-- Avant exclusion : 39,68 %.
-- Après exclusion temporaire : 39,67 %.
--
-- Statut : anomalies conservées et documentées.


-- POINT DE VIGILANCE - CAPACITES D'ACCUEIL
--
-- Certaines formations présentent un nombre
-- d'admissions supérieur à leur capacité d'accueil.
--
-- Ces situations ne sont pas automatiquement
-- considérées comme des erreurs.
--
-- Leur origine doit être étudiée avant toute
-- conclusion sur le remplissage des formations.


-- ============================================================
-- PARTIE 7 - CONTROLES RESTANT A COMPLETER
-- ============================================================

-- AXE 5 :
--
-- Vérifier les valeurs NULL dans les colonnes
-- voe_tot, voe_tot_f, pct_f, acc_pp et acc_pc.
--
-- Vérifier que les voeux féminins ne dépassent
-- pas le nombre total de voeux.
--
-- Vérifier que les pourcentages de filles admises
-- sont compris entre 0 et 100.
--
-- Vérifier les valeurs manquantes de pct_f
-- pour les formations présentant des admissions.
--
-- Reproduire en SQL la synthèse des écarts
-- de classement entre boursiers et non-boursiers.
--
-- Harmoniser les analyses principales avec
-- la décision de conservation des anomalies.


-- AXE 3 :
--
-- Reproduire en SQL les contrôles effectués
-- sur les exports CSV des questions 4A et 4B.
--
-- Confirmer le périmètre exact des propositions
-- dans le dictionnaire et les données sources.
--
-- Vérifier l'origine des dépassements
-- de capacité d'accueil.


-- AUTRES AXES :
--
-- Compléter ce script avec les contrôles
-- réalisés par les autres membres de l'équipe.
--
-- Documenter les anomalies, les résultats
-- et les décisions méthodologiques associées.


-- ============================================================
-- PARTIE 8 - CONCLUSION GENERALE
-- ============================================================

-- Les différents contrôles qualité permettent
-- de vérifier la cohérence des données utilisées
-- dans les analyses du projet Parcoursup.
--
-- Les vérifications portent notamment sur :
--
-- La structure des tables.
-- L'unicité de la clé composite.
-- Les valeurs manquantes.
-- Les effectifs négatifs.
-- La cohérence entre les différents effectifs.
-- La cohérence des indicateurs entre les axes.
-- L'identification des anomalies.
-- Les analyses de sensibilité.
--
-- Les analyses de sensibilité réalisées montrent
-- que les anomalies identifiées ont un impact
-- très faible sur les indicateurs globaux étudiés.
--
-- Leur impact local peut toutefois être plus important.
--
-- Conformément aux recommandations du formateur,
-- les anomalies sont conservées dans les données
-- et dans les analyses principales.
--
-- Elles sont présentées et documentées afin
-- de garantir la transparence de la démarche.
--
-- Les exclusions temporaires sont uniquement
-- utilisées pour mesurer leur impact.
--
-- Cette démarche permet de renforcer la fiabilité,
-- la reproductibilité et la traçabilité des analyses,
-- tout en reconnaissant les limites des données.
--
-- Les contrôles qualité ne garantissent pas
-- l'absence de toute erreur dans les données.
--
-- Ce script constitue un document évolutif,
-- pouvant être complété par l'ensemble de l'équipe.


-- ============================================================
-- FIN DU SCRIPT DE CONTROLE QUALITE
-- ============================================================