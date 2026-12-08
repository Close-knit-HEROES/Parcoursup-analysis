# Import bibliothèque obligatoire standart python
import os

#bibliothèque qui sert à manipuler les chemins de fichiers et de dossiers sous forme d'objets.
from pathlib import Path 

# module permet de charge un fichier .env dans les variables d'environnement
from dotenv import load_dotenv, find_dotenv

# module qui permets de faire la connection avec snowflake
import snowflake.connector 


# Chargement du fichier .env (dossier courant ou parents), sinon chemin de secours
dotenv_path = find_dotenv()
if dotenv_path:
    load_dotenv(dotenv_path)
else:
    fallback_env = Path(__file__).resolve().parent.parent / "Exploration" / ".env"
    load_dotenv(fallback_env if fallback_env.exists() else None)


def get_connection():
    """Ouvre une connexion Snowflake à partir des variables d'environnement."""
    return snowflake.connector.connect(
        # Nom du compte
        account=os.environ["SNOWFLAKE_ACCOUNT"], # Nom du compte

        # Nom d'utilisateur
        user=os.environ["SNOWFLAKE_USER"], # Nom d'utilisateur
        # type d'authentification
        authenticator=os.environ.get("SNOWFLAKE_AUTHENTICATOR", "PROGRAMMATIC_ACCESS_TOKEN"),

        # nom de variable lié au token
        token=os.environ["SNOWFLAKE_TOKEN"],

        #  Nom du warehouse
        warehouse=os.environ["SNOWFLAKE_WAREHOUSE"],

        # Nom de la database
        database=os.environ["SNOWFLAKE_DATABASE"],

        # nom du schema
        schema=os.environ["SNOWFLAKE_SCHEMA"],

        # Mise à l'arrêt auto de la base de donnée automatique
        enable_server_session_keep_alive_auto_detection=False,
    )


if __name__ == "__main__":
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT CURRENT_VERSION()")
        print("Connexion OK, version Snowflake :", cur.fetchone()[0])
    finally:
        conn.close()


# nom de la variable
q1_evolution_inscrits =

# requête SQL
"""
WITH nb_inscrits AS (
    SELECT
        session,
        SUM(nb_inscrits) AS nombre_inscrits
    FROM resultats_bac rb
    GROUP BY session
),
comparaison_inscrits AS (
    SELECT
        nombre_inscrits,
        session,
        LAG(nombre_inscrits) OVER (ORDER BY session) AS inscrits_precedents
    FROM nb_inscrits
)
SELECT
    session,
    nombre_inscrits,
    inscrits_precedents,
    nombre_inscrits - inscrits_precedents AS difference,
    ROUND(
        (nombre_inscrits - inscrits_precedents) * 100.0
        / NULLIF(inscrits_precedents, 0),
        2
    ) AS evolution
FROM comparaison_inscrits
ORDER BY session;
"""

cur = conn.cursor() # crée un curseur, l'objet qui envoie les requêtes à Snowflake.
try:
    cur.execute("USE SCHEMA PCS_DATA.STAGING") # sélectionne le schéma de travail.

    cur.execute(q1_evolution_inscrits) # envoie la requête SQL à Snowflake, qui l'exécute.
    re_q1_evolution_inscrits = cur.fetch_pandas_all() # récupère le résultat et le stocke dans un DataFrame pandas,
    # ici re_q1_evolution_inscrits

finally:
    cur.close()
    conn.close() # Ferme le contexte