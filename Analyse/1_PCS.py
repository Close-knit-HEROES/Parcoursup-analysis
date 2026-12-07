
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

# Question 1 : Évolution du nombre de formations, des capacités d'accueil et des vœux entre 2024 et 2025
test1 = """
WITH evolution_academie AS (
    SELECT
        l.acad_mies AS academie,
        l.session,
        COUNT(DISTINCT l.cod_aff_form) AS nb_formations,
        SUM(f.capa_fin) AS capacite_totale,
        SUM(eg.voe_tot) AS total_voeux,
        SUM(epp.nb_voe_pp) AS voeux_phase_principale,
        SUM(epc.nb_voe_pc) AS voeux_phase_complementaire,
        SUM(COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) AS total_admis_acceptants
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    LEFT JOIN effectif_phase_principale epp
        ON l.cod_aff_form = epp.cod_aff_form AND l.session = epp.session
    LEFT JOIN effectif_phase_complementaire epc
        ON l.cod_aff_form = epc.cod_aff_form AND l.session = epc.session
    LEFT JOIN admis a
        ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, l.session
)
SELECT
    e24.academie,
    -- 1. Nombre de formations
    e24.nb_formations AS formations_2024,
    e25.nb_formations AS formations_2025,
    (e25.nb_formations - e24.nb_formations) AS diff_formations,
    ROUND((e25.nb_formations - e24.nb_formations) * 100.0 / NULLIF(e24.nb_formations, 0), 2) AS evol_formations_pct,
    -- 2. Capacités d'accueil
    e24.capacite_totale AS capacite_2024,
    e25.capacite_totale AS capacite_2025,
    (e25.capacite_totale - e24.capacite_totale) AS diff_capacite,
    ROUND((e25.capacite_totale - e24.capacite_totale) * 100.0 / NULLIF(e24.capacite_totale, 0), 2) AS evol_capacite_pct,
    -- 3. Nombre de vœux (distinct des candidats)
    e24.total_voeux AS voeux_2024,
    e25.total_voeux AS voeux_2025,
    (e25.total_voeux - e24.total_voeux) AS diff_voeux,
    ROUND((e25.total_voeux - e24.total_voeux) * 100.0 / NULLIF(e24.total_voeux, 0), 2) AS evol_voeux_pct,
    -- Rappel des admis ayant accepté (distinct des inscrits définitifs)
    e24.total_admis_acceptants AS admis_acceptants_2024,
    e25.total_admis_acceptants AS admis_acceptants_2025
FROM evolution_academie e24
JOIN evolution_academie e25
    ON e24.academie = e25.academie
   AND e24.session = 2024
   AND e25.session = 2025
ORDER BY e24.academie;
"""

# Question 2 : Formations les plus et les moins sollicitées par rapport à leur capacité d'accueil
# La sollicitation est mesurée par le ratio vœux / capacité (voe_tot / capa_fin). 
# Le classement est établi par académie et par type de formation (lib_for_voe_ins) pour la session 2025. 

test2 = """
WITH sollicitation_par_formation AS (
    SELECT
        l.acad_mies AS academie,
        f.lib_for_voe_ins AS formation,
        COUNT(DISTINCT l.cod_aff_form) AS nb_etablissements_proposant,
        SUM(f.capa_fin) AS capacite_totale,
        SUM(eg.voe_tot) AS total_voeux,
        ROUND(SUM(eg.voe_tot) * 1.0 / NULLIF(SUM(f.capa_fin), 0), 2) AS ratio_voeux_par_place
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session = 2025
      AND f.capa_fin > 0
    GROUP BY l.acad_mies, f.lib_for_voe_ins
    HAVING SUM(f.capa_fin) >= 20 -- Évite les biais sur les très petites capacités
),
classement AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY academie ORDER BY ratio_voeux_par_place DESC) AS rang_plus_sollicitee,
        ROW_NUMBER() OVER (PARTITION BY academie ORDER BY ratio_voeux_par_place ASC) AS rang_moins_sollicitee
    FROM sollicitation_par_formation
)
SELECT
    CASE
        WHEN rang_plus_sollicitee <= 10 THEN 'Top 10 Plus sollicitées'
        ELSE 'Top 10 Moins sollicitées'
    END AS categorie,
    academie,
    formation,
    nb_etablissements_proposant,
    capacite_totale,
    total_voeux,
    ratio_voeux_par_place
FROM classement
WHERE rang_plus_sollicitee <= 10
   OR rang_moins_sollicitee <= 10
ORDER BY academie, categorie DESC, ratio_voeux_par_place DESC;
 """

# Question 3 : L'évolution des capacités d'accueil suit-elle celle de la demande ?
 # Cette requête compare, par filière (lib_for_voe_ins) et par académie, 
 # le taux de croissance des capacités (evol_capa_pct) et celui des vœux (evol_voeux_pct) entre 2024 et 2025, 
 # et mesure le décalage offre / demande (ecart_points).
test3 = """
WITH offre_demande_filiere AS (
    SELECT
        l.acad_mies AS academie,
        f.lib_for_voe_ins AS filiere,
        SUM(CASE WHEN l.session = 2024 THEN f.capa_fin ELSE 0 END) AS capa_2024,
        SUM(CASE WHEN l.session = 2025 THEN f.capa_fin ELSE 0 END) AS capa_2025,
        SUM(CASE WHEN l.session = 2024 THEN eg.voe_tot ELSE 0 END) AS voeux_2024,
        SUM(CASE WHEN l.session = 2025 THEN eg.voe_tot ELSE 0 END) AS voeux_2025
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session IN (2024, 2025)
    GROUP BY l.acad_mies, f.lib_for_voe_ins
    HAVING capa_2024 >= 20 AND capa_2025 >= 20 AND voeux_2024 > 0
)
SELECT
    academie,
    filiere,
    capa_2024,
    capa_2025,
    ROUND((capa_2025 - capa_2024) * 100.0 / capa_2024, 2) AS evol_capacite_pct,
    voeux_2024,
    voeux_2025,
    ROUND((voeux_2025 - voeux_2024) * 100.0 / voeux_2024, 2) AS evol_voeux_pct,
    -- Écart positif = la demande augmente plus vite que les places offertes
    ROUND(
        ((voeux_2025 - voeux_2024) * 100.0 / voeux_2024)
        - ((capa_2025 - capa_2024) * 100.0 / capa_2024),
        2
    ) AS ecart_demande_moins_offre_pts,
    CASE
        WHEN ((voeux_2025 - voeux_2024) * 1.0 / voeux_2024) > ((capa_2025 - capa_2024) * 1.0 / capa_2024) + 0.05
            THEN 'Tension accrue (demande > offre)'
        WHEN ((capa_2025 - capa_2024) * 1.0 / capa_2024) > ((voeux_2025 - voeux_2024) * 1.0 / voeux_2024) + 0.05
            THEN 'Détente (offre > demande)'
        ELSE 'Évolution équilibrée'
    END AS diagnostic_adequation
FROM offre_demande_filiere
ORDER BY academie, ecart_demande_moins_offre_pts DESC;
"""

# Question 4 : Lien entre sollicitation et remplissage & repérage des formations sous-remplies malgré une forte demande
# 4A. Taux de remplissage (admis ayant accepté / capacité) selon le niveau de sollicitation
test4 = """
WITH formations_metriques AS (
    SELECT
        l.acad_mies AS academie,
        l.cod_aff_form,
        f.capa_fin,
        eg.voe_tot,
        (COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) AS admis_acceptants,
        (eg.voe_tot * 1.0 / NULLIF(f.capa_fin, 0)) AS ratio_pression,
        ((COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) * 100.0 / NULLIF(f.capa_fin, 0)) AS taux_remplissage_pct
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    JOIN admis a
        ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session = 2025
      AND f.capa_fin > 0
)
SELECT
    academie,
    CASE
        WHEN ratio_pression < 2 THEN '1. Faible (< 2 vœux/place)'
        WHEN ratio_pression >= 2 AND ratio_pression < 5 THEN '2. Modérée (2 à 5 vœux/place)'
        WHEN ratio_pression >= 5 AND ratio_pression < 15 THEN '3. Forte (5 à 15 vœux/place)'
        ELSE '4. Très forte (>= 15 vœux/place)'
    END AS niveau_sollicitation,
    COUNT(*) AS nb_formations,
    SUM(capa_fin) AS capacite_totale,
    SUM(admis_acceptants) AS total_admis_acceptants,
    ROUND(AVG(taux_remplissage_pct), 2) AS remplissage_moyen_pct,
    ROUND(SUM(admis_acceptants) * 100.0 / NULLIF(SUM(capa_fin), 0), 2) AS remplissage_pondere_pct
FROM formations_metriques
GROUP BY academie, niveau_sollicitation
ORDER BY academie, niveau_sollicitation;
"""

# 4B. Formations paradoxales : sous-remplies ($< 80\%$) malgré une demande importante 
# ($\ge 5$ vœux/place)(La jointure avec classement_etablissement et proposition permet d'expliquer le phénomène : 
# sélectivité élevée avec peu de candidats classés nb_cla_pp, ou fort taux de désistement des candidats admis.) 
test5 = """
SELECT
    l.acad_mies AS academie,
    e.g_ea_lib_vx AS etablissement,
    e.contrat_etab AS statut,
    f.lib_for_voe_ins AS formation,
    f.capa_fin AS capacite,
    eg.voe_tot AS total_voeux,
    ce.nb_cla_pp AS candidats_classes_pp,
    (COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) AS admis_acceptants,
    ROUND(eg.voe_tot * 1.0 / f.capa_fin, 2) AS ratio_voeux_par_place,
    ROUND(ce.nb_cla_pp * 100.0 / NULLIF(epp.nb_voe_pp, 0), 2) AS taux_candidats_classes_pct,
    ROUND((COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) * 100.0 / f.capa_fin, 2) AS taux_remplissage_pct
FROM localisation l
JOIN formation f
    ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
JOIN effectif_general eg
    ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
JOIN admis a
    ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
JOIN etablissement e
    ON l.cod_aff_form = e.cod_aff_form AND l.session = e.session
LEFT JOIN effectif_phase_principale epp
    ON l.cod_aff_form = epp.cod_aff_form AND l.session = epp.session
LEFT JOIN classement_etablissement ce
    ON l.cod_aff_form = ce.cod_aff_form AND l.session = ce.session
WHERE l.acad_mies IN ('Lille', 'Amiens')
  AND l.session = 2025
  AND f.capa_fin >= 10
  AND (eg.voe_tot * 1.0 / f.capa_fin) >= 5.0
  AND ((COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) * 100.0 / f.capa_fin) < 80.0
ORDER BY academie, ratio_voeux_par_place DESC;
"""

# Question 5 : Différences entre établissements publics et privés à formations comparables
# L'auto-jointure sur (academie, filiere) garantit que l'on compare uniquement les formations 
# (lib_for_voe_ins) présentes simultanément dans le secteur Public et dans le secteur Privé au sein de la même académie.
test6 = """
 WITH stats_secteur AS (
    SELECT
        l.acad_mies AS academie,
        f.lib_for_voe_ins AS filiere,
        CASE
            WHEN LOWER(e.contrat_etab) LIKE '%public%' THEN 'Public'
            ELSE 'Privé'
        END AS secteur,
        COUNT(DISTINCT l.cod_aff_form) AS nb_formations,
        SUM(f.capa_fin) AS capacite_totale,
        SUM(eg.voe_tot) AS total_voeux,
        SUM(COALESCE(a.acc_pp, 0) + COALESCE(a.acc_pc, 0)) AS admis_acceptants,
        AVG(p.pct_acc_debutpp) AS pct_remplissage_debut_pp_moyen
    FROM localisation l
    JOIN formation f
        ON l.cod_aff_form = f.cod_aff_form AND l.session = f.session
    JOIN etablissement e
        ON l.cod_aff_form = e.cod_aff_form AND l.session = e.session
    JOIN effectif_general eg
        ON l.cod_aff_form = eg.cod_aff_form AND l.session = eg.session
    JOIN admis a
        ON l.cod_aff_form = a.cod_aff_form AND l.session = a.session
    LEFT JOIN proposition p
        ON l.cod_aff_form = p.cod_aff_form AND l.session = p.session
    WHERE l.acad_mies IN ('Lille', 'Amiens')
      AND l.session = 2025
      AND f.capa_fin > 0
      AND e.contrat_etab IS NOT NULL
    GROUP BY l.acad_mies, f.lib_for_voe_ins, secteur
)
SELECT
    pub.academie,
    pub.filiere,
    -- Offre et demande : Public
    pub.nb_formations AS nb_form_public,
    pub.capacite_totale AS capa_public,
    pub.total_voeux AS voeux_public,
    ROUND(pub.total_voeux * 1.0 / NULLIF(pub.capacite_totale, 0), 2) AS ratio_voeux_place_public,
    ROUND(pub.admis_acceptants * 100.0 / NULLIF(pub.capacite_totale, 0), 2) AS remplissage_public_pct,
    -- Offre et demande : Privé
    prv.nb_formations AS nb_form_prive,
    prv.capacite_totale AS capa_prive,
    prv.total_voeux AS voeux_prive,
    ROUND(prv.total_voeux * 1.0 / NULLIF(prv.capacite_totale, 0), 2) AS ratio_voeux_place_prive,
    ROUND(prv.admis_acceptants * 100.0 / NULLIF(prv.capacite_totale, 0), 2) AS remplissage_prive_pct,
    -- Écarts (Public - Privé)
    ROUND(
        (pub.total_voeux * 1.0 / NULLIF(pub.capacite_totale, 0))
        - (prv.total_voeux * 1.0 / NULLIF(prv.capacite_totale, 0)),
        2
    ) AS ecart_pression_pub_vs_prv,
    ROUND(
        (pub.admis_acceptants * 100.0 / NULLIF(pub.capacite_totale, 0))
        - (prv.admis_acceptants * 100.0 / NULLIF(prv.capacite_totale, 0)),
        2
    ) AS ecart_remplissage_pub_vs_prv_pts
FROM stats_secteur pub
JOIN stats_secteur prv
    ON pub.academie = prv.academie
   AND pub.filiere = prv.filiere
   AND pub.secteur = 'Public'
   AND prv.secteur = 'Privé'
ORDER BY pub.academie, (pub.capacite_totale + prv.capacite_totale) DESC;
"""




# Execution des requêtes
cur = conn.cursor()
try:
    cur.execute("USE SCHEMA PCS_DATA.STAGING")   # 2) le contexte (une instruction par execute)

    cur.execute(test1)              # 3) la requête
    test1 = cur.fetch_pandas_all()

    cur.execute(test2)              # 3) la requête
    test2 = cur.fetch_pandas_all()

    cur.execute(test3)              # 3) la requête
    test3 = cur.fetch_pandas_all()

    cur.execute(test4)              # 3) la requête
    test4 = cur.fetch_pandas_all()

    cur.execute(test5)              # 3) la requête
    test5 = cur.fetch_pandas_all()

    cur.execute(test6)              # 3) la requête
    test6 = cur.fetch_pandas_all()

finally:
    cur.close()
    conn.close()

print(test1.head())
print(test2.head())
print(test3.head())
print(test4.head())
print(test5.head())
print(test6.head())

# ==============================================================================
# RÉSULTATS ET RÉPONSES AUX QUESTIONS (base PCS_DATA.STAGING à jour - 2 554 lignes/table)
# ==============================================================================
#
# ------------------------------------------------------------------------------
# Question 1 : Évolution formations, capacités d'accueil et vœux (2024 -> 2025)
# ------------------------------------------------------------------------------
# - Amiens :
#   * Formations       : 317 -> 312 (-5 ; -1,58 %)
#   * Capacités        : 16 566 -> 16 344 (-222 places ; -1,34 %)
#   * Vœux             : 190 258 -> 190 427 (+169 ; +0,09 % -> quasi-stagnation)
#   * Admis acceptants : 14 187 -> 14 701 (+514 ; remplissage global : 85,64 % -> 89,95 %)

# - Lille :
#   * Formations       : 965 -> 960 (-5 ; -0,52 %)
#   * Capacités        : 58 650 -> 58 473 (-177 places ; -0,30 %)
#   * Vœux             : 743 328 -> 801 360 (+58 032 ; +7,81 % -> forte hausse de la demande)
#   * Admis acceptants : 48 747 -> 50 052 (+1 305 ; remplissage global : 83,12 % -> 85,60 %)
#
# ------------------------------------------------------------------------------
# Question 2 : Formations les plus et moins sollicitées en 2025 (ratio vœux/place, capa >= 20)
# ------------------------------------------------------------------------------
# - Amiens (Top 5 plus sollicitées - paramédical, commerce/ingénieur, CPGE) :
#   1. D.E Technicien de Laboratoire Médical                            : 37,56 (939 vœux / 25 places)
#   2. Certificat de capacité d'Orthophoniste                           : 37,00 (1 406 / 38)
#   3. Formation écoles de commerce et management Bac+4 - Int. BBA      : 35,43 (1 063 / 30)
#   4. D.E manipulateur/trice en électroradiologie médicale             : 34,37 (1 203 / 35)
#   5. Formation d'ingénieur Bac+5 - Bacs généraux - 2 Sciences         : 33,80 (4 563 / 135)

# - Amiens (Moins sollicitées) :
#   * CS Techn. en énergies renouvelables opt. a énergie électrique     : 0,47 (14 / 30)
#   * BTS Prod. Europlastics et composites - Conception d'Outillage     : 1,50 (36 / 24)
#   * BTS Agricole BioQUALIM aliments et processus technologiques       : 2,15 (86 / 40)
#   * Formation d'ingénieur Bac+5 - Autres Séries (STL, STI2D...)       : 2,33 (70 / 30)
#   * BTS Services Management en hôtellerie restauration                : 2,34 (192 / 82)
#
# - Lille (Top 5 plus sollicitées - journalisme ESJ, ingénieurs, BUT bio, PASS) :
#   1. Licence Science politique option Journalisme (Académie ESJ)      : 92,22 (4 611 / 50)
#   2. Formation d'ingénieur Bac+5 - Bac général                        : 77,29 (27 361 / 354)
#   3. BUT Génie biologique - biologie médicale et biotechnologie       : 77,07 (3 391 / 44)
#   4. Licence Portail Lettres - option Journalisme (Académie ESJ)      : 57,32 (1 261 / 22)
#   5. BUT Génie biologique - diététique et nutrition                   : 57,04 (1 312 / 23)
#   (Suivies de Sciences Po 54,71 ; Ingénieur Bac+5 54,25 et 50,03 ; PASS 47,79 avec 82 672 vœux)

# - Lille (Moins sollicitées) :
#   * CS Techn. en énergies renouvelables opt. a énergie électrique     : 0,86 (32 / 37)
#   * Formation écoles sup. d'art Bac+5 - Designer Industriel           : 1,27 (61 / 48)
#   * Licence LEA Langues et relations int. Anglais et Allemand         : 1,36 (136 / 100)
#   * Licence Humanités - Médias, Culture et Communication              : 1,36 (611 / 450)
#   * Licence Arts - Création numérique                                 : 1,41 (352 / 250)
#
# ------------------------------------------------------------------------------
# Question 3 : L'évolution des capacités suit-elle celle de la demande ?
# ------------------------------------------------------------------------------
# Non dans la majorité des filières : l'offre est rigide alors que les vœux varient fortement.

# - Amiens (107 filières comparables >= 20 places) :
#   * Tension accrue (demande > offre) : 44 filières (6 558 pl. ; vœux 74 587 -> 86 308)
#   * Détente (offre > demande)        : 41 filières (4 842 pl. ; vœux 68 003 -> 57 157)
#   * Évolution équilibrée             : 22 filières (3 582 pl. ; vœux 33 228 -> 32 640)
#   * Plus fortes tensions : BTS Métiers de la mode-vêtements (+51,81 pts), CPGE ECG (+51,13 pts,
#     capacité divisée par 2 : 96 -> 48), BUT QLIO (+50,00 pts), D.E manip radio (+48,07 pts).
#   * Plus fortes détentes : Licence STAPS Cuffies (-48,48 pts), CPGE Lettres (-47,60 pts),
#     BTS Collaborateur juriste notarial (-47,42 pts), BTS Banque (-45,98 pts).

# - Lille (327 filières comparables >= 20 places) :
#   * Tension accrue (demande > offre) : 144 filières (31 052 pl. ; vœux 470 403 -> 550 462)
#   * Détente (offre > demande)        : 101 filières (10 424 pl. ; vœux 107 675 -> 88 127)
#   * Évolution équilibrée             :  82 filières (14 143 pl. ; vœux 127 620 -> 129 109)
#   * Plus fortes tensions : BUT Carrières sociales éducation spécialisée (+161,82 pts),
#     Licence Science po option Journalisme ESJ (+133,35 pts), Ingénieur 1 Science (+112,62 pts).
#   * Plus fortes détentes : Bachelor Management & Sciences de l'Ingénieur anglophone (-90,25 pts),
#     DN MADE Objet (-67,31 pts), CS Techn. en énergies renouvelables (-60,49 pts).
#
# ------------------------------------------------------------------------------
# Question 4 : Sollicitation vs remplissage & formations paradoxales (2025)
# ------------------------------------------------------------------------------
# 4A. Corrélation positive très nette entre sollicitation et taux de remplissage pondéré :
#   - Faible (< 2 vœux/place)       : Amiens 35,90 % (6 form.)   | Lille 26,41 % (32 form.)
#   - Modérée (2 à 5 vœux/place)    : Amiens 76,91 % (65 form.)  | Lille 65,64 % (225 form.)
#   - Forte (5 à 15 vœux/place)     : Amiens 92,78 % (159 form.) | Lille 90,99 % (446 form.)
#   - Très forte (>= 15 vœux/place) : Amiens 97,91 % (82 form.)  | Lille 96,25 % (256 form.)
#
# 4B. Formations paradoxales (ratio >= 5 et remplissage < 80 %, capa >= 10) :
#   - 221 formations au total : 59 à Amiens (rempl. moyen 64,77 %) et 162 à Lille (61,34 %).

#   - Deux mécanismes explicatifs :
#     1) Désistement massif des admis (83/221 classent >= 80 % des candidats en PP mais restent
#        sous-remplies) : très marqué dans le Privé enseignement supérieur (rempl. moyen 44,07 % à
#        Amiens et 39,89 % à Lille malgré 89,61 % et 81,51 % de classés), ex. ISEN Lille (ratio 83,80 ;
#        90,32 % classés ; 25,00 % rempli), HEI Lille (79,85 ; 90,34 % ; 0,00 %), ELISA Aerospace
#        Amiens (59,27 ; 85,05 % ; 57,78 %).

#     2) Sélectivité élevée avec peu de candidats classés (44/221 classent < 50 % des candidats) :
#        ex. CPGE B/L Lycée Albert Châtelet (31,04 vœux/place ; 23,67 % classés ; 77,08 % rempli),
#        BTS Communication Lycée Jeanne Hachette (26,58 ; 21,14 % ; 75,00 %).
#
# ------------------------------------------------------------------------------
# Question 5 : Différences Public vs Privé à formations comparables (2025)
# ------------------------------------------------------------------------------
# À filière identique dans la même académie, le Public est nettement plus sollicité et mieux rempli :

# - Amiens (23 filières communes : 84 form. publiques / 2 619 pl. vs 33 form. privées / 1 287 pl.) :
#   * Pression globale pondérée  : Public 12,99 vœux/place vs Privé 4,58 (Public > Privé dans 23/23 filières)
#   * Remplissage global pondéré : Public 90,07 % vs Privé 65,97 % (+24,10 pts ; Public > Privé dans 18/23)

# - Lille (54 filières communes : 286 form. publiques / 11 818 pl. vs 147 form. privées / 6 056 pl.) :
#   * Pression globale pondérée  : Public 17,59 vœux/place vs Privé 12,18 (Public > Privé dans 51/54 filières)
#   * Remplissage global pondéré : Public 88,33 % vs Privé 72,56 % (+15,77 pts ; Public > Privé dans 43/54)
#   * Exceptions à Lille où le Privé rivalise ou dépasse le Public : Formation d'ingénieur Bac+5
#     (pression 17,52 vs 10,69 ; rempl. 105,65 % vs 100,00 %), CPGE ECG (30,57 vs 30,31 ; rempl.
#     80,30 % vs 56,94 %), D.E Infirmier (~99 % dans les deux secteurs), Licence Sciences pour la santé
#     (rempl. 105,68 % vs 98,20 %) et CPGE ENS Rennes D1 (120,83 % vs 104,17 %).