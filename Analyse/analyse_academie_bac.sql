-- =====================================================
-- ANALYSE COMPARATIVE DES ACADÉMIES DE LILLE ET D'AMIENS
-- Période : 2024-2025
-- Table : resultats_bac
-- =====================================================


-- QUESTION 1 : Quelle académie compte le plus de candidats ?

SELECT libelle_academie, SUM(nb_inscrits)
FROM resultats_bac rb
GROUP BY libelle_academie;

-- Résultats :
-- Amiens : 42 478 inscrits.
-- Lille : 92 837 inscrits.

-- Interprétation :
-- L'académie de Lille compte 50 359 candidats de plus
-- que celle d'Amiens, soit environ 2,19 fois plus de
-- candidats sur les deux années étudiées.


-- =====================================================
-- QUESTION 2 : Quelle académie a le meilleur taux de réussite ?
-- =====================================================

SELECT libelle_academie,
       ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) AS taux_reussite
FROM resultats_bac
GROUP BY libelle_academie;

-- Résultats :
-- Amiens : 89,34 %.
-- Lille : 90,74 %.

-- Interprétation :
-- L'académie de Lille présente le meilleur taux de réussite,
-- avec un écart de 1,40 point de pourcentage par rapport
-- à l'académie d'Amiens.


-- =====================================================
-- QUESTION 3 : Quelle académie a le plus fort taux d'échec ?
-- =====================================================

SELECT libelle_academie,
       ROUND(100.0 * SUM(nb_refuses_totaux)/SUM(nb_presents), 2) AS taux_echec
FROM resultats_bac rb
GROUP BY libelle_academie;

-- Résultats :
-- Amiens : 10,66 %.
-- Lille : 9,26 %.

-- Interprétation :
-- L'académie d'Amiens présente un taux d'échec plus élevé
-- que celle de Lille, avec un écart de 1,40 point
-- de pourcentage.


-- =====================================================
-- QUESTION 4 : Quelle académie a le plus fort taux d'absentéisme ?
-- =====================================================

SELECT libelle_academie,
       SUM(nb_inscrits - nb_presents) AS absent,
       ROUND(100.0 * SUM(nb_inscrits - nb_presents)/SUM(rb.nb_inscrits), 2) AS taux_absenteisme
FROM resultats_bac rb
GROUP BY libelle_academie;

-- Résultats :
-- Amiens : 268 absents, soit 0,63 %.
-- Lille : 536 absents, soit 0,58 %.

-- Interprétation :
-- Bien que Lille compte deux fois plus de candidats absents
-- qu'Amiens, son taux d'absentéisme est légèrement inférieur.
-- Amiens présente donc le taux d'absentéisme le plus élevé,
-- avec un écart de 0,05 point de pourcentage.


-- =====================================================
-- QUESTION 5 : Comment évoluent les écarts entre les
-- deux académies de 2024 à 2025 ?
-- =====================================================

SELECT libelle_academie,
       session,
       SUM(nb_inscrits) AS nb_total_inscrits,
       ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) AS taux_reussite,
       ROUND(100.0 * SUM(nb_inscrits - nb_presents)/SUM(rb.nb_inscrits), 2) AS taux_absenteisme
FROM resultats_bac rb
GROUP BY session, libelle_academie;

-- Résultats :
--
-- Académie | Année | Inscrits | Réussite | Absentéisme
-- Lille    | 2025  | 46 227   | 90,91 %  | 0,55 %
-- Amiens   | 2025  | 21 254   | 89,50 %  | 0,68 %
-- Lille    | 2024  | 46 610   | 90,56 %  | 0,60 %
-- Amiens   | 2024  | 21 224   | 89,19 %  | 0,58 %


-- INTERPRÉTATION : Évolution du nombre de candidats

-- Lille :
-- 2024 : 46 610 inscrits.
-- 2025 : 46 227 inscrits.
-- Évolution : -0,82 %.

-- Amiens :
-- 2024 : 21 224 inscrits.
-- 2025 : 21 254 inscrits.
-- Évolution : +0,14 %.

-- Lille connaît une légère diminution du nombre d'inscrits,
-- tandis que le nombre d'inscrits à Amiens reste relativement
-- stable.


-- INTERPRÉTATION : Évolution du taux de réussite

-- Lille :
-- 2024 : 90,56 %.
-- 2025 : 90,91 %.
-- Progression : +0,35 point.

-- Amiens :
-- 2024 : 89,19 %.
-- 2025 : 89,50 %.
-- Progression : +0,31 point.

-- Les deux académies connaissent une amélioration de leur
-- taux de réussite entre 2024 et 2025.
-- Cependant, Lille progresse légèrement plus rapidement.
-- L'écart entre les deux académies passe de 1,37 point
-- en 2024 à 1,41 point en 2025.
-- L'écart se creuse donc légèrement de 0,04 point.


-- INTERPRÉTATION : Évolution du taux d'absentéisme

-- Lille :
-- 2024 : 0,60 %.
-- 2025 : 0,55 %.
-- Évolution : -0,05 point.

-- Amiens :
-- 2024 : 0,58 %.
-- 2025 : 0,68 %.
-- Évolution : +0,10 point.

-- Le taux d'absentéisme diminue à Lille, tandis qu'il
-- augmente à Amiens.
-- En 2024, Lille présente un taux d'absentéisme légèrement
-- supérieur à celui d'Amiens.
-- En 2025, la tendance s'inverse : Amiens présente un taux
-- d'absentéisme supérieur à celui de Lille de 0,13 point.


-- =====================================================
-- QUESTION 6 : Comment se répartissent les candidats
-- par voie du baccalauréat ?
-- =====================================================

with inscrit_par_voie as (
select voie ,libelle_academie , SUM(nb_inscrits) as nb_inscrit_voie 
from resultats_bac 
group by voie , libelle_academie  
),
inscrit_par_academie as (
select libelle_academie, SUM(nb_inscrit_voie ) as total_inscrits_academie
from inscrit_par_voie 
group by libelle_academie 
),
calcul as (
select iv.voie, ia.libelle_academie, iv.nb_inscrit_voie ,
round( 100.0 * nb_inscrit_voie /total_inscrits_academie , 2) as pct_par_academie
from inscrit_par_academie ia
inner join inscrit_par_voie iv on ia.libelle_academie = iv.libelle_academie 
)
SELECT voie , libelle_academie, nb_inscrit_voie, pct_par_academie
from calcul ;


-- Résultats :
--
-- Voie          | Académie | Inscrits | Pourcentage
-- Général       | Lille    | 45 815   | 49,35 %
-- Général       | Amiens   | 20 182   | 47,51 %
-- Technologique | Lille    | 18 156   | 19,56 %
-- Technologique | Amiens   |  8 846   | 20,82 %
-- Professionnel | Lille    | 28 866   | 31,09 %
-- Professionnel | Amiens   | 13 450   | 31,66 %.

-- Interprétation :
-- Les deux académies présentent une répartition similaire
-- des candidats selon les voies du baccalauréat.
--
-- La voie générale est la plus représentée dans les deux
-- académies, suivie de la voie professionnelle, puis
-- de la voie technologique.
--
-- Lille présente une proportion de candidats en voie
-- générale supérieure à celle d'Amiens de 1,84 point.
--
-- Amiens présente une proportion légèrement plus élevée
-- de candidats en voie technologique (+1,26 point)
-- et professionnelle (+0,57 point).
--
-- Globalement, les différences de répartition entre
-- les deux académies restent faibles.

-- =====================================================
-- QUESTION 7 : Les deux académies rencontrent-elles
-- les mêmes difficultés selon les voies du baccalauréat ?
-- =====================================================
select libelle_academie, voie,
ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents),2) as taux_reussite,
ROUND (100.0 * SUM(nb_refuses_totaux)/SUM(nb_presents),2) as taux_echec,
ROUND(100.0 * SUM(nb_inscrits - nb_presents)/SUM(rb.nb_inscrits ),2) as taux_absenteisme
from resultats_bac rb 
group by libelle_academie , rb.voie ;

-- Résultats :
--
-- Académie | Voie          | Réussite | Échec   | Absentéisme
-- Lille    | Général       | 96,53 %  | 3,47 %  | 0,36 %
-- Amiens   | Général       | 95,32 %  | 4,68 %  | 0,41 %
-- Lille    | Technologique | 90,54 %  | 9,46 %  | 0,69 %
-- Amiens   | Technologique | 88,13 %  | 11,87 % | 0,64 %
-- Lille    | Professionnel | 81,62 %  | 18,38 % | 0,85 %
-- Amiens   | Professionnel | 81,12 %  | 18,88 % | 0,96 %


-- INTERPRÉTATION : Taux de réussite et d'échec

-- La voie générale présente les meilleurs taux de réussite
-- dans les deux académies, suivie de la voie technologique
-- puis de la voie professionnelle.

-- La voie professionnelle présente les taux d'échec les
-- plus élevés, avec 18,38 % à Lille et 18,88 % à Amiens.

-- Lille présente de meilleurs taux de réussite dans
-- chacune des trois voies du baccalauréat.

-- La voie technologique présente le plus grand écart
-- entre les deux académies, avec 2,41 points de différence.

-- À l'inverse, la voie professionnelle présente
-- le plus faible écart, avec seulement 0,50 point.


-- INTERPRÉTATION : Taux d'absentéisme

-- La voie professionnelle présente le taux d'absentéisme
-- le plus élevé dans les deux académies.

-- La voie générale présente le taux d'absentéisme
-- le plus faible dans les deux académies.

-- Amiens présente un taux d'absentéisme plus élevé
-- dans les voies générale et professionnelle.

-- Cependant, Lille présente un taux d'absentéisme
-- légèrement supérieur dans la voie technologique,
-- avec un écart de 0,05 point.


-- CONCLUSION :

-- Les deux académies rencontrent globalement les mêmes
-- difficultés selon les voies du baccalauréat.

-- La voie professionnelle concentre les taux d'échec
-- et d'absentéisme les plus élevés dans les deux académies.

-- Malgré ces similitudes, Lille obtient de meilleurs
-- taux de réussite dans chacune des trois voies.

-- La voie technologique présente le plus grand écart
-- de réussite entre les deux académies.

-- Les données permettent d'identifier ces différences,
-- mais ne permettent pas d'en déterminer les causes.