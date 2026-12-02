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

-- ============================================================
-- BAC - AXE 5 : ANALYSE SELON LA VOIE DU BACCALAURÉAT
-- ============================================================

-- Objectif :
-- Comparer les trois voies du baccalauréat (générale,
-- technologique et professionnelle) dans les académies
-- de Lille et d'Amiens pour les sessions 2024 et 2025.

-- Table utilisée : resultats_bac

-- ============================================================
-- 1. Quelle voie accueille le plus de candidats ?
-- ============================================================

SELECT voie, SUM(nb_inscrits) AS total_inscrits
FROM resultats_bac
GROUP BY voie;

-- Résultats :
-- Voie          | Nombre d'inscrits
-- Général       | 65 997
-- Professionnel | 42 316
-- Technologique | 27 002
-- Total         | 135 315

-- Analyse :
-- La voie générale accueille le plus de candidats avec
-- 65 997 inscrits, soit près de la moitié des candidats.
-- Elle est suivie de la voie professionnelle avec 42 316
-- inscrits, puis de la voie technologique avec 27 002 inscrits.


-- ============================================================
-- 2. Quelle voie présente le meilleur taux de réussite ?
-- ============================================================
select voie, ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) AS taux_reussite
from resultats_bac rb 
group by voie ;

-- Résultats :
-- Voie          | Taux de réussite
-- Général       | 96,16 %
-- Technologique | 89,75 %
-- Professionnel | 81,46 %

-- Analyse :
-- La voie générale présente le meilleur taux de réussite
-- avec 96,16 %, suivie de la voie technologique avec 89,75 %,
-- puis de la voie professionnelle avec 81,46 %.
-- L'écart de réussite entre la voie générale et la voie
-- professionnelle est de 14,70 points de pourcentage.
-- La voie professionnelle présente donc davantage
-- de difficultés en matière de réussite au baccalauréat.


-- ============================================================
-- 3. Quelle voie présente le plus fort taux d'échec ?
-- ============================================================
select voie,ROUND(100.0 * SUM(nb_refuses_totaux)/SUM(nb_presents), 2) AS taux_echec
from resultats_bac rb 
group by voie ;

-- Résultats :
-- Voie          | Taux d'échec
-- Professionnel | 18,54 %
-- Technologique | 10,25 %
-- Général       | 3,84 %

-- Analyse :
-- La voie professionnelle présente le taux d'échec
-- le plus élevé avec 18,54 %, suivie de la voie
-- technologique avec 10,25 % et de la voie générale
-- avec 3,84 %.
-- Le taux d'échec de la voie professionnelle est
-- environ 4,8 fois supérieur à celui de la voie générale.
-- Ces résultats confirment les écarts de réussite
-- observés précédemment entre les trois voies.


-- ============================================================
-- 4. Comment évolue le nombre de candidats dans les trois
--    voies entre 2024 et 2025 ?
-- ============================================================
with nb_inscrit_24 as (
	select voie, SUM(nb_inscrits) as nb_inscrits_24
	from resultats_bac rb 
	where session = '2024'
	group by voie 
	),
	nb_inscrit_25 as (
	select voie, SUM(nb_inscrits) as nb_inscrits_25
	from resultats_bac rb 
	where session = '2025'
	group by voie 
	),
	evolution as (
	select 	nb.voie ,nb.nb_inscrits_24, ni.nb_inscrits_25  , ROUND(100.0 * (nb_inscrits_25 - nb_inscrits_24)/ nb_inscrits_24,2)  as evol
	from nb_inscrit_24 nb
	inner join nb_inscrit_25 ni
	on nb.voie = ni.voie 
	)
	select voie ,nb_inscrits_24, nb_inscrits_25  ,evol
	from evolution ;

-- Résultats :
-- Voie          | Inscrits 2024 | Inscrits 2025 | Évolution
-- Technologique | 13 748        | 13 254        | -3,59 %
-- Général       | 33 127        | 32 870        | -0,78 %
-- Professionnel | 20 959        | 21 357        | +1,90 %


    -- Entre 2024 et 2025, la voie technologique enregistre
-- la plus forte baisse du nombre de candidats (-3,59 %),
-- avec 494 inscrits de moins.
-- La voie générale connaît une légère diminution (-0,78 %).
-- La voie professionnelle est la seule à enregistrer
-- une augmentation (+1,90 %), avec 398 inscrits supplémentaires.
-- Malgré cette évolution, la voie générale reste celle
-- qui accueille le plus de candidats.


-- ============================================================
-- 5. Quelle voie présente le plus grand écart de réussite
--    entre les deux académies ?
-- ============================================================
with taux_reussite_lille as (
select voie , libelle_academie,
ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) AS taux_lille
from resultats_bac rb
where rb.libelle_academie = 'Lille'
group by voie , libelle_academie 
),
taux_reussite_amiens as (
select voie , libelle_academie,
ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) AS taux_amiens
from resultats_bac rb
where rb.libelle_academie = 'Amiens'
group by voie , libelle_academie
),
ecart as (
select ta.voie, tl.libelle_academie , ta.taux_amiens , tl.taux_lille ,
ABS(ta.taux_amiens - tl.taux_lille) as ecart
from taux_reussite_amiens ta
inner join taux_reussite_lille tl
on ta.voie = tl.voie
)
select voie , libelle_academie , taux_amiens, taux_lille , ecart
from ecart ;

-- Résultats :
-- Voie          | Taux Amiens | Taux Lille | Écart (points)
-- Technologique | 88,13 %     | 90,54 %    | 2,41
-- Général       | 95,32 %     | 96,53 %    | 1,21
-- Professionnel | 81,12 %     | 81,62 %    | 0,50

-- Analyse :
-- La voie technologique présente le plus grand écart
-- de réussite entre les deux académies (2,41 points),
-- suivie de la voie générale (1,21 point).
-- La voie professionnelle présente le plus faible
-- écart (0,50 point).
-- L'académie de Lille obtient un meilleur taux
-- de réussite dans les trois voies du baccalauréat.


-- ============================================================
-- 6. Quelle voie présente le plus grand écart de réussite
--    entre les filles et les garçons ?
-- ============================================================
with taux_filles as (
select sexe , voie ,
ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) AS taux_filles
from resultats_bac rb
where sexe = 'Féminin'
group by voie , sexe
),
taux_garcons as (
select sexe , voie ,
ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) AS taux_garcons
from resultats_bac rb
where sexe = 'Masculin'
group by voie , sexe
),
ecart as (
select tg.voie, tf.sexe , tf.taux_filles  , tg.taux_garcons  ,
ABS(tf.taux_filles  - tg.taux_garcons ) as ecart
from taux_filles tf
inner join taux_garcons tg
on tf.voie = tg.voie
)
select voie, taux_filles , taux_garcons , ecart 
from ecart ;

-- Résultats :
-- Voie          | Taux filles | Taux garçons | Écart (points)
-- Technologique | 91,27 %     | 88,17 %      | 3,10
-- Général       | 96,75 %     | 95,44 %      | 1,31
-- Professionnel | 84,44 %     | 79,30 %      | 5,14

-- Analyse :
-- La voie professionnelle présente le plus grand écart
-- de réussite entre les filles et les garçons (5,14 points),
-- suivie de la voie technologique (3,10 points).
-- La voie générale présente le plus faible écart (1,31 point).
-- Les filles obtiennent un meilleur taux de réussite
-- dans les trois voies du baccalauréat.


-- ============================================================
-- CONCLUSION GÉNÉRALE DE L'AXE 5
-- ============================================================
-- La voie générale accueille le plus de candidats et
-- présente le meilleur taux de réussite (96,16 %).
-- La voie professionnelle présente le taux d'échec
-- le plus élevé (18,54 %), mais elle est la seule voie
-- dont le nombre d'inscrits augmente entre 2024 et 2025.
-- La voie technologique présente le plus grand écart
-- de réussite entre les académies de Lille et d'Amiens.
-- La voie professionnelle présente le plus grand écart
-- de réussite entre les filles et les garçons.
-- Ces résultats mettent en évidence des différences
-- de réussite selon la voie, le sexe et l'académie.

-- ============================================================
-- AXE 6 : ANALYSE SELON LES SÉRIES DU BACCALAURÉAT
-- ============================================================

-- ============================================================
-- Question 1 : Quelles séries attirent le plus de candidats ?
-- ============================================================
-- Requête :
select serie , SUM(rb.nb_inscrits ) as nb_inscrit
from resultats_bac rb 
group by serie 
order by nb_inscrit desc;

-- Résultats :
-- Production | 18 970
-- STMG       | 13 940
-- ST2S       | 5 633
-- STI2D      | 4 347
-- STL        | 1 109
-- STAV       | 977
-- STD2A      | 662
-- STHR       | 275
-- S2TMD      | 59

-- Analyse :
-- La série générale accueille le plus de candidats
-- avec 65 997 inscrits, soit 48,77 % des inscrits.
-- Elle est suivie des séries professionnelles Services
-- et Production.
-- STMG est la série technologique la plus représentée
-- avec 13 940 inscrits.
-- À l'inverse, S2TMD est la série la moins représentée
-- avec seulement 59 inscrits.
-- On observe donc une forte disparité dans la
-- répartition des candidats selon les séries.

-- ============================================================
-- Question 2 : Quelle série présente le meilleur taux de réussite ?
-- ============================================================

-- Requête :

select serie , ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) as taux_reussite
from resultats_bac rb 
group by serie 
order by taux_reussite desc;

-- Résultats :

-- Série      | Taux de réussite
-- S2TMD      | 100,00 %
-- STD2A      | 99,09 %
-- STAV       | 97,22 %
-- Générale   | 96,16 %
-- STHR       | 95,26 %
-- ST2S       | 90,96 %
-- STL        | 89,68 %
-- STI2D      | 88,94 %
-- STMG       | 88,41 %
-- Services   | 81,61 %
-- Production | 81,28 %

-- Analyse :

-- La série S2TMD présente le meilleur taux de réussite
-- avec 100 %, suivie de STD2A (99,09 %) et STAV (97,22 %).
-- Ces résultats doivent toutefois être nuancés en raison
-- du faible nombre d'inscrits dans ces séries.
-- La série générale présente également un taux de réussite
-- élevé (96,16 %), malgré un nombre d'inscrits nettement
-- plus important (65 997).

-- ============================================================
-- Question 3 : Quelle série présente le plus faible taux de réussite ?
-- ============================================================

-- Requête :
select serie , ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) as taux_reussite
from resultats_bac rb 
group by serie 
order by taux_reussite asc;

-- Résultats :
-- Série      | Taux de réussite
-- Production | 81,28 %
-- Services   | 81,61 %
-- STMG       | 88,41 %
-- STI2D      | 88,94 %
-- STL        | 89,68 %
-- ST2S       | 90,96 %
-- STHR       | 95,26 %
-- Générale   | 96,16 %
-- STAV       | 97,22 %
-- STD2A      | 99,09 %
-- S2TMD      | 100,00 %

-- Analyse :
-- La série Production présente le plus faible taux
-- de réussite (81,28 %), suivie de Services (81,61 %).
-- Ces deux séries appartiennent à la voie professionnelle.
-- STMG présente le plus faible taux de réussite parmi
-- les séries technologiques (88,41 %).
-- L'écart entre Production et S2TMD, qui présente
-- le meilleur taux de réussite, atteint 18,72 points.
-- Cet écart doit être nuancé en raison des différences
-- importantes d'effectifs entre les séries.


-- ============================================================
-- Question 4 : Comment évolue le nombre d'inscrits par série
-- entre 2024 et 2025 ?
-- ============================================================

-- Requête :
with annee_2024 as (
select session ,serie , SUM(rb.nb_inscrits ) as nb_inscrit_24
from resultats_bac rb 
where session = '2024'
group by session , serie
),
annee_2025 as (
select session ,serie , SUM(rb.nb_inscrits ) as nb_inscrit_25
from resultats_bac rb 
where session = '2025'
group by session , serie
),
evolution as (
select  a.serie, a.nb_inscrit_24, aa.nb_inscrit_25 ,
ROUND(100.0 * (aa.nb_inscrit_25 - a.nb_inscrit_24)/a.nb_inscrit_24,2)  as evol
from annee_2024 a
inner join annee_2025 aa
on a.serie = aa.serie
)
select serie, nb_inscrit_24, nb_inscrit_25 , evol
from evolution ;

-- Résultats :
-- Série      | Inscrits 2024 | Inscrits 2025 | Évolution
-- ST2S       | 2 975         | 2 658         | -10,66 %
-- S2TMD      | 24            | 35            | +45,83 %
-- Services   | 11 627        | 11 719        | +0,79 %
-- STMG       | 7 009         | 6 931         | -1,11 %
-- STHR       | 146           | 129           | -11,64 %
-- STAV       | 479           | 498           | +3,97 %
-- Production | 9 332         | 9 638         | +3,28 %
-- Générale   | 33 127        | 32 870        | -0,78 %
-- STD2A      | 325           | 337           | +3,69 %
-- STL        | 554           | 555           | +0,18 %
-- STI2D      | 2 236         | 2 111         | -5,59 %

-- Analyse :
-- Six séries enregistrent une augmentation du nombre
-- d'inscrits, contre cinq qui connaissent une diminution.
-- S2TMD présente la plus forte augmentation (+45,83 %).
-- Ce résultat doit toutefois être nuancé, car il ne
-- représente que 11 inscrits supplémentaires.
-- Production enregistre la plus forte augmentation
-- en nombre de candidats, avec 306 inscrits supplémentaires.
-- STHR présente la plus forte baisse en pourcentage
-- (-11,64 %), suivie de ST2S (-10,66 %).
-- ST2S enregistre la plus forte baisse en nombre
-- de candidats, avec 317 inscrits de moins.
-- La série générale reste la plus représentée malgré
-- une légère diminution de ses effectifs (-0,78 %).


-- ============================================================
-- Question 5 : Quelle série présente le plus fort taux d'absentéisme ?
-- ============================================================

-- Requête :
select serie , ROUND(100.0 * SUM(nb_inscrits - nb_presents)/SUM(rb.nb_inscrits), 2) AS taux_absenteisme
from resultats_bac rb 
group by serie 
order by taux_absenteisme desc;

-- Résultats :
-- Série      | Taux d'absentéisme
-- Services   | 0,99 %
-- ST2S       | 0,83 %
-- Production | 0,76 %
-- STMG       | 0,76 %
-- STAV       | 0,61 %
-- STI2D      | 0,39 %
-- Générale   | 0,37 %
-- STHR       | 0,36 %
-- STL        | 0,36 %
-- STD2A      | 0,15 %
-- S2TMD      | 0,00 %

-- Analyse :
-- La série Services présente le plus fort taux
-- d'absentéisme (0,99 %), suivie de ST2S (0,83 %).
-- Les séries Production et STMG présentent le même
-- taux d'absentéisme après arrondi (0,76 %).
-- La série S2TMD ne présente aucun absentéisme,
-- mais ce résultat doit être nuancé en raison
-- de son faible nombre d'inscrits (59).
-- Globalement, l'absentéisme reste faible dans
-- l'ensemble des séries, avec des taux inférieurs à 1 %.

-- ============================================================
-- Question 6 : Quelles sont les différences de réussite entre
-- les filles et les garçons au sein d'une même série ?
-- ============================================================

-- Requête :
WITH taux_filles AS (
    SELECT serie,
        ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) AS taux_filles
    FROM resultats_bac rb
    WHERE sexe = 'Féminin'
    GROUP BY serie
),
taux_garcons AS (
    SELECT serie,
        ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) AS taux_garcons
    FROM resultats_bac rb
    WHERE sexe = 'Masculin'
    GROUP BY serie
),
ecart AS (
    SELECT tf.serie, tf.taux_filles, tg.taux_garcons,
        ABS(tf.taux_filles - tg.taux_garcons) AS ecart
    FROM taux_filles tf
    INNER JOIN taux_garcons tg
    ON tf.serie = tg.serie
)
SELECT serie, taux_filles, taux_garcons, ecart
FROM ecart
ORDER BY ecart DESC;

-- Résultats :
-- Série      | Taux filles | Taux garçons | Écart (points)
-- Services   | 84,15 %     | 77,05 %      | 7,10
-- Production | 85,96 %     | 80,46 %      | 5,50
-- STMG       | 90,30 %     | 86,39 %      | 3,91
-- STHR       | 93,33 %     | 97,12 %      | 3,79
-- ST2S       | 91,68 %     | 87,94 %      | 3,74
-- STI2D      | 86,27 %     | 89,18 %      | 2,91
-- STL        | 90,49 %     | 88,69 %      | 1,80
-- Générale   | 96,75 %     | 95,44 %      | 1,31
-- STAV       | 97,65 %     | 96,88 %      | 0,77
-- STD2A      | 99,03 %     | 99,32 %      | 0,29
-- S2TMD      | 100,00 %    | 100,00 %     | 0,00

-- Analyse :
-- La série Services présente le plus grand écart
-- de réussite entre les filles et les garçons (7,10 points),
-- suivie de Production (5,50 points).
-- Les filles obtiennent de meilleurs résultats dans
-- sept séries sur onze.
-- Les garçons réussissent davantage dans les séries
-- STHR, STI2D et STD2A.
-- La série S2TMD ne présente aucun écart de réussite.
-- Les écarts les plus importants sont observés
-- dans les séries de la voie professionnelle.

-- ============================================================
-- Question 7 : Les séries les plus représentées sont-elles
-- celles qui présentent les meilleurs taux de réussite ?
-- ============================================================

-- Requête :
SELECT serie,
    SUM(nb_inscrits) AS nb_inscrits,
    ROUND(100.0 * SUM(nb_admis_totaux)/SUM(nb_presents), 2) AS taux_reussite
FROM resultats_bac rb
GROUP BY serie
ORDER BY nb_inscrits DESC;

-- Résultats :
-- Série      | Nombre d'inscrits | Taux de réussite
-- Générale   | 65 997            | 96,16 %
-- Services   | 23 346            | 81,61 %
-- Production | 18 970            | 81,28 %
-- STMG       | 13 940            | 88,41 %
-- ST2S       | 5 633             | 90,96 %
-- STI2D      | 4 347             | 88,94 %
-- STL        | 1 109             | 89,68 %
-- STAV       | 977               | 97,22 %
-- STD2A      | 662               | 99,09 %
-- STHR       | 275               | 95,26 %
-- S2TMD      | 59                | 100,00 %

-- Analyse :
-- Les séries les plus représentées ne sont pas
-- nécessairement celles qui réussissent le mieux.
-- La série générale combine un nombre important
-- d'inscrits et un taux de réussite élevé (96,16 %).
-- À l'inverse, Services et Production accueillent
-- beaucoup de candidats mais présentent les taux
-- de réussite les plus faibles.
-- Les séries S2TMD, STD2A et STAV présentent les
-- meilleurs taux de réussite malgré leurs faibles effectifs.
-- Le nombre d'inscrits ne suffit donc pas à expliquer
-- les différences de réussite entre les séries.

-- ============================================================
-- CONCLUSION GÉNÉRALE DE L'AXE 6
-- ============================================================
-- ============================================================
-- CONCLUSION GÉNÉRALE DE L'AXE 6
-- ============================================================

-- La série générale est la plus représentée avec
-- 65 997 inscrits et un taux de réussite élevé de 96,16 %.
--
-- S2TMD présente le meilleur taux de réussite (100 %),
-- tandis que Production présente le plus faible (81,28 %).
--
-- Entre 2024 et 2025, six séries enregistrent une hausse
-- de leurs effectifs et cinq enregistrent une baisse.
-- S2TMD présente la plus forte hausse en pourcentage
-- (+45,83 %) et STHR la plus forte baisse (-11,64 %).
--
-- L'absentéisme reste faible dans toutes les séries,
-- avec des taux inférieurs à 1 %.
--
-- Les filles réussissent mieux dans sept séries sur onze.
-- La série Services présente le plus grand écart de
-- réussite entre les filles et les garçons (7,10 points).
--
-- Les séries les plus représentées ne sont pas
-- systématiquement celles qui réussissent le mieux.
--
-- Les résultats doivent être interprétés en tenant
-- compte des différences d'effectifs entre les séries,
-- notamment pour celles qui accueillent peu de candidats.