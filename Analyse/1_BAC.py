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
# Axe 1 : Questions d'exploration (résultats du baccalauréat)
# Objectif : décrire les résultats du baccalauréat des sessions 2024 et 2025
# (inscrits, présents, admis, refusés) ainsi que les taux de réussite, d'échec
# et d'absentéisme.
# ==============================================================================

# Question 1 : Combien de candidats inscrits, présentés, admis et refusés ?
req_q1 = """
SELECT
    session,
    SUM(nb_inscrits)       AS nb_inscrits,
    SUM(nb_presents)       AS nb_presents,
    SUM(nb_admis_totaux)   AS nb_admis,
    SUM(nb_refuses_totaux) AS nb_refuses
FROM resultats_bac
WHERE session IN (2024, 2025)
GROUP BY session
ORDER BY session;
"""

# Question 2 : Quel est le taux de réussite ?
# (par rapport aux inscrits, ce qui donne aussi la part des admis parmi les
# inscrits, et par rapport aux présents)
req_q2 = """
SELECT
    session,
    ROUND(SUM(nb_admis_totaux) * 100.0 / NULLIF(SUM(nb_inscrits), 0), 2) AS taux_reussite_inscrits_pct,
    ROUND(SUM(nb_admis_totaux) * 100.0 / NULLIF(SUM(nb_presents), 0), 2) AS taux_reussite_presents_pct
FROM resultats_bac
WHERE session IN (2024, 2025)
GROUP BY session
ORDER BY session;
"""

# Question 3 : Quel est le taux d'échec ?
# (par rapport aux inscrits et par rapport aux présents)
req_q3 = """
SELECT
    session,
    ROUND(SUM(nb_refuses_totaux) * 100.0 / NULLIF(SUM(nb_inscrits), 0), 2) AS taux_echec_inscrits_pct,
    ROUND(SUM(nb_refuses_totaux) * 100.0 / NULLIF(SUM(nb_presents), 0), 2) AS taux_echec_presents_pct
FROM resultats_bac
WHERE session IN (2024, 2025)
GROUP BY session
ORDER BY session;
"""

# Question 4 : Quel est le taux d'absentéisme ?
req_q4 = """
SELECT
    session,
    SUM(nb_inscrits) - SUM(nb_presents) AS nb_absents,
    ROUND((SUM(nb_inscrits) - SUM(nb_presents)) * 100.0 / NULLIF(SUM(nb_inscrits), 0), 2) AS taux_absenteisme_pct
FROM resultats_bac
WHERE session IN (2024, 2025)
GROUP BY session
ORDER BY session;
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
finally:
    cur.close()
    conn.close()

pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

print("=== Question 1 : Inscrits, présents, admis, refusés ===")
print(df_q1.to_string(index=False))

print("\n=== Question 2 : Taux de réussite ===")
print(df_q2.to_string(index=False))

print("\n=== Question 3 : Taux d'échec ===")
print(df_q3.to_string(index=False))

print("\n=== Question 4 : Taux d'absentéisme ===")
print(df_q4.to_string(index=False))

# ==============================================================================
# RÉSULTATS ET RÉPONSES AUX QUESTIONS (PCS_DATA.STAGING - données agrégées)
# ==============================================================================
#
# ------------------------------------------------------------------------------
# Question 1 : Combien de candidats inscrits, présentés, admis et refusés ?
# ------------------------------------------------------------------------------
# - 2024 : 67 834 inscrits | 67 431 présents | 60 776 admis | 6 655 refusés
# - 2025 : 67 481 inscrits | 67 080 présents | 60 686 admis | 6 394 refusés
# - Évolution : inscrits -353 (-0,52 %) ; présents -351 (-0,52 %) ;
#   admis -90 (-0,15 %) ; refusés -261 (-3,92 %)
# -> Le nombre d'inscrits recule légèrement, mais le nombre d'admis reste quasi
#    stable : la baisse porte surtout sur les refusés.
#
# ------------------------------------------------------------------------------
# Question 2 : Taux de réussite
# ------------------------------------------------------------------------------
# - Par rapport aux inscrits : 89,60 % (2024) -> 89,93 % (2025)
# - Par rapport aux présents : 90,13 % (2024) -> 90,47 % (2025)
# -> Hausse d'environ +0,33 pt. Les candidats admis parmi les inscrits
#    correspondent au taux de réussite calculé par rapport aux inscrits.
#
# ------------------------------------------------------------------------------
# Question 3 : Taux d'échec
# ------------------------------------------------------------------------------
# - Par rapport aux inscrits : 9,81 % (2024) -> 9,48 % (2025)
# - Par rapport aux présents : 9,87 % (2024) -> 9,53 % (2025)
# -> Baisse d'environ 0,33 pt, en miroir de la hausse du taux de réussite.
#
# ------------------------------------------------------------------------------
# Question 4 : Taux d'absentéisme
# ------------------------------------------------------------------------------
# - 2024 : 403 absents (0,59 %) | 2025 : 401 absents (0,59 %)
# -> L'absentéisme est très faible et stable entre les deux sessions.
