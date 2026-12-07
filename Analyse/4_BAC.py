# import des packages
import os
from dotenv import load_dotenv
import snowflake.connector
import pandas as pd

# chargement des paramètres snowflake
load_dotenv()

conn = snowflake.connector.connect(
    account="CQUEADP-IF55848",  # nom du compte snowflake
    user="4C6FEF63@GMAIL.COM",  # email lié au compte
    authenticator="PROGRAMMATIC_ACCESS_TOKEN",  # type d'authentification
    token=os.environ["SNOWFLAKE_TOKEN"],  # variable liée au token
    warehouse="PARCOURSUP",  # nom du warehouse
    database="PCS_DATA",  # nom de la base de données
    schema="STAGING",
    enable_server_session_keep_alive_auto_detection=False,
)

# ==============================================================================
# Axe 4 : Féminin vs Masculin (résultats du baccalauréat)
# Objectif : comparer la répartition et les résultats des candidats selon le
# sexe (global, par voie, par série, par spécialité, par académie) sur les
# sessions 2024 et 2025.
# ==============================================================================

# Question 1 : Quelle est la répartition des candidats selon le sexe ?
req_q1 = """
SELECT
    session,
    sexe,
    SUM(nb_inscrits) AS effectif,
    ROUND(SUM(nb_inscrits) * 100.0 / NULLIF(SUM(SUM(nb_inscrits)) OVER (PARTITION BY session), 0), 2) AS part_pourcentage
FROM resultats_bac
GROUP BY sexe, session
ORDER BY session, sexe;
"""

# Question 2 : Quel est l'écart de réussite entre les sexes ?
# (part de chaque sexe parmi les admis, à comparer à sa part parmi les inscrits)
req_q2 = """
SELECT
    session,
    sexe,
    SUM(nb_admis_totaux) AS effectif_admis,
    ROUND(SUM(nb_admis_totaux) * 100.0 / NULLIF(SUM(SUM(nb_admis_totaux)) OVER (PARTITION BY session), 0), 2) AS part_pourcentage
FROM resultats_bac
GROUP BY sexe, session
ORDER BY session, sexe;
"""

# Question 3 : L'écart est-il présent dans toutes les voies ?
req_q3 = """
SELECT
    session,
    voie,
    sexe,
    SUM(nb_inscrits) AS effectif,
    ROUND(SUM(nb_inscrits) * 100.0 / NULLIF(SUM(SUM(nb_inscrits)) OVER (PARTITION BY session, voie), 0), 2) AS part_pourcentage
FROM resultats_bac
GROUP BY voie, session, sexe
ORDER BY session, voie, sexe;
"""

# Question 4 : Quelles voies sont majoritairement féminines ou masculines ?
req_q4 = """
SELECT
    session,
    voie,
    sexe,
    SUM(nb_inscrits) AS effectif,
    ROUND(SUM(nb_inscrits) * 100.0 / NULLIF(SUM(SUM(nb_inscrits)) OVER (PARTITION BY session, voie), 0), 2) AS part_pourcentage,
    CASE
        WHEN SUM(nb_inscrits) * 100.0 / NULLIF(SUM(SUM(nb_inscrits)) OVER (PARTITION BY session, voie), 0) > 50
        THEN 'Majoritaire'
        ELSE 'Minoritaire'
    END AS statut
FROM resultats_bac
GROUP BY sexe, voie, session
ORDER BY session, voie, sexe;
"""

# Question 5 : Quelles séries ou spécialités présentent les plus grands écarts
# de représentation entre les sexes ?
# - par série
req_q5_serie = """
SELECT
    session,
    serie,
    sexe,
    SUM(nb_inscrits) AS effectif,
    ROUND(SUM(nb_inscrits) * 100.0 / NULLIF(SUM(SUM(nb_inscrits)) OVER (PARTITION BY session, serie), 0), 2) AS part_pourcentage,
    CASE
        WHEN SUM(nb_inscrits) * 100.0 / NULLIF(SUM(SUM(nb_inscrits)) OVER (PARTITION BY session, serie), 0) > 50
        THEN 'Majoritaire'
        ELSE 'Minoritaire'
    END AS statut
FROM resultats_bac
GROUP BY session, sexe, serie
ORDER BY session, serie, sexe;
"""

# - par spécialité (409 lignes)
req_q5_specialite = """
SELECT
    session,
    diplome_specialite,
    sexe,
    SUM(nb_inscrits) AS effectif,
    ROUND(SUM(nb_inscrits) * 100.0 / NULLIF(SUM(SUM(nb_inscrits)) OVER (PARTITION BY session, diplome_specialite), 0), 2) AS part_pourcentage,
    CASE
        WHEN SUM(nb_inscrits) * 100.0 / NULLIF(SUM(SUM(nb_inscrits)) OVER (PARTITION BY session, diplome_specialite), 0) > 50
        THEN 'Majoritaire'
        ELSE 'Minoritaire'
    END AS statut
FROM resultats_bac
GROUP BY sexe, session, diplome_specialite
ORDER BY session, diplome_specialite, sexe;
"""

# Question 6 : Quel sexe a le taux d'absentéisme le plus élevé ?
req_q6 = """
SELECT
    session,
    sexe,
    ROUND((SUM(nb_inscrits) - SUM(nb_presents)) * 100.0 / NULLIF(SUM(nb_inscrits), 0), 2) AS taux_absenteisme_pct
FROM resultats_bac
GROUP BY sexe, session
ORDER BY session, sexe;
"""

# Question 7 : Y a-t-il des différences selon l'académie ?
req_q7 = """
SELECT
    session,
    libelle_academie,
    sexe,
    SUM(nb_inscrits) AS effectif,
    ROUND(SUM(nb_inscrits) * 100.0 / NULLIF(SUM(SUM(nb_inscrits)) OVER (PARTITION BY session, libelle_academie), 0), 2) AS taux_par_academie_pct
FROM resultats_bac
GROUP BY libelle_academie, sexe, session
ORDER BY session, libelle_academie, sexe;
"""

# Exécution des requêtes
cur = conn.cursor()
try:
    cur.execute("USE SCHEMA PCS_DATA.STAGING")

    cur.execute(req_q1)
    df_q1 = cur.fetch_pandas_all()

    cur.execute(req_q2)
    df_q2 = cur.fetch_pandas_all()

    cur.execute(req_q3)
    df_q3 = cur.fetch_pandas_all()

    cur.execute(req_q4)
    df_q4 = cur.fetch_pandas_all()

    cur.execute(req_q5_serie)
    df_q5_serie = cur.fetch_pandas_all()

    cur.execute(req_q5_specialite)
    df_q5_specialite = cur.fetch_pandas_all()

    cur.execute(req_q6)
    df_q6 = cur.fetch_pandas_all()

    cur.execute(req_q7)
    df_q7 = cur.fetch_pandas_all()
finally:
    cur.close()
    conn.close()

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

print("=== Question 1 : Répartition des candidats selon le sexe ===")
print(df_q1.to_string(index=False))

print("\n=== Question 2 : Écart de réussite (part des admis par sexe) ===")
print(df_q2.to_string(index=False))

print("\n=== Question 3 : Répartition par sexe dans chaque voie ===")
print(df_q3.to_string(index=False))

print("\n=== Question 4 : Voies majoritairement féminines ou masculines ===")
print(df_q4.to_string(index=False))

print("\n=== Question 5a : Représentation par sexe selon la série ===")
print(df_q5_serie.to_string(index=False))

print("\n=== Question 5b : Représentation par sexe selon la spécialité ===")
print(df_q5_specialite.to_string(index=False))

print("\n=== Question 6 : Taux d'absentéisme par sexe ===")
print(df_q6.to_string(index=False))

print("\n=== Question 7 : Répartition par sexe selon l'académie ===")
print(df_q7.to_string(index=False))

# ==============================================================================
# RÉSULTATS ET RÉPONSES AUX QUESTIONS (PCS_DATA.STAGING - données agrégées)
# ==============================================================================
#
# ------------------------------------------------------------------------------
# Question 1 : Répartition des candidats selon le sexe
# ------------------------------------------------------------------------------
# - 2024 : Féminin 34 072 (50,23 %) | Masculin 33 762 (49,77 %)
# - 2025 : Féminin 33 921 (50,27 %) | Masculin 33 560 (49,73 %)
# -> Répartition quasi paritaire, avec une très légère majorité de filles.
#
# ------------------------------------------------------------------------------
# Question 2 : Écart de réussite
# ------------------------------------------------------------------------------
# - 2024 : Féminin 31 234 admis (51,39 %) | Masculin 29 542 admis (48,61 %)
# - 2025 : Féminin 31 252 admis (51,50 %) | Masculin 29 434 admis (48,50 %)
# -> Les filles représentent 50,23 % des inscrits mais 51,39 % des admis en 2024
#    (+1,16 pt), et 50,27 % des inscrits contre 51,50 % des admis en 2025
#    (+1,23 pt) : elles réussissent un peu mieux que les garçons.
#
# ------------------------------------------------------------------------------
# Question 3 : L'écart est-il présent dans toutes les voies ?
# ------------------------------------------------------------------------------
# Non : le sens de l'écart dépend de la voie.
# - Générale :        Féminin 55,19 % (2024) -> 55,09 % (2025)
# - Technologique :   Féminin 51,00 % (2024) -> 51,16 % (2025)
# - Professionnelle : Masculin 58,12 % (2024) -> 57,71 % (2025)
#
# ------------------------------------------------------------------------------
# Question 4 : Voies majoritairement féminines ou masculines
# ------------------------------------------------------------------------------
# - Générale et Technologique : majoritairement féminines (2024 et 2025).
#   (Technologique : 51,00 % de filles en 2024, 51,16 % en 2025.)
# - Professionnelle : majoritairement masculine (2024 et 2025).
# -> Le statut des voies est identique entre les deux sessions.
#
# ------------------------------------------------------------------------------
# Question 5 : Séries et spécialités avec les plus grands écarts de représentation
# ------------------------------------------------------------------------------
# Séries les plus déséquilibrées (part du sexe majoritaire) :
# - STI2D      : Masculin 91,32 % (2024) -> 92,04 % (2025)
# - Production : Masculin 85,42 % (2024) -> 84,66 % (2025)
# - ST2S       : Féminin  79,56 % (2024) -> 81,87 % (2025)
# - STD2A      : Féminin  79,08 % (2024) -> 76,56 % (2025)
# - Services   : Féminin  63,79 % (2024) -> 64,45 % (2025)
# Séries proches de la parité :
# - STMG       : Féminin  51,18 % (2024) -> 51,59 % (2025)
# - STHR       : Masculin 53,42 % (2024) -> Féminin 51,94 % (2025) (bascule)
# - STL        : Féminin  57,76 % (2024) -> 52,61 % (2025)
# - STAV       : Masculin 56,37 % (2024) -> 55,62 % (2025)
# - Générale   : Féminin  55,19 % (2024) -> 55,09 % (2025)
# - S2TMD      : très faibles effectifs (24 en 2024, 35 en 2025), donc peu
#                interprétable.
# -> Les écarts les plus forts opposent des séries industrielles et de
#    production (très masculines) à des séries sanitaires, sociales et
#    artistiques (très féminines).
# Spécialités : 409 lignes, à consulter dans df_q5_specialite.
#
# ------------------------------------------------------------------------------
# Question 6 : Quel sexe a le taux d'absentéisme le plus élevé ?
# ------------------------------------------------------------------------------
# - 2024 : Masculin 0,61 % | Féminin 0,58 %
# - 2025 : Masculin 0,63 % | Féminin 0,56 %
# -> Les garçons sont un peu plus absents que les filles, et l'écart se creuse
#    en 2025 (0,07 pt).
#
# ------------------------------------------------------------------------------
# Question 7 : Différences selon l'académie
# ------------------------------------------------------------------------------
# - Amiens : Féminin 50,75 % (2024) -> 51,10 % (2025)
# - Lille  : Féminin 49,99 % (2024) -> 49,88 % (2025)
# -> Amiens compte une majorité de filles qui s'accentue, tandis que Lille
#    reste très proche de la parité (légère majorité masculine).
