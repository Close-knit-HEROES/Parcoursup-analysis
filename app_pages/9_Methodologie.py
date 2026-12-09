# Importation de la bibliothèque Streamlit
import streamlit as st

# Titre principal de la page
st.title("Méthodologie et limites")

# Présentation du contenu de la page
st.markdown("""
Cette page présente les sources de données, les étapes de
préparation, les méthodes de calcul des indicateurs ainsi
que les limites de notre étude.
""")

# Séparation visuelle
st.divider()

# ==============================================================================
# 1. OBJECTIF DE L'ÉTUDE
# ==============================================================================

st.header("1. Objectif de l'étude")

st.markdown("""
Cette étude vise à mieux comprendre les résultats du baccalauréat,
l'offre de formation dans l'enseignement supérieur et les conditions
d'accès aux formations proposées sur Parcoursup.

Elle permet notamment d'identifier :

- Les évolutions entre 2024 et 2025.
- Les différences entre les académies de Lille et d'Amiens.
- Les formations présentant une forte tension entre l'offre et la demande.
- Les différences observées selon les profils des candidats.
- Les écarts de représentation entre les diplômés du baccalauréat
  et les admis sur Parcoursup.
""")

st.divider()

# ==============================================================================
# 2. SOURCES DES DONNÉES
# ==============================================================================

st.header("2. Sources des données")

st.markdown("""
L'étude repose sur des données publiques issues de deux
jeux de données : le Baccalauréat et Parcoursup.

Les données sont initialement disponibles au format CSV.
""")

st.subheader("Baccalauréat")

st.markdown("""
- **Source :** data.gouv.fr
- [Le baccalauréat par académie](https://www.data.gouv.fr/explore/le-baccalaureat-par-academie)
- **Sessions étudiées :** 2024 et 2025.
""")

st.subheader("Parcoursup")

st.markdown("""
- **Source :** Ministère de l'Enseignement supérieur et de la Recherche.
- [Parcoursup — Session 2024](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-parcoursup_2024/view/)
- [Parcoursup — Session 2025](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-parcoursup/view/)

Les données concernent les vœux de poursuite d'études,
de réorientation et les propositions d'admission,
hors formations en apprentissage.
""")

st.divider()

# ==============================================================================
# 3. PÉRIMÈTRE DE L'ÉTUDE
# ==============================================================================

st.header("3. Périmètre de l'étude")

# Création de quatre colonnes pour présenter le périmètre
col1, col2, col3, col4 = st.columns(4)

col1.metric("Période", "2024-2025")
col2.metric("Région", "Hauts-de-France")
col3.metric("Académies", 2)
col4.metric("Voies du Bac", 3)

st.markdown("""
**Académies étudiées :** Lille et Amiens.

**Voies du baccalauréat :** générale, technologique et professionnelle.

Les données situées en dehors du périmètre retenu ont été exclues
afin de concentrer l'analyse sur les deux académies étudiées.
""")

st.divider()

# ==============================================================================
# 4. PRÉPARATION ET NETTOYAGE DES DONNÉES
# ==============================================================================

st.header("4. Préparation et nettoyage des données")

st.write("""
Le nettoyage des données a été réalisé avec Python
et la bibliothèque pandas.
""")

st.subheader("4.1. Baccalauréat")

# Présentation des principales étapes du nettoyage
st.markdown("""
- Sélection des sessions 2024 et 2025.
- Filtrage des académies de Lille et d'Amiens.
- Suppression des colonnes non nécessaires.
- Normalisation des noms de colonnes.
- Harmonisation des libellés des séries et des catégories.
- Vérification des types de données.
- Recherche des doublons et des valeurs manquantes.
- Contrôle de la cohérence des effectifs.
""")

# Présentation des résultats du nettoyage
col1, col2, col3 = st.columns(3)

col1.metric("Nombre de lignes", "1 286", "-41 931", delta_color="off")
col2.metric("Nombre de colonnes", 11, -11, delta_color="off")
col3.metric("Libellés de séries", 11, -12, delta_color="off")

st.caption("""
Données initiales : 43 217 lignes, 22 colonnes
et 23 libellés de séries sur le périmètre étudié.
""")
st.caption(
    "La diminution du nombre de lignes résulte "
    "principalement du filtrage géographique et temporel. "
    "Elle ne correspond pas à un nombre de lignes erronées."
)

st.info("""
L'harmonisation des séries facilite la comparaison entre
les deux années. Certains regroupements entraînent toutefois
une perte de granularité.
""")

st.subheader("4.2. Parcoursup")

st.write("""
Les données de 2024 et 2025 ont été nettoyées séparément
avant leur consolidation.
""")

# Présentation des principales étapes du nettoyage
st.markdown("""
- Sélection des variables utiles.
- Correction de certaines informations géographiques.
- Filtrage régional.
- Traitement des valeurs manquantes.
- Préparation des données pour leur consolidation et leur exploitation.
""")

# Présentation des résultats du nettoyage
st.table({
    "Année": [2024, 2025],
    "Taux initial de valeurs manquantes": ["9,06 %", "9,52 %"],
    "Taux après nettoyage": ["0,00 %", "0,00 %"]
})

# Précision sur l'interprétation des résultats
st.info("""
La diminution du taux de valeurs manquantes résulte de l'ensemble
des opérations de nettoyage, de sélection et de filtrage.

Elle ne signifie pas que chaque valeur manquante initiale
a été corrigée individuellement.
""")

st.divider()

# ==============================================================================
# 5. MODÉLISATION ET STOCKAGE
# ==============================================================================

st.header("5. Modélisation et stockage")

st.write("""
Les données ont été structurées dans une base de données
relationnelle afin de faciliter leur exploitation.
""")

# Présentation du nombre de tables
col1, col2, col3 = st.columns(3)

col1.metric("Tables Parcoursup", 11)
col2.metric("Table Baccalauréat", 1)
col3.metric("Total des tables", 12)

st.markdown("""
Les tables Parcoursup sont reliées à l'aide d'une clé composée :

- `cod_aff_form` : identifiant de la formation.
- `session` : année de la session.

La table Baccalauréat reste indépendante, car les deux sources
ne disposent pas d'un identifiant individuel commun.
""")

st.info("""
Les comparaisons entre le Baccalauréat et Parcoursup
sont donc réalisées à un niveau agrégé.
""")

st.subheader("Outils de stockage et d'exploitation")

st.markdown("""
- **PostgreSQL** : stockage initial des données.
- **DBeaver** : gestion de la base et exécution des requêtes SQL.
- **Snowflake** : nouvelle architecture d'accès aux données.
- **CSV** : chargement local des données dans Streamlit.
""")

st.divider()

# ==============================================================================
# 6. CONTRÔLES DE QUALITÉ
# ==============================================================================

st.header("6. Contrôles de qualité")

st.write("""
Plusieurs contrôles ont été réalisés afin de vérifier
la fiabilité et la cohérence des données.
""")

# Contrôles réalisés sur les données du Baccalauréat
with st.expander("Baccalauréat"):
    st.markdown("""
    - Le nombre de présents ne doit pas dépasser le nombre d'inscrits.
    - Le nombre d'admis ne doit pas dépasser le nombre de présents.
    - La somme des admis et des refusés doit correspondre au nombre de présents.
    """)

    st.success("Les 1 286 lignes finales respectent ces trois règles de cohérence.")

# Contrôles réalisés sur les données Parcoursup
with st.expander("Parcoursup"):
    st.markdown("""
    - Vérification des valeurs manquantes.
    - Recherche des doublons.
    - Vérification des clés de jointure.
    - Contrôle de la cohérence des effectifs.
    - Identification des valeurs atypiques et des anomalies.
    - Vérification de la cohérence des indicateurs calculés.
    """)

    st.info("""
Certaines valeurs atypiques ont été identifiées lors des analyses.

Par exemple, la formation FCIL - Classe passerelle BTS présente
des propositions d'admission malgré un nombre de vœux égal à zéro.

Dans ce cas, le ratio de propositions ne peut pas être calculé.
Ces situations doivent être prises en compte dans
l'interprétation des résultats.
""")

st.divider()

# ==============================================================================
# 7. DÉFINITION DES PRINCIPAUX INDICATEURS
# ==============================================================================

st.header("7. Définition des principaux indicateurs")

st.write("""
Les indicateurs suivants permettent de mesurer et de comparer
les résultats du Baccalauréat et de Parcoursup.
""")

# Présentation des indicateurs et de leurs méthodes de calcul
st.table({
    "Indicateur": [
        "Taux de réussite au Bac",
        "Taux d'échec au Bac",
        "Taux d'absentéisme",
        "Capacité d'accueil",
        "Nombre de vœux",
        "Tension",
        "Ratio de propositions",
        "Part des admissions en phase principale",
        "Part des admissions en phase complémentaire",
        "Taux de classement en phase principale"
    ],
    "Méthode de calcul": [
        "(Admis / Présents) × 100",
        "(Refusés / Présents) × 100",
        "((Inscrits - Présents) / Inscrits) × 100",
        "Somme des places proposées",
        "Somme des vœux enregistrés",
        "Nombre de vœux / Capacité d'accueil",
        "(Propositions / Vœux) × 100",
        "(Admis en phase principale / Total des admis) × 100",
        "(Admis en phase complémentaire / Total des admis) × 100",
        "(Candidats classés en PP / Candidats en PP) × 100"
    ]
})

st.subheader("Règles de calcul")

st.markdown("""
- Les taux globaux sont calculés à partir des sommes des effectifs
  et non à partir d'une simple moyenne des pourcentages.
- Les ratios dont le dénominateur est égal à zéro ne sont pas calculés.
- Pour la tension, les formations sans capacité exploitable sont
  exclues du numérateur et du dénominateur.
- Les écarts entre deux taux sont exprimés en points de pourcentage.
""")

st.divider()

# ==============================================================================
# 8. RESTITUTION DES RÉSULTATS
# ==============================================================================

st.header("8. Restitution des résultats")

st.markdown("""
Les résultats sont présentés dans une application interactive
développée avec Streamlit.

Les visualisations sont réalisées principalement avec Plotly
afin de faciliter la lecture, la comparaison et l'exploration
des données.

Le dashboard propose :

- Des indicateurs clés de performance (KPI).
- Des graphiques comparatifs.
- Des filtres interactifs.
- Des commentaires d'interprétation.
- Une exploration et un export des données.
""")

st.subheader("Charte graphique — Pigeon irisé")

st.markdown("""
Une charte graphique commune assure la cohérence visuelle
des différentes pages du dashboard.
""")

# Présentation visuelle des couleurs des académies
st.html("""
<div style="display:flex; flex-direction:column; gap:0.4rem;">
  <div><span style="color:#206C75; font-size:1.5rem; vertical-align:middle;">■</span> <strong>Lille</strong> — #206C75</div>
  <div><span style="color:#9474B4; font-size:1.5rem; vertical-align:middle;">■</span> <strong>Amiens</strong> — #9474B4</div>
</div>
""")

st.divider()

# ==============================================================================
# 9. LIMITES DE L'ÉTUDE ET POINTS DE VIGILANCE
# ==============================================================================

st.header("9. Limites de l'étude et points de vigilance")

st.subheader("9.1. Limites de l'étude")

with st.expander("Vœux, propositions et admissions"):
    st.markdown("""
    - Un candidat peut formuler plusieurs vœux.
    - Le nombre de vœux ne correspond pas au nombre de candidats uniques.
    - Une proposition d'admission n'est pas nécessairement acceptée.
    - Le nombre d'admis ne correspond pas nécessairement au nombre
      d'étudiants inscrits à la rentrée.
    """)

with st.expander("Absence de suivi individuel"):
    st.markdown("""
    - Les données du Bac et de Parcoursup ne permettent pas
      de suivre individuellement les candidats.
    - Tous les bacheliers ne poursuivent pas leurs études.
    - Tous les candidats Parcoursup ne sont pas des néobacheliers.
    """)

with st.expander("Mobilité géographique et motivations"):
    st.markdown("""
    - Les candidats peuvent postuler en dehors de leur académie d'origine.
    - Les motivations des candidats ne sont pas connues :
      proximité, transports, logement, coût des études,
      réputation des établissements, etc.
    """)

with st.expander("Comparabilité des formations"):
    st.markdown("""
    - L'offre de formation diffère selon les académies.
    - Certains intitulés de formations évoluent entre 2024 et 2025.
    - Des formations portant le même intitulé peuvent présenter
      des caractéristiques et des conditions d'accès différentes.
    """)

with st.expander("Profils et situation sociale"):
    st.markdown("""
    - Le statut de boursier ne représente que partiellement
      la situation sociale des candidats.
    - Les écarts observés selon les profils ne permettent pas
      d'établir directement une relation de cause à effet
      ou de démontrer une discrimination.
    """)

with st.expander("Interprétation des ratios"):
    st.markdown("""
    - Le ratio de propositions ne représente pas une probabilité
      individuelle d'admission.
    - Un nombre élevé de vœux par place indique une forte tension,
      mais ne permet pas de déterminer les chances individuelles
      d'admission.
    """)

with st.expander("Périmètre géographique et temporel"):
    st.markdown("""
    - L'étude concerne uniquement les académies de Lille et d'Amiens.
    - Les résultats ne sont pas nécessairement généralisables
      à l'échelle nationale.
    - L'analyse de deux années ne permet pas d'établir
      une tendance durable.
    """)

# Précautions méthodologiques communes aux analyses
st.subheader("9.2. Points de vigilance")

with st.expander("Calcul des indicateurs"):
    st.markdown("""
    - Distinguer les vœux, les candidats classés,
      les propositions et les admissions.
    - Vérifier les effectifs et les dénominateurs.
    - Éviter les divisions par zéro.
    - Privilégier les taux calculés à partir des sommes des effectifs.
    - Parler de taux de remplissage apparent et non
      de taux d'inscription définitif.
    """)

with st.expander("Comparaison des résultats"):
    st.markdown("""
    - Comparer les académies à formations comparables.
    - Tenir compte des capacités d'accueil.
    - Vérifier les changements d'intitulés entre les années.
    - Tenir compte des formations demandées lors
      des comparaisons par type de Bac.
    - Ne pas interpréter automatiquement un écart
      comme une relation de cause à effet.
    """)

with st.expander("Jointures et croisement des données"):
    st.markdown("""
    - Utiliser la clé composite (cod_aff_form, session)
      pour les jointures entre les tables Parcoursup.
    - Comparer les données Bac et Parcoursup à un niveau agrégé.
    - Ne pas établir de lien individuel entre les deux sources.
    """)

st.divider()

# ==============================================================================
# 10. CONCLUSION MÉTHODOLOGIQUE
# ==============================================================================

st.header("10. Conclusion méthodologique")

st.markdown("""
La démarche adoptée vise à garantir la cohérence,
la transparence et la reproductibilité des analyses.

Les différentes étapes du projet, de la préparation des données
à la restitution des résultats, sont documentées afin de faciliter
la compréhension et la reproduction des analyses.

Les résultats constituent un outil d'aide à la compréhension
et à la décision, dans le respect des limites des données disponibles.
""")

st.info("""
Les résultats doivent être interprétés en tenant compte
du périmètre de l'étude, des limites identifiées
et des précautions méthodologiques présentées sur cette page.
""")