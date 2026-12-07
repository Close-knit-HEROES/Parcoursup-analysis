# import des packages
import os
from pathlib import Path
from dotenv import load_dotenv, find_dotenv
import snowflake.connector
import pandas as pd

# chargement des paramètres snowflake
local_env = Path(__file__).resolve().parent / ".env"
if local_env.exists():
    load_dotenv(local_env)
else:
    dotenv_path = find_dotenv()
    load_dotenv(dotenv_path if dotenv_path else None)

conn = snowflake.connector.connect(
    account="CQUEADP-IF55848",  # nom de mon compte snowflake
    user="4C6FEF63@GMAIL.COM",  # email lié à mon compte
    authenticator="PROGRAMMATIC_ACCESS_TOKEN",  # type d'authentification
    token=os.environ["SNOWFLAKE_TOKEN"],  # variable liée à mon token
    warehouse="PARCOURSUP",  # nom du warehouse
    database="PCS_DATA",  # nom de la base de données
    schema="STAGING",
    enable_server_session_keep_alive_auto_detection=False,  # fermeture automatique de la bdd sans utilisation
)

# ==============================================================================
# PROJET PARCOURSUP 2024 - 2025
# BLOC 3 : PROCESSUS D'ADMISSION
# Issue GitHub : #81 | Auteur : Emilie Farah (source : Axe_3.sql)
# ==============================================================================
# OBJECTIF :
# Comprendre comment les voeux évoluent au cours du processus d'admission et
# identifier les éventuelles difficultés d'accès aux formations.
# Périmètre : Académies de Lille et d'Amiens, Sessions 2024 et 2025.

# ==============================================================================
# QUESTION 1 : Quelle proportion des candidats ayant formulé un voeu reçoit une
# proposition d'admission ?
# Tables utilisées : effectif_general, proposition
# ==============================================================================
q1_taux_proposition = """
SELECT
    SUM(eg.voe_tot) AS total_voeux,
    SUM(p.prop_tot_bg + p.prop_tot_bt + p.prop_tot_bp + p.prop_tot_at) AS total_proposition,
    ROUND(
        SUM(p.prop_tot_bg + p.prop_tot_bt + p.prop_tot_bp + p.prop_tot_at) * 100.0
        / NULLIF(SUM(eg.voe_tot), 0),
        2
    ) AS taux_proposition
FROM effectif_general eg
JOIN proposition p
    ON eg.cod_aff_form = p.cod_aff_form
    AND eg.session = p.session;
"""
# Interprétation des résultats :
# Sur les académies de Lille et d'Amiens, pour les sessions 2024 et 2025 cumulées :
# 1 925 373 voeux formulés ; 763 915 candidatures ayant reçu une proposition ;
# taux de proposition de 39,68 % (environ quatre candidatures sur dix).
#
# Vérification de la qualité des données :
# 2 554 lignes après jointure ; aucune valeur NULL dans les 5 colonnes ; aucun négatif.
# Cependant, 12 formations en 2024 (9 à Lille, 3 à Amiens : 9 FCIL passerelles BTS,
# 2 SAS préparation à l'apprentissage, 1 DU CAES) présentent 121 propositions malgré
# un nombre de voeux nul en phase principale et complémentaire.
#
# Analyse de sensibilité :
# L'exclusion temporaire des 12 formations (2 542 lignes, 763 794 propositions) fait
# passer le taux de 39,68 % à 39,67 % (écart de 0,01 pt, sans impact sur la conclusion).
#
# Limites méthodologiques :
# Effectifs cumulés par formation/session (pas un taux individuel) ; périmètre exact
# des phases couvertes par les propositions et origine des 12 anomalies à confirmer.

# ==============================================================================
# QUESTION 2 : Existe-t-il un écart important entre le nombre de candidats classés,
# ceux ayant reçu une proposition et ceux ayant accepté une proposition ?
# Tables : classement_etablissement, effectif_phase_complementaire, proposition, admis
# ==============================================================================
q2_classement_prop_admis = """
SELECT
    SUM(ce.nb_cla_pp) AS total_classes_pp,
    SUM(epc.nb_cla_pc) AS total_classes_pc,
    SUM(p.prop_tot_bg + p.prop_tot_bt + p.prop_tot_bp + p.prop_tot_at) AS total_propositions,
    SUM(a.acc_pp) AS total_admis_pp,
    SUM(a.acc_pc) AS total_admis_pc,
    SUM(a.acc_pp + a.acc_pc) AS total_admis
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
"""
# Interprétation des résultats :
# 1 432 815 classés en PP ; 36 310 classés en PC ; 763 915 propositions ;
# 115 591 admis en PP ; 12 096 admis en PC ; 127 687 admissions au total.
# Écart important entre classement, proposition et admission : un candidat peut
# recevoir plusieurs propositions mais ne conserver qu'une seule admission.
#
# Qualité & limites :
# 2 554 lignes, aucun NULL ni négatif ; aucun admis > classés ou > propositions.
# Les classés PP et PC ne sont pas additionnés pour éviter les doubles comptages.

# ==============================================================================
# QUESTION 3 : Quelle est la part des admissions réalisées en phase principale
# et en phase complémentaire ?
# Table utilisée : admis
# ==============================================================================
q3_part_phases_admission = """
SELECT
    SUM(a.acc_pp) AS total_admis_pp,
    SUM(a.acc_pc) AS total_admis_pc,
    SUM(a.acc_pp + a.acc_pc) AS total_admis,
    ROUND(SUM(a.acc_pp) * 100.0 / NULLIF(SUM(a.acc_pp + a.acc_pc), 0), 2) AS pct_admis_pp,
    ROUND(SUM(a.acc_pc) * 100.0 / NULLIF(SUM(a.acc_pp + a.acc_pc), 0), 2) AS pct_admis_pc
FROM admis a;
"""
# Interprétation des résultats :
# 127 687 admissions au total : 115 591 en phase principale (90,53 %) et 12 096 en
# phase complémentaire (9,47 %, soit près d'une admission sur dix).
#
# Qualité & limites :
# Somme égale à 100 %, cohérente avec Q2. Résultats agrégés pouvant masquer des
# écarts selon les formations ; ne mesure pas le taux de remplissage de la capacité.

# ==============================================================================
# QUESTION 4 : Quelles formations dépendent le plus de la phase complémentaire
# pour compléter leurs effectifs ?
# Tables utilisées : admis, formation, etablissement
# ==============================================================================

# 4A - Part des admissions en phase complémentaire par formation et par session
q4a_dependance_pc_toutes = """
SELECT
    f.cod_aff_form,
    f.session,
    f.lib_for_voe_ins,
    e.g_ea_lib_vx,
    f.capa_fin,
    SUM(a.acc_pp) AS total_admis_pp,
    SUM(a.acc_pc) AS total_admis_pc,
    SUM(a.acc_pp + a.acc_pc) AS total_admis,
    ROUND(SUM(a.acc_pc) * 100.0 / NULLIF(SUM(a.acc_pp + a.acc_pc), 0), 2) AS pct_admis_pc
FROM admis a
JOIN formation f
    ON a.cod_aff_form = f.cod_aff_form
    AND a.session = f.session
JOIN etablissement e
    ON a.cod_aff_form = e.cod_aff_form
    AND a.session = e.session
GROUP BY f.cod_aff_form, f.session, f.lib_for_voe_ins, e.g_ea_lib_vx, f.capa_fin
ORDER BY pct_admis_pc DESC NULLS LAST;
"""

# 4B - Identification des formations les plus dépendantes de la phase complémentaire
q4b_dependance_pc_seuil20 = """
SELECT
    f.cod_aff_form,
    f.session,
    f.lib_for_voe_ins,
    e.g_ea_lib_vx,
    f.capa_fin,
    SUM(a.acc_pp) AS total_admis_pp,
    SUM(a.acc_pc) AS total_admis_pc,
    SUM(a.acc_pp + a.acc_pc) AS total_admis,
    ROUND(SUM(a.acc_pc) * 100.0 / NULLIF(SUM(a.acc_pp + a.acc_pc), 0), 2) AS pct_admis_pc
FROM admis a
JOIN formation f
    ON a.cod_aff_form = f.cod_aff_form
    AND a.session = f.session
JOIN etablissement e
    ON a.cod_aff_form = e.cod_aff_form
    AND a.session = e.session
GROUP BY f.cod_aff_form, f.session, f.lib_for_voe_ins, e.g_ea_lib_vx, f.capa_fin
HAVING SUM(a.acc_pp + a.acc_pc) >= 20
ORDER BY pct_admis_pc DESC NULLS LAST;
"""
# Interprétation des résultats :
# Après application d'un seuil minimum de 20 admissions, 1 624 formations-sessions
# sont retenues ; parmi elles, 53 réalisent >= 50 % de leurs admissions en PC :
# - Licence Portugais à distance - Lille (2024) : 88,10 %
# - Licence Portail Droit - Boulogne-sur-Mer (2025) : 80 %
# - Licence Chimie - Beauvais (2025) : 75,51 %
# - Licence Allemand à distance - Lille (2024) : 75 %
# - Licence Arabe - Lille (2024) : 74,42 %
# Plusieurs licences de langues figurent parmi les plus dépendantes de la PC.
#
# Qualité & limites :
# 1 624 lignes, aucun NULL ni doublon sur la clé composite. Cependant, 226
# formations-sessions présentent des admissions > capa_fin (265 sans seuil).
# Le seuil de 20 est un choix méthodologique (compromis entre seuils 10, 20 et 30),
# pas un seuil de significativité statistique.

# ==============================================================================
# QUESTION 5 : Le processus d'admission a-t-il évolué entre 2024 et 2025 ?
# ==============================================================================

# 5A - Évolution des taux de proposition
q5a_evolution_taux_proposition = """
SELECT
    eg.session,
    SUM(eg.voe_tot) AS total_voeux,
    SUM(p.prop_tot_bg + p.prop_tot_bt + p.prop_tot_bp + p.prop_tot_at) AS total_proposition,
    ROUND(
        SUM(p.prop_tot_bg + p.prop_tot_bt + p.prop_tot_bp + p.prop_tot_at) * 100.0
        / NULLIF(SUM(eg.voe_tot), 0),
        2
    ) AS taux_proposition
FROM effectif_general eg
JOIN proposition p
    ON eg.cod_aff_form = p.cod_aff_form
    AND eg.session = p.session
GROUP BY eg.session
ORDER BY eg.session ASC;
"""
# Interprétation des résultats :
# Entre 2024 et 2025, les voeux augmentent de 58 201 (+6,23 %), tandis que les
# propositions diminuent de 7 347 (-1,91 %). Le taux de proposition passe de 41,31 %
# à 38,14 % (-3,17 points). Les 12 anomalies de 2024 ramèneraient 2024 à 41,29 %,
# sans changer la tendance.

# 5B - Évolution des taux de classement et d'admission
q5b_evolution_classement_admission = """
SELECT
    epc.session,
    SUM(ce.nb_cla_pp) AS total_classes_pp,
    SUM(epc.nb_cla_pc) AS total_classes_pc,
    SUM(p.prop_tot_bg + p.prop_tot_bt + p.prop_tot_bp + p.prop_tot_at) AS total_propositions,
    SUM(a.acc_pp) AS total_admis_pp,
    SUM(a.acc_pc) AS total_admis_pc,
    SUM(a.acc_pp + a.acc_pc) AS total_admis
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
GROUP BY epc.session
ORDER BY epc.session ASC;
"""
# Interprétation des résultats :
# Entre 2024 et 2025, les candidatures classées en PP augmentent de 42 561 (+6,12 %),
# celles en PC restent stables (+62), les propositions baissent de 7 347 (-1,91 %),
# mais les admissions augmentent de 1 819 (+2,89 % : +1 703 en PP et +116 en PC).

# 5C - Évolution de la répartition des admissions entre PP et PC
q5c_evolution_part_phases = """
SELECT
    a.session,
    SUM(a.acc_pp) AS total_admis_pp,
    SUM(a.acc_pc) AS total_admis_pc,
    SUM(a.acc_pp + a.acc_pc) AS total_admis,
    ROUND(SUM(a.acc_pp) * 100.0 / NULLIF(SUM(a.acc_pp + a.acc_pc), 0), 2) AS pct_admis_pp,
    ROUND(SUM(a.acc_pc) * 100.0 / NULLIF(SUM(a.acc_pp + a.acc_pc), 0), 2) AS pct_admis_pc
FROM admis a
GROUP BY a.session
ORDER BY a.session ASC;
"""
# Interprétation des résultats :
# Répartition stable : PP passe de 90,48 % à 90,57 % (+0,09 pt) et PC de 9,52 %
# à 9,43 % (-0,09 pt). La PP reste largement majoritaire.

# ==============================================================================
# CONTRÔLES QUALITÉ, ANALYSE DE SENSIBILITÉ ET CONCLUSION GÉNÉRALE
# ==============================================================================
# 1. NULL : 34 formations-sessions NULL en Q4A (0 admission, justifié par NULLIF).
# 2. Effectifs : aucun négatif, aucun doublon sur (cod_aff_form, session).
# 3. Anomalies de proposition : 12 formations en 2024 (121 prop. avec 0 voeu).
# 4. Sensibilité : exclusion des 12 formations -> taux global 39,68 % vs 39,67 %.
# 5. Dépassements de capacité : 265 formations-sessions (226 avec seuil >= 20).
# 6. Seuils PC testés : 10 admis (2 266 / 88 >= 50 %), 20 admis (1 624 / 53), 30 (1 113 / 39).
# 7. Anomalie axe 5 : formation 25331 (2024, Amiens) - classés BT > candidats BT.
#
# Conclusion générale :
# Taux de proposition cumulé de 39,68 % (en baisse de 3,17 pts entre 2024 et 2025
# malgré +6,23 % de voeux), avec +2,89 % d'admissions. La PP concentre 90,53 % des
# admissions et la PC 9,47 %, mais la PC reste décisive pour certaines formations
# (53 formations >= 50 %, notamment des licences de langues).

# Exécution des requêtes
cur = conn.cursor()
try:
    cur.execute("USE SCHEMA PCS_DATA.STAGING")

    cur.execute(q1_taux_proposition)
    df_q1 = cur.fetch_pandas_all()

    cur.execute(q2_classement_prop_admis)
    df_q2 = cur.fetch_pandas_all()

    cur.execute(q3_part_phases_admission)
    df_q3 = cur.fetch_pandas_all()

    cur.execute(q4a_dependance_pc_toutes)
    df_q4a = cur.fetch_pandas_all()

    cur.execute(q4b_dependance_pc_seuil20)
    df_q4b = cur.fetch_pandas_all()

    cur.execute(q5a_evolution_taux_proposition)
    df_q5a = cur.fetch_pandas_all()

    cur.execute(q5b_evolution_classement_admission)
    df_q5b = cur.fetch_pandas_all()

    cur.execute(q5c_evolution_part_phases)
    df_q5c = cur.fetch_pandas_all()

finally:
    cur.close()
    conn.close()

print("\n=== Q1. Taux global de proposition ===")
print(df_q1.to_string(index=False))

print("\n=== Q2. Classés vs propositions vs admis ===")
print(df_q2.to_string(index=False))

print("\n=== Q3. Part des admissions PP et PC ===")
print(df_q3.to_string(index=False))

print(f"\n=== Q4A. Part PC par formation ({len(df_q4a)} lignes, top 20) ===")
print(df_q4a.head(20).to_string(index=False))

print(f"\n=== Q4B. Formations dépendantes de la PC (>= 20 admis : {len(df_q4b)} lignes, top 20) ===")
print(df_q4b.head(20).to_string(index=False))

print("\n=== Q5A. Évolution des taux de proposition (2024 vs 2025) ===")
print(df_q5a.to_string(index=False))

print("\n=== Q5B. Évolution classement, proposition et admission (2024 vs 2025) ===")
print(df_q5b.to_string(index=False))

print("\n=== Q5C. Évolution répartition PP vs PC (2024 vs 2025) ===")
print(df_q5c.to_string(index=False))
