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
# Axe 1 : Questions d'exploration (résultats du baccalauréat)
# Objectif : décrire les résultats du baccalauréat des sessions 2024 et 2025
# (inscrits, présents, admis, refusés) ainsi que les taux de réussite, d'échec
# et d'absentéisme.
# ==============================================================================

# ------------------------------------------------------------------------------
# Question 1 : Combien de candidats inscrits, présentés, admis et refusés ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Additionne, par session (2024 et 2025), les inscrits, présents, admis et
# refusés de la table resultats_bac.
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
# RÉSULTAT ET EXPLICATION :
# - 2024 : 67 834 inscrits | 67 431 présents | 60 776 admis | 6 655 refusés
# - 2025 : 67 481 inscrits | 67 080 présents | 60 686 admis | 6 394 refusés
# - Évolution : inscrits -353 (-0,52 %) ; présents -351 (-0,52 %) ;
#   admis -90 (-0,15 %) ; refusés -261 (-3,92 %)
# -> Le nombre d'inscrits recule légèrement, mais le nombre d'admis reste quasi
#    stable : la baisse porte surtout sur les refusés.

# ------------------------------------------------------------------------------
# Question 2 : Quel est le taux de réussite ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux de réussite par session, d'une part par rapport aux
# inscrits, d'autre part par rapport aux présents.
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
# RÉSULTAT ET EXPLICATION :
# - Par rapport aux inscrits : 89,60 % (2024) -> 89,93 % (2025)
# - Par rapport aux présents : 90,13 % (2024) -> 90,47 % (2025)
# -> Hausse d'environ +0,33 pt. Les candidats admis parmi les inscrits
#    correspondent au taux de réussite calculé par rapport aux inscrits.

# ------------------------------------------------------------------------------
# Question 3 : Quel est le taux d'échec ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le taux d'échec (refusés) par session, par rapport aux inscrits puis
# par rapport aux présents.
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
# RÉSULTAT ET EXPLICATION :
# - Par rapport aux inscrits : 9,81 % (2024) -> 9,48 % (2025)
# - Par rapport aux présents : 9,87 % (2024) -> 9,53 % (2025)
# -> Baisse d'environ 0,33 pt, en miroir de la hausse du taux de réussite.

# ------------------------------------------------------------------------------
# Question 4 : Quel est le taux d'absentéisme ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# Calcule le nombre d'absents (inscrits − présents) et le taux d'absentéisme
# (absents / inscrits) par session.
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
# RÉSULTAT ET EXPLICATION :
# - 2024 : 403 absents (0,59 %) | 2025 : 401 absents (0,59 %)
# -> L'absentéisme est très faible et stable entre les deux sessions.

# ==============================================================================
# EXÉCUTION DES REQUÊTES
# ==============================================================================
# Les résultats sont mis en cache 1 h dans .cache_snowflake/ (voir snowflake_client.py).
# Pour forcer une lecture fraîche : client.query(sql, refresh=True).
with client:
    df_q1 = client.query(req_q1)
    df_q2 = client.query(req_q2)
    df_q3 = client.query(req_q3)
    df_q4 = client.query(req_q4)

# ==============================================================================
# AFFICHAGE DES RÉSULTATS
# ==============================================================================
# resultats = [
#     ("Question 1 : Inscrits, présents, admis, refusés", df_q1),
#     ("Question 2 : Taux de réussite", df_q2),
#     ("Question 3 : Taux d'échec", df_q3),
#     ("Question 4 : Taux d'absentéisme", df_q4),

# ]

# afficher_resultats(resultats)