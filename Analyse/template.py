# import des packages
import os
from dotenv import load_dotenv, find_dotenv
import snowflake.connector
import pandas as pd

# chargement des paramettres snowflake
load_dotenv()

conn = snowflake.connector.connect(
    account="CQUEADP-IF55848", #nom de mon compte snowflake
    user="4C6FEF63@GMAIL.COM", #emai lié à mon compte
    authenticator="PROGRAMMATIC_ACCESS_TOKEN", #type d'autentification 
    token=os.environ["SNOWFLAKE_TOKEN"], #variable lié à mon token
    warehouse="PARCOURSUP", #nom du warehouse
    database="PCS_DATA", #nom de la base de donnée
    schema="STAGING",
    enable_server_session_keep_alive_auto_detection=False, #Fermeture automatique de la bdd sans utilisation 
)

#liste des requêtes SQL

#nom de la variable = """ requete """"
total_2025 = """ 
    SELECT
        COD_AFF_FORM,
        COUNT(*) AS nb
    FROM STAGING."parcoursup_silver"
    WHERE session = 2025
    GROUP BY COD_AFF_FORM
    ORDER BY nb DESC
"""

total_2024 = """
    SELECT
        COD_AFF_FORM,
        COUNT(*) AS nb
    FROM STAGING."parcoursup_silver"
    WHERE session = 2024
    GROUP BY COD_AFF_FORM
    ORDER BY nb DESC
"""
# Execution des requêtes
cur = conn.cursor()
try:
    cur.execute(total_2025) # première requête
    df_2025 = cur.fetch_pandas_all()

    cur.execute(total_2024) # deuxième requête
    df_2024 = cur.fetch_pandas_all()

finally:
    cur.close()
    conn.close()

print(df_2025.head())
print(df_2024.head())