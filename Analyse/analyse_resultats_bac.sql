-- ==========================================
-- ANALYSE DES RESULTATS DU BACCALAUREAT
-- Sessions 2024 et 2025
-- Académies de Lille et Amiens
-- ==========================================


-- 1. Le nombre d'inscrits a-t-il augmenté ou diminué ?

WITH nb_inscrits AS (
SELECT SESSION ,SUM(nb_inscrits) AS nombre_inscrits
FROM resultats_bac rb 
GROUP BY SESSION
),
comparaison_inscrits AS ( 
SELECT nombre_inscrits ,SESSION,
LAG(nombre_inscrits) OVER (ORDER BY session) AS inscrits_precedents
FROM nb_inscrits )
SELECT SESSION,
nombre_inscrits,
inscrits_precedents,
nombre_inscrits-inscrits_precedents AS difference,
round(
(nombre_inscrits - inscrits_precedents ) * 100.0
/ NULLIF(inscrits_precedents , 0),2)AS evolution
FROM comparaison_inscrits ;

-- Entre 2024 et 2025, le nombre d'inscrits au
-- baccalauréat dans les académies de Lille et Amiens
-- est passé de 67 834 à 67 481.
-- Cela représente une diminution de 353 inscrits,
-- soit une baisse de 0,52 %.


-- 2. Évolution du taux de réussite entre 2024 et 2025

WITH reussite_par_annee AS (
    SELECT session,
    sum (rb.nb_admis_totaux )*100.0
    /NULLIF(SUM(rb.nb_presents), 0)AS taux_reussite
    FROM resultats_bac rb
    GROUP BY session
),
comparaison_reussite AS (
    SELECT session,
           taux_reussite,
           LAG(taux_reussite) OVER (ORDER BY SESSION ) AS taux_precedent
    FROM reussite_par_annee 
)
SELECT session,
       taux_reussite,
       taux_precedent,
      round(taux_reussite - taux_precedent,2) AS difference_points
FROM comparaison_reussite;

-- Entre 2024 et 2025, le taux de réussite au
-- baccalauréat dans les académies de Lille et Amiens
-- est passé de 90,13 % à 90,47 %.
-- Cela représente une légère hausse de 0,34 point
-- de pourcentage.

-- 3. Évolution du taux d'absentéisme

WITH absenteisme AS (
    SELECT session,
    sum (rb.nb_inscrits-nb_presents)*100.0
    /NULLIF(SUM(nb_inscrits), 0)AS taux_absenteisme
    FROM resultats_bac rb
    GROUP BY session
),
comparaison_absenteisme AS (
    SELECT session,
          taux_absenteisme,
           LAG(taux_absenteisme) OVER (ORDER BY SESSION ) AS taux_precedent
    FROM 	absenteisme
)
SELECT session,
   taux_absenteisme,
       taux_precedent,
      round(taux_absenteisme - taux_precedent,2) AS difference_points
FROM comparaison_absenteisme;

-- Entre 2024 et 2025, le taux d'absentéisme
-- dans les académies de Lille et Amiens
-- reste quasiment stable, autour de 0,59 %.
-- L'évolution est négligeable.


-- 4. Quelle voie a connu la plus forte progression ?

WITH reussite_par_annee AS (
    SELECT session,voie,
    sum (rb.nb_admis_totaux )*100.0
    /NULLIF(SUM(rb.nb_presents), 0)AS taux_reussite
    FROM resultats_bac rb
    GROUP BY SESSION,voie 
),
comparaison_reussite AS (
    SELECT session,voie ,
           taux_reussite,
          LAG(taux_reussite) OVER (
    PARTITION BY voie
    ORDER BY session
) AS taux_precedent
    FROM reussite_par_annee 
)
SELECT session,voie,
       taux_reussite,
       taux_precedent,
      round(taux_reussite - taux_precedent,2) AS difference_points
FROM comparaison_reussite
WHERE SESSION = 2025
ORDER BY difference_points DESC  ;

-- La voie technologique connaît la plus forte
-- progression du taux de réussite entre 2024 et 2025,
-- avec une augmentation de 0,70 point de pourcentage.


-- 5. Quelle voie a connu la plus forte baisse ?

-- Aucune voie ne connaît de baisse du taux de réussite.
-- La voie professionnelle présente cependant
-- la progression la plus faible, avec +0,22 point.


-- 6. Quel est l'écart entre les filles et les garçons ?

WITH reussite_par_sexe AS (
    SELECT session,rb.sexe ,
    sum (rb.nb_admis_totaux )*100.0
    /NULLIF(SUM(rb.nb_presents), 0)AS taux_reussite
    FROM resultats_bac rb
    GROUP BY SESSION,rb.sexe
    ),
    comparaison_sexe AS (
    SELECT SESSION,
    MAX(CASE
    WHEN sexe = 'Féminin' THEN taux_reussite
END) AS taux_filles,
MAX(CASE
    WHEN sexe = 'Masculin' THEN taux_reussite
END) AS taux_garcons
FROM reussite_par_sexe
GROUP BY SESSION)
SELECT session,
   taux_filles,
       taux_garcons,
      round(taux_filles - taux_garcons,2) AS ecarts_points
FROM comparaison_sexe;

-- Dans les académies de Lille et Amiens,
-- les filles présentent un taux de réussite supérieur
-- à celui des garçons en 2024 et en 2025.
-- L'écart passe de 4,17 à 4,38 points de pourcentage.
-- Malgré une amélioration des résultats pour les deux
-- sexes, l'écart se creuse légèrement.

-- 6.b Écart du taux de réussite entre les filles
-- et les garçons par académie et par session.

-- 6.b Écart entre les filles et les garçons par académie

WITH reussite_par_sexe AS (
    SELECT session, libelle_academie, rb.sexe,
        SUM(rb.nb_admis_totaux) * 100.0
        / NULLIF(SUM(rb.nb_presents), 0) AS taux_reussite
    FROM resultats_bac rb
    GROUP BY session, libelle_academie, rb.sexe
),
comparaison_sexe AS (
    SELECT session, libelle_academie,
        MAX(CASE
            WHEN sexe = 'Féminin' THEN taux_reussite
        END) AS taux_filles,
        MAX(CASE
            WHEN sexe = 'Masculin' THEN taux_reussite
        END) AS taux_garcons
    FROM reussite_par_sexe
    GROUP BY session, libelle_academie
)
SELECT session,
       libelle_academie,
       ROUND(taux_filles, 2) AS taux_filles,
       ROUND(taux_garcons, 2) AS taux_garcons,
       ROUND(taux_filles - taux_garcons, 2) AS ecart_points
FROM comparaison_sexe
ORDER BY session, libelle_academie;

-- Dans les deux académies, les filles présentent
-- un taux de réussite supérieur à celui des garçons.
--
-- À Amiens, l'écart se réduit entre 2024 et 2025,
-- passant de 5,52 à 5,10 points.
--
-- À Lille, l'écart augmente, passant de
-- 3,57 à 4,08 points.
--
-- L'académie d'Amiens présente l'écart le plus
-- important entre les filles et les garçons.


-- 7. Quelles séries ou spécialités ont le plus progressé ?

WITH harmonisation_series AS (
    SELECT *,
        CASE
            WHEN serie = 'GENERALE' THEN 'BAC GENERAL'
            WHEN serie = 'ST2S' THEN 'BAC ST2S'
            WHEN serie = 'STAV' THEN 'BAC STAV'
            WHEN serie = 'STD2A' THEN 'BAC STD2A'
            WHEN serie = 'STHR' THEN 'BAC STHR'
            WHEN serie = 'STI2D' THEN 'BAC STI2D'
            WHEN serie = 'STL' THEN 'BAC STL'
            WHEN serie = 'STMG' THEN 'BAC STMG'
            ELSE serie
        END AS serie_harmonisee
    FROM resultats_bac
),

reussite_par_serie AS (
    SELECT session, serie_harmonisee,
        SUM(rb.nb_admis_totaux) * 100.0
        / NULLIF(SUM(rb.nb_presents), 0) AS taux_reussite
    FROM harmonisation_series rb
    GROUP BY session, serie_harmonisee
),

comparaison_reussite AS (
    SELECT session, serie_harmonisee,
        taux_reussite,
        LAG(taux_reussite) OVER (
            PARTITION BY serie_harmonisee
            ORDER BY session
        ) AS taux_precedent
    FROM reussite_par_serie
)

SELECT session,
       serie_harmonisee,
       taux_reussite,
       taux_precedent,
       ROUND(taux_reussite - taux_precedent, 2) AS difference_points
FROM comparaison_reussite
WHERE session = 2025
ORDER BY difference_points DESC NULLS LAST;

-- Entre 2024 et 2025, le BAC STHR enregistre
-- la plus forte progression du taux de réussite,
-- passant de 92,41 % à 98,45 %, soit +6,04 points.
-- Il est suivi du BAC STL (+2,15 points)
-- et du BAC STI2D (+2,01 points).
-- Le BAC STMG enregistre une légère baisse
-- de 0,26 point.
--
-- Une harmonisation des intitulés des séries
-- a été nécessaire pour comparer les deux années.
-- Les séries professionnelles ne sont pas encore
-- comparables en raison des différences de libellés.