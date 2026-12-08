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
# AXE : Attractivité et accès aux formations à Lille et Amiens
# Objectif : comparer l'offre, la demande, les propositions et l'origine des admis.
# Périmètre : campagnes Parcoursup 2024 et 2025 cumulées, Lille et Amiens.
# Les jointures utilisent cod_aff_form (code de la formation) et session (année)
# afin de relier les données de la même offre pour la même campagne.
# (source : analyse2_pcs.sql)
# ==============================================================================

# ------------------------------------------------------------------------------
# QUESTION 1 : Quelle académie propose le plus de formations et de places ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# acad_mies : académie de l'établissement ; capa_fin : capacité d'accueil finale.
# COUNT(*) compte les offres par campagne ; SUM additionne les capacités.
# GROUP BY sépare les résultats par académie.
q1_offre_places = """
SELECT
    l.acad_mies AS academie,
    COUNT(*) AS nb_formations,
    SUM(f.capa_fin) AS nb_places
FROM localisation l
INNER JOIN formation f
    ON l.cod_aff_form = f.cod_aff_form
    AND l.session = f.session
GROUP BY l.acad_mies
ORDER BY nb_formations DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats : Lille 1925 offres, 117123 places ; Amiens 629 offres, 32910 places.
# Total : 2554 offres et 150033 places.
# Lille propose 1296 offres et 84213 places supplémentaires, soit environ
# 3,06 fois autant d'offres et 3,56 fois autant de places qu'Amiens.
# Une offre présente les deux années est comptée deux fois.
# Une offre plus importante ne prouve pas une attractivité supérieure.

# ------------------------------------------------------------------------------
# QUESTION 2 : Quelle académie reçoit le plus de vœux par rapport à ses capacités ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# voe_tot : nombre total de candidatures à une formation.
# capa_fin : capacité d'accueil finale ; acad_mies : académie de la formation.
# Le ratio des sommes mesure les candidatures par place, sans multiplier par 100.
# 1.0 permet une division décimale ; NULLIF évite la division par zéro.
# ROUND(..., 2) arrondit à deux décimales.
q2_pression_academie = """
SELECT
    l.acad_mies AS academie,
    SUM(e.voe_tot) AS total_voeux,
    SUM(f.capa_fin) AS total_places,
    ROUND(
        1.0 * SUM(e.voe_tot) / NULLIF(SUM(f.capa_fin), 0),
        2
    ) AS voeux_par_place
FROM localisation l
INNER JOIN formation f
    ON l.cod_aff_form = f.cod_aff_form
    AND l.session = f.session
INNER JOIN effectif_general e
    ON l.cod_aff_form = e.cod_aff_form
    AND l.session = e.session
GROUP BY l.acad_mies
ORDER BY voeux_par_place DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats : Lille 1544688 vœux, 117123 places, 13,19 vœux/place.
# Amiens 380685 vœux, 32910 places, 11,57 vœux/place.
# Écart : 1,62 vœu/place, soit environ 14 % de plus à Lille.
# La pression globale est supérieure à Lille, mais dépend de l'offre proposée.

# ------------------------------------------------------------------------------
# QUESTION 3 : À formations équivalentes, la demande diffère-t-elle ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# lib_for_voe_ins : intitulé détaillé de la formation.
# acad_mies : académie ; voe_tot : candidatures ; capa_fin : capacité.
# La sous-requête sélectionne les intitulés présents dans les deux académies.
# DISTINCT évite de compter plusieurs fois une académie pour un intitulé.
# HAVING filtre après GROUP BY, contrairement à WHERE qui filtre avant.
# COUNT(DISTINCT l.acad_mies) = 2 conserve les intitulés communs.
# WHERE ... IN filtre la requête principale selon cette liste.
q3_demande_formations_communes = """
SELECT
    f.lib_for_voe_ins AS formation,
    l.acad_mies AS academie,
    SUM(e.voe_tot) AS total_voeux,
    SUM(f.capa_fin) AS total_places,
    ROUND(
        1.0 * SUM(e.voe_tot) / NULLIF(SUM(f.capa_fin), 0),
        2
    ) AS voeux_par_place
FROM localisation l
INNER JOIN formation f
    ON l.cod_aff_form = f.cod_aff_form
    AND l.session = f.session
INNER JOIN effectif_general e
    ON l.cod_aff_form = e.cod_aff_form
    AND l.session = e.session
WHERE f.lib_for_voe_ins IN (
    SELECT f.lib_for_voe_ins
    FROM formation f
    INNER JOIN localisation l
        ON f.cod_aff_form = l.cod_aff_form
        AND f.session = l.session
    GROUP BY f.lib_for_voe_ins
    HAVING COUNT(DISTINCT l.acad_mies) = 2
)
GROUP BY f.lib_for_voe_ins, l.acad_mies
ORDER BY formation, academie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats : 238 lignes, 119 intitulés communs.
# Sur les ratios arrondis : Lille supérieur pour 62 (52,10 %),
# Amiens supérieur pour 56 (47,06 %), égalité pour 1 (0,84 %).
# Exemples (Amiens / Lille, vœux par place) :
# PASS : 19,19 / 44,69 ; Infirmier : 23,68 / 39,02.
# BUT Informatique : 9,25 / 11,97 ; BTS Professions immobilières : 17,49 / 17,09.
# BTS Diététique : 41,33 / 12,27 ; Ergothérapeute : 53,37 / 9,91.
# La différence globale de demande n'est donc pas systématique.
# L'égalité concerne FCIL classe passerelle BTS (0 vœu dans les deux académies),
# dont les données de propositions présentent une anomalie (voir question 4).

# ------------------------------------------------------------------------------
# QUESTION 4 : À formations équivalentes, les taux de proposition diffèrent-ils ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# prop_tot_bg : candidats néo-bacheliers généraux ayant reçu une proposition.
# prop_tot_bt : candidats néo-bacheliers technologiques ayant reçu une proposition.
# prop_tot_bp : candidats néo-bacheliers professionnels ayant reçu une proposition.
# prop_tot_at : autres candidats ayant reçu une proposition (ex. réorientation).
# voe_tot : candidatures ; lib_for_voe_ins : intitulé ; acad_mies : académie.
# On additionne les quatre catégories de propositions, puis on divise par les
# candidatures et multiplie par 100. NULLIF renvoie NULL si le total est nul.
# La sous-requête IN et HAVING reprend le filtre de la question 3.
q4_propositions_formations_communes = """
SELECT
    f.lib_for_voe_ins AS formation,
    l.acad_mies AS academie,
    SUM(e.voe_tot) AS total_voeux,
    SUM(p.prop_tot_bg + p.prop_tot_bt + p.prop_tot_bp + p.prop_tot_at) AS total_propositions,
    ROUND(
        100.0 * SUM(p.prop_tot_bg + p.prop_tot_bt + p.prop_tot_bp + p.prop_tot_at)
        / NULLIF(SUM(e.voe_tot), 0),
        2
    ) AS taux_proposition
FROM localisation l
INNER JOIN formation f
    ON l.cod_aff_form = f.cod_aff_form
    AND l.session = f.session
INNER JOIN effectif_general e
    ON l.cod_aff_form = e.cod_aff_form
    AND l.session = e.session
INNER JOIN proposition p
    ON l.cod_aff_form = p.cod_aff_form
    AND l.session = p.session
WHERE f.lib_for_voe_ins IN (
    SELECT f.lib_for_voe_ins
    FROM formation f
    INNER JOIN localisation l
        ON f.cod_aff_form = l.cod_aff_form
        AND f.session = l.session
    GROUP BY f.lib_for_voe_ins
    HAVING COUNT(DISTINCT l.acad_mies) = 2
)
GROUP BY f.lib_for_voe_ins, l.acad_mies
ORDER BY formation, academie;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats : 119 intitulés, dont 118 avec deux taux calculables.
# Amiens supérieur pour 73 (61,86 %), Lille pour 45 (38,14 %).
# Exemples (Amiens / Lille) : PASS 24,00 % / 19,54 % ;
# Infirmier 44,56 % / 34,21 % ; BUT Informatique 38,16 % / 30,68 % ;
# BTS Professions immobilières 30,47 % / 30,37 % ;
# BTS Diététique 15,86 % / 33,85 % ; Ergothérapeute 7,54 % / 28,20 %.
# Amiens présente plus souvent un taux supérieur, sans que cela soit systématique.
# ANOMALIE : FCIL classe passerelle BTS : 0 vœu et 16 propositions à Amiens,
# 0 vœu et 52 propositions à Lille. Les deux taux sont NULL et exclus du bilan.
# Vérifier les sources, le périmètre des indicateurs et le nettoyage des zéros.
# Ne pas remplacer ces taux indéfinis par 0 %.

# ------------------------------------------------------------------------------
# QUESTION 5 : Quelle part des admis est originaire de sa propre académie ?
# ------------------------------------------------------------------------------
# EXPLICATION DE LA REQUÊTE :
# acc_neobac : admis ayant obtenu le bac durant l'année étudiée.
# acc_aca_orig : néo-bacheliers admis issus de l'académie de la formation.
# acad_mies : académie de l'établissement.
# Le dénominateur est limité aux néo-bacheliers pour rester cohérent avec
# la définition du numérateur dans le dictionnaire de données du projet.
q5_origine_admis = """
SELECT
    l.acad_mies AS academie,
    SUM(a.acc_neobac) AS total_admis_neobac,
    SUM(l.acc_aca_orig) AS admis_meme_academie,
    ROUND(
        100.0 * SUM(l.acc_aca_orig) / NULLIF(SUM(a.acc_neobac), 0),
        2
    ) AS taux_meme_academie
FROM localisation l
INNER JOIN admis a
    ON l.cod_aff_form = a.cod_aff_form
    AND l.session = a.session
GROUP BY l.acad_mies
ORDER BY taux_meme_academie DESC;
"""
# RÉSULTAT ET EXPLICATION :
# Résultats : Amiens 21547 admis néo-bacheliers, 16797 locaux, 77,96 %.
# Lille 71598 admis néo-bacheliers, 54160 locaux, 75,64 %.
# Écart de 2,32 points en faveur d'Amiens. Les deux académies accueillent
# majoritairement des néo-bacheliers locaux. Lille a une part non locale
# supérieure, ce qui ne suffit pas à démontrer une attractivité géographique.

# ==============================================================================
# CONCLUSION GÉNÉRALE
# ==============================================================================
# Lille propose plus d'offres et de places et reçoit davantage de vœux par place.
# À intitulés identiques, les écarts de demande sont plus équilibrés (62 contre 56).
# Amiens présente plus fréquemment un taux de proposition supérieur (73 sur 118).
# Les admis néo-bacheliers sont majoritairement originaires de leur académie.
# Les capacités, les types de formations et les conditions d'admission doivent
# être pris en compte avant de conclure sur l'attractivité ou la difficulté d'accès.
# ANOMALIES ET LIMITES : FCIL classe passerelle BTS présente zéro vœu enregistré
# mais 16 propositions à Amiens et 52 à Lille. Les taux NULL sont exclus de la
# comparaison des propositions ; l'égalité de demande est à interpréter avec prudence.
# Cette incohérence apparente doit être vérifiée dans les sources, sans correction
# arbitraire. Les indicateurs de vœux et propositions doivent avoir un périmètre
# compatible ; les candidatures cumulées ne sont pas des personnes distinctes.
# Les intitulés identiques ne garantissent pas des établissements, des publics
# ou des critères identiques. Les campagnes 2024 et 2025 sont cumulées.
# Le filtre de deux académies suppose que la base est limitée à Lille et Amiens.
# Les résultats décrivent des associations, pas des relations de causalité.

# ==============================================================================
# EXÉCUTION DES REQUÊTES
# ==============================================================================
# Les résultats sont mis en cache 1 h dans .cache_snowflake/ (voir snowflake_client.py).
# Pour forcer une lecture fraîche : client.query(sql, refresh=True).
with client:
    df_q1 = client.query(q1_offre_places)
    df_q2 = client.query(q2_pression_academie)
    df_q3 = client.query(q3_demande_formations_communes)
    df_q4 = client.query(q4_propositions_formations_communes)
    df_q5 = client.query(q5_origine_admis)

# ==============================================================================
# AFFICHAGE DES RÉSULTATS
# ==============================================================================
# resultats = [
#     ("Q1. Offre de formations et places par académie", df_q1),
#     ("Q2. Vœux par rapport aux capacités d'accueil", df_q2),
#     ("Q3. Demande à formations équivalentes", df_q3, 20),
#     ("Q4. Taux de proposition à formations équivalentes", df_q4, 20),
#     ("Q5. Part des admis néo-bacheliers issus de la même académie", df_q5),
# ]

# afficher_resultats(resultats)
