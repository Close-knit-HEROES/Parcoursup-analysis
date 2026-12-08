# import des packages
import sys
from pathlib import Path

# Permet de trouver affichage.py et snowflake_client.py même s'ils sont à la racine du projet
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv
load_dotenv(override=True)

from affichage import afficher_resultats
from snowflake_client import SnowflakeClient

# connexion centralisée
client = SnowflakeClient()

# ==============================================================================
# ANALYSE COMPARATIVE DES ACADÉMIES DE LILLE ET D'AMIENS
# Période : 2024-2025 | Table : resultats_bac (source : analyse_academie_bac.sql)
# ==============================================================================

# ------------------------------------------------------------------------------
# QUESTION 1 : Quelle académie compte le plus de candidats ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Additionne les inscrits de chaque académie sur les deux sessions.
acad_q1_inscrits = """
SELECT
    libelle_academie,
    SUM(nb_inscrits) AS total_inscrits
FROM resultats_bac rb
GROUP BY libelle_academie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Amiens : 42 478 inscrits.
# Lille : 92 837 inscrits.
#
# Interprétation :
# L'académie de Lille compte 50 359 candidats de plus
# que celle d'Amiens, soit environ 2,19 fois plus de
# candidats sur les deux années étudiées.

# ------------------------------------------------------------------------------
# QUESTION 2 : Quelle académie a le meilleur taux de réussite ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite (admis / présents) de chaque académie.
acad_q2_reussite = """
SELECT
    libelle_academie,
    ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_reussite
FROM resultats_bac
GROUP BY libelle_academie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Amiens : 89,34 %.
# Lille : 90,74 %.
#
# Interprétation :
# L'académie de Lille présente le meilleur taux de réussite,
# avec un écart de 1,40 point de pourcentage par rapport
# à l'académie d'Amiens.

# ------------------------------------------------------------------------------
# QUESTION 3 : Quelle académie a le plus fort taux d'échec ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux d'échec (refusés / présents) de chaque académie.
acad_q3_echec = """
SELECT
    libelle_academie,
    ROUND(100.0 * SUM(nb_refuses_totaux) / SUM(nb_presents), 2) AS taux_echec
FROM resultats_bac rb
GROUP BY libelle_academie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Amiens : 10,66 %.
# Lille : 9,26 %.
#
# Interprétation :
# L'académie d'Amiens présente un taux d'échec plus élevé
# que celle de Lille, avec un écart de 1,40 point
# de pourcentage.

# ------------------------------------------------------------------------------
# QUESTION 4 : Quelle académie a le plus fort taux d'absentéisme ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le nombre d'absents et le taux d'absentéisme (absents / inscrits) de
# chaque académie.
acad_q4_absenteisme = """
SELECT
    libelle_academie,
    SUM(nb_inscrits - nb_presents) AS absent,
    ROUND(100.0 * SUM(nb_inscrits - nb_presents) / SUM(rb.nb_inscrits), 2) AS taux_absenteisme
FROM resultats_bac rb
GROUP BY libelle_academie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Amiens : 268 absents, soit 0,63 %.
# Lille : 536 absents, soit 0,58 %.
#
# Interprétation :
# Bien que Lille compte deux fois plus de candidats absents
# qu'Amiens, son taux d'absentéisme est légèrement inférieur.
# Amiens présente donc le taux d'absentéisme le plus élevé,
# avec un écart de 0,05 point de pourcentage.

# ------------------------------------------------------------------------------
# QUESTION 5 : Comment évoluent les écarts entre les deux académies de 2024 à 2025 ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule par académie et par session le nombre d'inscrits, le taux de
# réussite et le taux d'absentéisme, pour comparer 2024 et 2025.
acad_q5_evolution_ecarts = """
SELECT
    libelle_academie,
    session,
    SUM(nb_inscrits) AS nb_total_inscrits,
    ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_reussite,
    ROUND(100.0 * SUM(nb_inscrits - nb_presents) / SUM(rb.nb_inscrits), 2) AS taux_absenteisme
FROM resultats_bac rb
GROUP BY session, libelle_academie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Académie | Année | Inscrits | Réussite | Absentéisme
# Lille    | 2025  | 46 227   | 90,91 %  | 0,55 %
# Amiens   | 2025  | 21 254   | 89,50 %  | 0,68 %
# Lille    | 2024  | 46 610   | 90,56 %  | 0,60 %
# Amiens   | 2024  | 21 224   | 89,19 %  | 0,58 %
#
# INTERPRÉTATION : Évolution du nombre de candidats
# Lille : 2024 = 46 610 inscrits ; 2025 = 46 227 inscrits ; Évolution : -0,82 %.
# Amiens : 2024 = 21 224 inscrits ; 2025 = 21 254 inscrits ; Évolution : +0,14 %.
# Lille connaît une légère diminution du nombre d'inscrits, tandis que le nombre
# d'inscrits à Amiens reste relativement stable.
#
# INTERPRÉTATION : Évolution du taux de réussite
# Lille : 2024 = 90,56 % ; 2025 = 90,91 % ; Progression : +0,35 point.
# Amiens : 2024 = 89,19 % ; 2025 = 89,50 % ; Progression : +0,31 point.
# Les deux académies connaissent une amélioration de leur taux de réussite entre 2024
# et 2025. Cependant, Lille progresse légèrement plus rapidement. L'écart entre les deux
# académies passe de 1,37 point en 2024 à 1,41 point en 2025 (+0,04 point).
#
# INTERPRÉTATION : Évolution du taux d'absentéisme
# Lille : 2024 = 0,60 % ; 2025 = 0,55 % ; Évolution : -0,05 point.
# Amiens : 2024 = 0,58 % ; 2025 = 0,68 % ; Évolution : +0,10 point.
# Le taux d'absentéisme diminue à Lille, tandis qu'il augmente à Amiens.
# En 2024, Lille présente un taux d'absentéisme légèrement supérieur à celui d'Amiens.
# En 2025, la tendance s'inverse : Amiens présente un taux d'absentéisme supérieur
# à celui de Lille de 0,13 point.

# ------------------------------------------------------------------------------
# QUESTION 6 : Comment se répartissent les candidats par voie du baccalauréat ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le nombre d'inscrits par voie et par académie, puis la part de
# chaque voie dans le total de l'académie (CTE successives).
acad_q6_repartition_voies = """
WITH inscrit_par_voie AS (
    SELECT
        voie,
        libelle_academie,
        SUM(nb_inscrits) AS nb_inscrit_voie
    FROM resultats_bac
    GROUP BY voie, libelle_academie
),
inscrit_par_academie AS (
    SELECT
        libelle_academie,
        SUM(nb_inscrit_voie) AS total_inscrits_academie
    FROM inscrit_par_voie
    GROUP BY libelle_academie
),
calcul AS (
    SELECT
        iv.voie,
        ia.libelle_academie,
        iv.nb_inscrit_voie,
        ROUND(100.0 * nb_inscrit_voie / total_inscrits_academie, 2) AS pct_par_academie
    FROM inscrit_par_academie ia
    INNER JOIN inscrit_par_voie iv
        ON ia.libelle_academie = iv.libelle_academie
)
SELECT
    voie,
    libelle_academie,
    nb_inscrit_voie,
    pct_par_academie
FROM calcul;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Voie          | Académie | Inscrits | Pourcentage
# Général       | Lille    | 45 815   | 49,35 %
# Général       | Amiens   | 20 182   | 47,51 %
# Technologique | Lille    | 18 156   | 19,56 %
# Technologique | Amiens   |  8 846   | 20,82 %
# Professionnel | Lille    | 28 866   | 31,09 %
# Professionnel | Amiens   | 13 450   | 31,66 %
#
# Interprétation :
# Les deux académies présentent une répartition similaire des candidats selon les voies
# du baccalauréat. La voie générale est la plus représentée dans les deux académies,
# suivie de la voie professionnelle, puis de la voie technologique.
# Lille présente une proportion de candidats en voie générale supérieure à celle
# d'Amiens de 1,84 point. Amiens présente une proportion légèrement plus élevée de
# candidats en voie technologique (+1,26 point) et professionnelle (+0,57 point).
# Globalement, les différences de répartition entre les deux académies restent faibles.

# ------------------------------------------------------------------------------
# QUESTION 7 : Les deux académies rencontrent-elles les mêmes difficultés selon les voies du baccalauréat ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule, par académie et par voie, le taux de réussite, le taux d'échec et
# le taux d'absentéisme.
acad_q7_difficultes_voies = """
SELECT
    libelle_academie,
    voie,
    ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_reussite,
    ROUND(100.0 * SUM(nb_refuses_totaux) / SUM(nb_presents), 2) AS taux_echec,
    ROUND(100.0 * SUM(nb_inscrits - nb_presents) / SUM(rb.nb_inscrits), 2) AS taux_absenteisme
FROM resultats_bac rb
GROUP BY libelle_academie, rb.voie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Académie | Voie          | Réussite | Échec   | Absentéisme
# Lille    | Général       | 96,53 %  | 3,47 %  | 0,36 %
# Amiens   | Général       | 95,32 %  | 4,68 %  | 0,41 %
# Lille    | Technologique | 90,54 %  | 9,46 %  | 0,69 %
# Amiens   | Technologique | 88,13 %  | 11,87 % | 0,64 %
# Lille    | Professionnel | 81,62 %  | 18,38 % | 0,85 %
# Amiens   | Professionnel | 81,12 %  | 18,88 % | 0,96 %
#
# INTERPRÉTATION : Taux de réussite et d'échec
# La voie générale présente les meilleurs taux de réussite dans les deux académies,
# suivie de la voie technologique puis de la voie professionnelle.
# La voie professionnelle présente les taux d'échec les plus élevés (18,38 % à Lille
# et 18,88 % à Amiens). Lille présente de meilleurs taux de réussite dans chacune des
# trois voies. La voie technologique présente le plus grand écart entre les deux
# académies (2,41 points), et la voie professionnelle le plus faible (0,50 point).
#
# INTERPRÉTATION : Taux d'absentéisme
# La voie professionnelle présente le taux d'absentéisme le plus élevé dans les deux
# académies, et la voie générale le plus faible. Amiens présente un taux d'absentéisme
# plus élevé dans les voies générale et professionnelle, tandis que Lille est
# légèrement supérieure dans la voie technologique (+0,05 point).
#
# CONCLUSION :
# Les deux académies rencontrent globalement les mêmes difficultés selon les voies du
# baccalauréat : la voie professionnelle concentre les taux d'échec et d'absentéisme
# les plus élevés. Malgré ces similitudes, Lille obtient de meilleurs taux de réussite
# dans les trois voies (plus grand écart en technologique). Les données permettent
# d'identifier ces différences, mais ne permettent pas d'en déterminer les causes.


# ==============================================================================
# BAC - AXE 5 : ANALYSE SELON LA VOIE DU BACCALAURÉAT
# Objectif : Comparer les trois voies (générale, technologique et professionnelle)
# dans les académies de Lille et d'Amiens pour les sessions 2024 et 2025.
# ==============================================================================

# ------------------------------------------------------------------------------
# 1. Quelle voie accueille le plus de candidats ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Additionne les inscrits par voie (générale, technologique, professionnelle).
axe5_q1_inscrits_voie = """
SELECT
    voie,
    SUM(nb_inscrits) AS total_inscrits
FROM resultats_bac
GROUP BY voie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Général : 65 997 | Professionnel : 42 316 | Technologique : 27 002 | Total : 135 315
#
# Analyse :
# La voie générale accueille le plus de candidats avec 65 997 inscrits, soit près de
# la moitié des candidats. Elle est suivie de la voie professionnelle avec 42 316
# inscrits, puis de la voie technologique avec 27 002 inscrits.

# ------------------------------------------------------------------------------
# 2. Quelle voie présente le meilleur taux de réussite ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite par voie.
axe5_q2_reussite_voie = """
SELECT
    voie,
    ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_reussite
FROM resultats_bac rb
GROUP BY voie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Général : 96,16 % | Technologique : 89,75 % | Professionnel : 81,46 %
#
# Analyse :
# La voie générale présente le meilleur taux de réussite avec 96,16 %, suivie de la
# voie technologique avec 89,75 %, puis de la voie professionnelle avec 81,46 %.
# L'écart entre la voie générale et la voie professionnelle est de 14,70 points.
# La voie professionnelle présente donc davantage de difficultés en matière de réussite.

# ------------------------------------------------------------------------------
# 3. Quelle voie présente le plus fort taux d'échec ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux d'échec par voie.
axe5_q3_echec_voie = """
SELECT
    voie,
    ROUND(100.0 * SUM(nb_refuses_totaux) / SUM(nb_presents), 2) AS taux_echec
FROM resultats_bac rb
GROUP BY voie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Professionnel : 18,54 % | Technologique : 10,25 % | Général : 3,84 %
#
# Analyse :
# La voie professionnelle présente le taux d'échec le plus élevé avec 18,54 %, suivie
# de la voie technologique (10,25 %) et de la voie générale (3,84 %). Le taux d'échec
# de la voie professionnelle est environ 4,8 fois supérieur à celui de la voie générale.

# ------------------------------------------------------------------------------
# 4. Comment évolue le nombre de candidats dans les trois voies entre 2024 et 2025 ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule les inscrits par voie en 2024, puis en 2025 (deux CTE jointes), et
# l'évolution en %.
axe5_q4_evolution_voie = """
WITH nb_inscrit_24 AS (
    SELECT
        voie,
        SUM(nb_inscrits) AS nb_inscrits_24
    FROM resultats_bac rb
    WHERE session = '2024'
    GROUP BY voie
),
nb_inscrit_25 AS (
    SELECT
        voie,
        SUM(nb_inscrits) AS nb_inscrits_25
    FROM resultats_bac rb
    WHERE session = '2025'
    GROUP BY voie
),
evolution AS (
    SELECT
        nb.voie,
        nb.nb_inscrits_24,
        ni.nb_inscrits_25,
        ROUND(100.0 * (nb_inscrits_25 - nb_inscrits_24) / nb_inscrits_24, 2) AS evol
    FROM nb_inscrit_24 nb
    INNER JOIN nb_inscrit_25 ni
        ON nb.voie = ni.voie
)
SELECT
    voie,
    nb_inscrits_24,
    nb_inscrits_25,
    evol
FROM evolution;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Technologique : 13 748 -> 13 254 (-3,59 %)
# Général       : 33 127 -> 32 870 (-0,78 %)
# Professionnel : 20 959 -> 21 357 (+1,90 %)
#
# Entre 2024 et 2025, la voie technologique enregistre la plus forte baisse du nombre
# de candidats (-3,59 %), avec 494 inscrits de moins. La voie générale connaît une légère
# diminution (-0,78 %). La voie professionnelle est la seule à enregistrer une
# augmentation (+1,90 %), avec 398 inscrits supplémentaires. Malgré cette évolution,
# la voie générale reste celle qui accueille le plus de candidats.

# ------------------------------------------------------------------------------
# 5. Quelle voie présente le plus grand écart de réussite entre les deux académies ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite de chaque voie à Lille puis à Amiens (deux CTE
# jointes) et la valeur absolue de l'écart entre les deux académies.
axe5_q5_ecart_academies_voie = """
WITH taux_reussite_lille AS (
    SELECT
        voie,
        libelle_academie,
        ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_lille
    FROM resultats_bac rb
    WHERE rb.libelle_academie = 'Lille'
    GROUP BY voie, libelle_academie
),
taux_reussite_amiens AS (
    SELECT
        voie,
        libelle_academie,
        ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_amiens
    FROM resultats_bac rb
    WHERE rb.libelle_academie = 'Amiens'
    GROUP BY voie, libelle_academie
),
ecart AS (
    SELECT
        ta.voie,
        tl.libelle_academie,
        ta.taux_amiens,
        tl.taux_lille,
        ABS(ta.taux_amiens - tl.taux_lille) AS ecart
    FROM taux_reussite_amiens ta
    INNER JOIN taux_reussite_lille tl
        ON ta.voie = tl.voie
)
SELECT
    voie,
    libelle_academie,
    taux_amiens,
    taux_lille,
    ecart
FROM ecart;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Technologique : Amiens 88,13 % | Lille 90,54 % | Écart : 2,41 points
# Général       : Amiens 95,32 % | Lille 96,53 % | Écart : 1,21 point
# Professionnel : Amiens 81,12 % | Lille 81,62 % | Écart : 0,50 point
#
# Analyse :
# La voie technologique présente le plus grand écart de réussite entre les deux
# académies (2,41 points), suivie de la voie générale (1,21 point) et de la voie
# professionnelle (0,50 point). Lille obtient un meilleur taux de réussite dans les
# trois voies du baccalauréat.

# ------------------------------------------------------------------------------
# 6. Quelle voie présente le plus grand écart de réussite entre les filles et les garçons ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite des filles puis des garçons par voie (deux CTE
# jointes) et la valeur absolue de l'écart.
axe5_q6_ecart_sexe_voie = """
WITH taux_filles AS (
    SELECT
        sexe,
        voie,
        ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_filles
    FROM resultats_bac rb
    WHERE sexe = 'Féminin'
    GROUP BY voie, sexe
),
taux_garcons AS (
    SELECT
        sexe,
        voie,
        ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_garcons
    FROM resultats_bac rb
    WHERE sexe = 'Masculin'
    GROUP BY voie, sexe
),
ecart AS (
    SELECT
        tg.voie,
        tf.sexe,
        tf.taux_filles,
        tg.taux_garcons,
        ABS(tf.taux_filles - tg.taux_garcons) AS ecart
    FROM taux_filles tf
    INNER JOIN taux_garcons tg
        ON tf.voie = tg.voie
)
SELECT
    voie,
    taux_filles,
    taux_garcons,
    ecart
FROM ecart;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Technologique : Filles 91,27 % | Garçons 88,17 % | Écart : 3,10 points
# Général       : Filles 96,75 % | Garçons 95,44 % | Écart : 1,31 point
# Professionnel : Filles 84,44 % | Garçons 79,30 % | Écart : 5,14 points
#
# Analyse :
# La voie professionnelle présente le plus grand écart de réussite entre les filles et
# les garçons (5,14 points), suivie de la voie technologique (3,10 points) et de la
# voie générale (1,31 point). Les filles obtiennent un meilleur taux de réussite dans
# les trois voies du baccalauréat.
#
# CONCLUSION GÉNÉRALE DE L'AXE 5 :
# La voie générale accueille le plus de candidats et présente le meilleur taux de
# réussite (96,16 %). La voie professionnelle présente le taux d'échec le plus élevé
# (18,54 %), mais elle est la seule voie dont le nombre d'inscrits augmente entre 2024
# et 2025. La voie technologique présente le plus grand écart de réussite entre Lille
# et Amiens, et la voie professionnelle le plus grand écart entre filles et garçons.


# ==============================================================================
# AXE 6 : ANALYSE SELON LES SÉRIES DU BACCALAURÉAT
# ==============================================================================

# ------------------------------------------------------------------------------
# Question 1 : Quelles séries attirent le plus de candidats ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Additionne les inscrits par série, de la plus à la moins représentée.
axe6_q1_inscrits_serie = """
SELECT
    serie,
    SUM(rb.nb_inscrits) AS nb_inscrit
FROM resultats_bac rb
GROUP BY serie
ORDER BY nb_inscrit DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Générale (65 997), Services (23 346), Production (18 970), STMG (13 940), ST2S (5 633),
# STI2D (4 347), STL (1 109), STAV (977), STD2A (662), STHR (275), S2TMD (59).
#
# Analyse :
# La série générale accueille le plus de candidats avec 65 997 inscrits, soit 48,77 %
# des inscrits. Elle est suivie des séries professionnelles Services et Production.
# STMG est la série technologique la plus représentée (13 940 inscrits) et S2TMD la
# moins représentée (59 inscrits). On observe une forte disparité entre séries.

# ------------------------------------------------------------------------------
# Question 2 : Quelle série présente le meilleur taux de réussite ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite par série, du plus élevé au plus faible.
axe6_q2_meilleure_reussite_serie = """
SELECT
    serie,
    ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_reussite
FROM resultats_bac rb
GROUP BY serie
ORDER BY taux_reussite DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# S2TMD (100,00 %), STD2A (99,09 %), STAV (97,22 %), Générale (96,16 %), STHR (95,26 %),
# ST2S (90,96 %), STL (89,68 %), STI2D (88,94 %), STMG (88,41 %), Services (81,61 %),
# Production (81,28 %).
#
# Analyse :
# La série S2TMD présente le meilleur taux de réussite avec 100 %, suivie de STD2A
# (99,09 %) et STAV (97,22 %). Ces résultats doivent toutefois être nuancés en raison
# du faible nombre d'inscrits dans ces séries. La série générale présente également un
# taux de réussite élevé (96,16 %), malgré un nombre d'inscrits bien plus important (65 997).

# ------------------------------------------------------------------------------
# Question 3 : Quelle série présente le plus faible taux de réussite ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite par série, du plus faible au plus élevé.
axe6_q3_plus_faible_reussite_serie = """
SELECT
    serie,
    ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_reussite
FROM resultats_bac rb
GROUP BY serie
ORDER BY taux_reussite ASC;
"""
# RÉSULTAT ET EXPLICATION :
# Analyse :
# La série Production présente le plus faible taux de réussite (81,28 %), suivie de
# Services (81,61 %), toutes deux de la voie professionnelle. STMG présente le plus
# faible taux parmi les séries technologiques (88,41 %). L'écart entre Production et
# S2TMD atteint 18,72 points (à nuancer selon les effectifs).

# ------------------------------------------------------------------------------
# Question 4 : Comment évolue le nombre d'inscrits par série entre 2024 et 2025 ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule les inscrits par série en 2024, puis en 2025 (deux CTE jointes), et
# l'évolution en %.
axe6_q4_evolution_inscrits_serie = """
WITH annee_2024 AS (
    SELECT
        session,
        serie,
        SUM(rb.nb_inscrits) AS nb_inscrit_24
    FROM resultats_bac rb
    WHERE session = '2024'
    GROUP BY session, serie
),
annee_2025 AS (
    SELECT
        session,
        serie,
        SUM(rb.nb_inscrits) AS nb_inscrit_25
    FROM resultats_bac rb
    WHERE session = '2025'
    GROUP BY session, serie
),
evolution AS (
    SELECT
        a.serie,
        a.nb_inscrit_24,
        aa.nb_inscrit_25,
        ROUND(100.0 * (aa.nb_inscrit_25 - a.nb_inscrit_24) / a.nb_inscrit_24, 2) AS evol
    FROM annee_2024 a
    INNER JOIN annee_2025 aa
        ON a.serie = aa.serie
)
SELECT
    serie,
    nb_inscrit_24,
    nb_inscrit_25,
    evol
FROM evolution;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# ST2S (-10,66 %), S2TMD (+45,83 %), Services (+0,79 %), STMG (-1,11 %), STHR (-11,64 %),
# STAV (+3,97 %), Production (+3,28 %), Générale (-0,78 %), STD2A (+3,69 %), STL (+0,18 %),
# STI2D (-5,59 %).
#
# Analyse :
# Six séries enregistrent une augmentation du nombre d'inscrits, contre cinq en baisse.
# S2TMD présente la plus forte hausse en % (+45,83 %, soit +11 inscrits) et Production
# la plus forte hausse en volume (+306 inscrits). STHR présente la plus forte baisse en %
# (-11,64 %) et ST2S en volume (-317 inscrits). La série générale reste dominante (-0,78 %).

# ------------------------------------------------------------------------------
# Question 5 : Quelle série présente le plus fort taux d'absentéisme ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux d'absentéisme par série, du plus élevé au plus faible.
axe6_q5_absenteisme_serie = """
SELECT
    serie,
    ROUND(100.0 * SUM(nb_inscrits - nb_presents) / SUM(rb.nb_inscrits), 2) AS taux_absenteisme
FROM resultats_bac rb
GROUP BY serie
ORDER BY taux_absenteisme DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Services (0,99 %), ST2S (0,83 %), Production (0,76 %), STMG (0,76 %), STAV (0,61 %),
# STI2D (0,39 %), Générale (0,37 %), STHR (0,36 %), STL (0,36 %), STD2A (0,15 %), S2TMD (0,00 %).
#
# Analyse :
# La série Services présente le plus fort taux d'absentéisme (0,99 %), suivie de ST2S
# (0,83 %). Production et STMG affichent 0,76 %. S2TMD n'a aucun absent (à nuancer sur
# 59 inscrits). Globalement, l'absentéisme reste faible (< 1 % dans toutes les séries).

# ------------------------------------------------------------------------------
# Question 6 : Quelles sont les différences de réussite entre filles et garçons par série ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite des filles puis des garçons par série (deux CTE
# jointes) et la valeur absolue de l'écart, triée par écart décroissant.
axe6_q6_ecart_sexe_serie = """
WITH taux_filles AS (
    SELECT
        serie,
        ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_filles
    FROM resultats_bac rb
    WHERE sexe = 'Féminin'
    GROUP BY serie
),
taux_garcons AS (
    SELECT
        serie,
        ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_garcons
    FROM resultats_bac rb
    WHERE sexe = 'Masculin'
    GROUP BY serie
),
ecart AS (
    SELECT
        tf.serie,
        tf.taux_filles,
        tg.taux_garcons,
        ABS(tf.taux_filles - tg.taux_garcons) AS ecart
    FROM taux_filles tf
    INNER JOIN taux_garcons tg
        ON tf.serie = tg.serie
)
SELECT
    serie,
    taux_filles,
    taux_garcons,
    ecart
FROM ecart
ORDER BY ecart DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats :
# Services (84,15 % vs 77,05 % ; écart 7,10), Production (85,96 % vs 80,46 % ; 5,50),
# STMG (3,91), STHR (3,79), ST2S (3,74), STI2D (2,91), STL (1,80), Générale (1,31),
# STAV (0,77), STD2A (0,29), S2TMD (0,00).
#
# Analyse :
# La série Services présente le plus grand écart de réussite entre les filles et les
# garçons (7,10 points), suivie de Production (5,50 points). Les filles réussissent mieux
# dans 7 séries sur 11 ; les garçons réussissent davantage en STHR, STI2D et STD2A.
# Aucun écart en S2TMD. Les écarts les plus importants touchent la voie professionnelle.

# ------------------------------------------------------------------------------
# Question 7 : Les séries les plus représentées ont-elles les meilleurs taux de réussite ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Met en regard le nombre d'inscrits et le taux de réussite de chaque série,
# pour voir si les séries les plus représentées sont celles qui réussissent le
# mieux.
axe6_q7_effectifs_vs_reussite_serie = """
SELECT
    serie,
    SUM(nb_inscrits) AS nb_inscrits,
    ROUND(100.0 * SUM(nb_admis_totaux) / SUM(nb_presents), 2) AS taux_reussite
FROM resultats_bac rb
GROUP BY serie
ORDER BY nb_inscrits DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Analyse :
# Les séries les plus représentées ne sont pas nécessairement celles qui réussissent le
# mieux. La série générale combine effectif élevé (65 997) et forte réussite (96,16 %),
# tandis que Services et Production ont beaucoup d'inscrits mais les taux les plus faibles.
# S2TMD, STD2A et STAV affichent les meilleurs taux malgré leurs faibles effectifs.
#
# CONCLUSION GÉNÉRALE DE L'AXE 6 :
# La série générale est la plus représentée (65 997 inscrits ; 96,16 %). S2TMD obtient
# le meilleur taux (100 %) et Production le plus faible (81,28 %). Entre 2024 et 2025,
# six séries progressent en effectif (dont S2TMD +45,83 %) et cinq reculent (dont STHR
# -11,64 %). L'absentéisme reste < 1 %. Les filles réussissent mieux dans 7 séries sur 11
# (écart max en Services : 7,10 points). Les écarts doivent s'interpréter en tenant
# compte des différences d'effectifs entre séries.


# ==============================================================================
# EXÉCUTION DES REQUÊTES
# ==============================================================================
# Les résultats sont mis en cache 1 h dans .cache_snowflake/ (voir snowflake_client.py).
# Pour forcer une lecture fraîche : client.query(sql, refresh=True).
with client:
    df_acad_q1 = client.query(acad_q1_inscrits)
    df_acad_q2 = client.query(acad_q2_reussite)
    df_acad_q3 = client.query(acad_q3_echec)
    df_acad_q4 = client.query(acad_q4_absenteisme)
    df_acad_q5 = client.query(acad_q5_evolution_ecarts)
    df_acad_q6 = client.query(acad_q6_repartition_voies)
    df_acad_q7 = client.query(acad_q7_difficultes_voies)
    df_axe5_q1 = client.query(axe5_q1_inscrits_voie)
    df_axe5_q2 = client.query(axe5_q2_reussite_voie)
    df_axe5_q3 = client.query(axe5_q3_echec_voie)
    df_axe5_q4 = client.query(axe5_q4_evolution_voie)
    df_axe5_q5 = client.query(axe5_q5_ecart_academies_voie)
    df_axe5_q6 = client.query(axe5_q6_ecart_sexe_voie)
    df_axe6_q1 = client.query(axe6_q1_inscrits_serie)
    df_axe6_q2 = client.query(axe6_q2_meilleure_reussite_serie)
    df_axe6_q3 = client.query(axe6_q3_plus_faible_reussite_serie)
    df_axe6_q4 = client.query(axe6_q4_evolution_inscrits_serie)
    df_axe6_q5 = client.query(axe6_q5_absenteisme_serie)
    df_axe6_q6 = client.query(axe6_q6_ecart_sexe_serie)
    df_axe6_q7 = client.query(axe6_q7_effectifs_vs_reussite_serie)

# ==============================================================================
# AFFICHAGE DES RÉSULTATS
# ==============================================================================
# resultats = [
#     ("Académies Q1. Nombre d'inscrits", df_acad_q1),
#     ("Académies Q2. Taux de réussite", df_acad_q2),
#     ("Académies Q3. Taux d'échec", df_acad_q3),
#     ("Académies Q4. Taux d'absentéisme", df_acad_q4),
#     ("Académies Q5. Évolution des écarts (2024 -> 2025)", df_acad_q5),
#     ("Académies Q6. Répartition par voie", df_acad_q6),
#     ("Académies Q7. Difficultés par voie et académie", df_acad_q7),
#     ("Axe 5 Q1. Inscrits par voie", df_axe5_q1),
#     ("Axe 5 Q2. Taux de réussite par voie", df_axe5_q2),
#     ("Axe 5 Q3. Taux d'échec par voie", df_axe5_q3),
#     ("Axe 5 Q4. Évolution des inscrits par voie (2024 -> 2025)", df_axe5_q4),
#     ("Axe 5 Q5. Écart de réussite entre académies par voie", df_axe5_q5),
#     ("Axe 5 Q6. Écart de réussite filles/garçons par voie", df_axe5_q6),
#     ("Axe 6 Q1. Inscrits par série", df_axe6_q1),
#     ("Axe 6 Q2. Meilleur taux de réussite par série", df_axe6_q2),
#     ("Axe 6 Q3. Plus faible taux de réussite par série", df_axe6_q3),
#     ("Axe 6 Q4. Évolution des inscrits par série (2024 -> 2025)", df_axe6_q4),
#     ("Axe 6 Q5. Taux d'absentéisme par série", df_axe6_q5),
#     ("Axe 6 Q6. Écart filles/garçons par série", df_axe6_q6),
#     ("Axe 6 Q7. Inscrits vs taux de réussite par série", df_axe6_q7),
# ]

# afficher_resultats(resultats)
