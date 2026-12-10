import streamlit as st
from pathlib import Path
from html import escape

# ==============================================================================
# FONCTION DE CRÉATION DES CARTES KPI
# ==============================================================================

def carte_kpi(titre, valeur, icone, couleur, precision=""):
    st.html(f"""
        <div style="
            background-color: {couleur};
            border: 1px solid #CBD5DB;
            border-radius: 18px;
            padding: 24px;
            min-height: 200px;
            color: #203E48;
        ">
            <div style="
                font-size: 30px;
                margin-bottom: 16px;
            ">
                {icone}
            </div>

            <div style="
                font-size: 16px;
                font-weight: 600;
                margin-bottom: 20px;
            ">
                {escape(str(titre))}
            </div>

            <div style="
                font-size: 28px;
                font-weight: 700;
            ">
                {escape(str(valeur))}
            </div>

            <div style="
                font-size: 13px;
                margin-top: 12px;
            ">
                {escape(str(precision))}
            </div>
        </div>
    """)


# ==============================================================================
# PRÉSENTATION DE LA PAGE
# ==============================================================================

image_methodologie = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "images"
       / "methodologie.png"
)

if image_methodologie.is_file():
    st.image(
        str(image_methodologie),
        use_container_width=True
    )

st.title("Dans les coulisses de notre observatoire")

st.markdown(
    "Derrière chaque chiffre se cache une démarche rigoureuse. "
    "Découvrez comment nous avons transformé les données brutes "
    "en informations utiles à la prise de décision."
)

st.caption(
    "Académies de Lille et d'Amiens · Sessions 2024 et 2025"
)

st.divider()

# ==============================================================================
# 1. OBJECTIF DE L'ÉTUDE
# ==============================================================================

st.header("1. Notre mission")
st.markdown("""
Cette étude vise à mieux comprendre les résultats du baccalauréat,
l'offre de formation dans l'enseignement supérieur et les conditions
d'accès aux formations proposées sur Parcoursup.
""")

col1, col2, col3 = st.columns(3)

with col1:
    carte_kpi(
        "Notre première mission",
        "Identifier",
        "🔎",
        "#EDE8F2",
        "Les tensions et les disparités"
    )

with col2:
    carte_kpi(
        "Notre deuxième mission",
        "Comprendre",
        "📊",
        "#E4ECEE",
        "Les évolutions et les différences"
    )

with col3:
    carte_kpi(
        "Notre troisième mission",
        "Recommander",
        "🎯",
        "#E4ECE9",
        "Des pistes d'amélioration"
    )

st.markdown("""
Notre étude permet notamment d'identifier :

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

st.header("2. D'où viennent nos données ?")

st.markdown("""
L'étude repose sur des données publiques issues de deux
jeux de données : le Baccalauréat et Parcoursup.

Les données sont initialement disponibles au format CSV.
""")

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        st.subheader("🎓 Baccalauréat")

        st.markdown("""
        - **Source :** data.gouv.fr
        - [Le baccalauréat par académie](https://www.data.gouv.fr/explore/le-baccalaureat-par-academie)
        - **Sessions étudiées :** 2024 et 2025.
        """)

with col2:
    with st.container(border=True):
        st.subheader("🏛️ Parcoursup")

        st.markdown("""
        - **Source :** Ministère de l'Enseignement supérieur et de la Recherche.
        - [Parcoursup — Session 2024](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-parcoursup_2024/view/)
        - [Parcoursup — Session 2025](https://data.enseignementsup-recherche.gouv.fr/explore/assets/fr-esr-parcoursup/view/)
        """)

st.caption(
    "Les données Parcoursup concernent les vœux de poursuite "
    "d'études, de réorientation et les propositions d'admission, "
    "hors formations en apprentissage."
)

st.divider()

# ==============================================================================
# 3. PÉRIMÈTRE DE L'ÉTUDE
# ==============================================================================

st.header("3. Notre terrain d'étude")

st.caption(
    "Le périmètre retenu pour l'ensemble de notre observatoire."
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    carte_kpi(
        "Période",
        "2024-2025",
        "📅",
        "#EDE8F2"
    )

with col2:
    carte_kpi(
        "Région",
        "Hauts-de-France",
        "📍",
        "#E4ECE9"
    )

with col3:
    carte_kpi(
        "Académies",
        2,
        "🏛️",
        "#E4ECEE",
        "Lille et Amiens"
    )

with col4:
    carte_kpi(
        "Voies du Bac",
        3,
        "🎓",
        "#E4E8ED"
    )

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

st.header("4. Opération données propres")

st.markdown(
    "Avant de pouvoir analyser les données, il est nécessaire "
    "de les préparer, de les harmoniser et de vérifier leur cohérence."
)

st.caption(
    "Outils utilisés : Python et pandas."
)

# ------------------------------------------------------------------------------
# 4.1. BACCALAURÉAT
# ------------------------------------------------------------------------------

st.subheader("4.1. Baccalauréat : des données brutes aux données exploitables")

with st.expander("Découvrir les étapes du nettoyage"):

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

col1, col2, col3 = st.columns(3)

with col1:
    carte_kpi(
        "Nombre de lignes",
        "1 286",
        "📋",
        "#EDE8F2",
        "43 217 avant · −41 931 lignes"
    )

with col2:
    carte_kpi(
        "Nombre de colonnes",
        11,
        "📊",
        "#E4ECE9",
        "22 avant · −11 colonnes"
    )

with col3:
    carte_kpi(
        "Libellés de séries",
        11,
        "🎓",
        "#E4ECEE",
        "23 avant · −12 libellés"
    )

st.table({
    "Indicateur": [
        "Nombre de lignes",
        "Nombre de colonnes",
        "Libellés de séries sur le périmètre étudié"
    ],
    "Avant nettoyage": [
        "43 217",
        "22",
        "23"
    ],
    "Après nettoyage": [
        "1 286",
        "11",
        "11"
    ]
})

st.caption(
    "La diminution du nombre de lignes résulte principalement "
    "du filtrage géographique et temporel. Elle ne correspond "
    "pas à un nombre de lignes erronées."
)

st.info("""
💡 **Ce qu'il faut retenir :**

L'harmonisation des séries facilite la comparaison entre
les deux années. Certains regroupements entraînent toutefois
une perte de granularité.
""")

# ------------------------------------------------------------------------------
# 4.2. PARCOURSUP
# ------------------------------------------------------------------------------

st.subheader("4.2. Parcoursup : deux années, une base commune")

st.markdown("""
Les données de 2024 et 2025 ont été nettoyées séparément
avant leur consolidation.
""")

with st.expander("Découvrir les étapes du nettoyage"):

    st.markdown("""
    - Sélection des variables utiles.
    - Correction de certaines informations géographiques.
    - Filtrage régional.
    - Traitement des valeurs manquantes.
    - Préparation des données pour leur consolidation et leur exploitation.
    """)

col1, col2 = st.columns(2)

with col1:
    carte_kpi(
        "Valeurs manquantes après nettoyage — 2024",
        "0,00 %",
        "📋",
        "#E4E8ED",
        "9,06 % avant nettoyage"
    )

with col2:
    carte_kpi(
        "Valeurs manquantes après nettoyage — 2025",
        "0,00 %",
        "📋",
        "#EDE8F2",
        "9,52 % avant nettoyage"
    )

st.table({
    "Année": [2024, 2025],
    "Taux initial de valeurs manquantes": [
        "9,06 %",
        "9,52 %"
    ],
    "Taux après nettoyage": [
        "0,00 %",
        "0,00 %"
    ]
})

st.info("""
💡 **Ce qu'il faut retenir :**

La diminution du taux de valeurs manquantes résulte de l'ensemble
des opérations de nettoyage, de sélection et de filtrage.

Elle ne signifie pas que chaque valeur manquante initiale
a été corrigée individuellement.
""")

st.divider()

# ==============================================================================
# 5. MODÉLISATION ET STOCKAGE
# ==============================================================================

st.header("5. Dans les coulisses de notre base de données")

st.markdown("""
Les données ont été structurées dans une base de données
relationnelle afin de faciliter leur exploitation.
""")

col1, col2, col3 = st.columns(3)

with col1:
    carte_kpi(
        "Tables Parcoursup",
        11,
        "🏛️",
        "#EDE8F2"
    )

with col2:
    carte_kpi(
        "Table Baccalauréat",
        1,
        "🎓",
        "#E4ECE9"
    )

with col3:
    carte_kpi(
        "Total des tables",
        12,
        "🗄️",
        "#E4ECEE"
    )

st.subheader("Comment les données sont-elles reliées ?")

st.markdown("""
Les tables Parcoursup sont reliées à l'aide d'une clé composée :

- `cod_aff_form` : identifiant de la formation.
- `session` : année de la session.

La table Baccalauréat reste indépendante, car les deux sources
ne disposent pas d'un identifiant individuel commun.
""")

st.info("""
💡 **Ce qu'il faut retenir :**

Les comparaisons entre le Baccalauréat et Parcoursup
sont donc réalisées à un niveau agrégé.
""")

st.subheader("Notre boîte à outils")

col1, col2, col3, col4 = st.columns(4)

with col1:
    with st.container(border=True):
        st.markdown("**🐘 PostgreSQL**")
        st.write("Stockage initial des données.")

with col2:
    with st.container(border=True):
        st.markdown("**🗄️ DBeaver**")
        st.write("Gestion de la base et requêtes SQL.")

with col3:
    with st.container(border=True):
        st.markdown("**❄️ Snowflake**")
        st.write("Nouvelle architecture d'accès aux données.")

with col4:
    with st.container(border=True):
        st.markdown("**📁 CSV**")
        st.write("Chargement local des données dans Streamlit.")

st.divider()

# ==============================================================================
# 6. CONTRÔLES DE QUALITÉ
# ==============================================================================

st.header("6. Peut-on faire confiance à nos données ?")

st.markdown("""
Plusieurs contrôles ont été réalisés afin de vérifier
la fiabilité et la cohérence des données.
""")

with st.expander("🎓 Contrôles du Baccalauréat"):

    st.markdown("""
    - Le nombre de présents ne doit pas dépasser le nombre d'inscrits.
    - Le nombre d'admis ne doit pas dépasser le nombre de présents.
    - La somme des admis et des refusés doit correspondre au nombre de présents.
    """)

    st.success(
        "Les 1 286 lignes finales respectent "
        "ces trois règles de cohérence."
    )

with st.expander("🏛️ Contrôles de Parcoursup"):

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

st.header("7. Comprendre les chiffres")

st.markdown("""
Chaque indicateur répond à une question précise.
Retrouvez ici les méthodes de calcul utilisées dans notre observatoire.
""")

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

st.subheader("Les règles d'or de nos calculs")

st.markdown("""
- Les taux globaux sont calculés à partir des sommes des effectifs
  et non à partir d'une simple moyenne des pourcentages.
- Les ratios dont le dénominateur est égal à zéro ne sont pas calculés.
- Pour la tension, les formations sans capacité exploitable sont
  exclues du numérateur et du dénominateur.
- Les écarts entre deux taux sont exprimés en points de pourcentage.
""")

st.info("""
💡 **Ce qu'il faut retenir :**

Un indicateur doit toujours être interprété en fonction
de sa méthode de calcul et du périmètre étudié.
""")

st.divider()

# ==============================================================================
# 8. RESTITUTION DES RÉSULTATS
# ==============================================================================

st.header("8. Des données aux visualisations")

st.markdown("""
Les résultats sont présentés dans une application interactive
développée avec Streamlit.

Les visualisations sont réalisées principalement avec Plotly
afin de faciliter la lecture, la comparaison et l'exploration
des données.
""")

col1, col2, col3 = st.columns(3)

with col1:
    with st.container(border=True):
        st.markdown("**📊 Visualiser**")
        st.write(
            "Des indicateurs clés et des graphiques comparatifs."
        )

with col2:
    with st.container(border=True):
        st.markdown("**🔎 Explorer**")
        st.write(
            "Des filtres interactifs et des commentaires d'interprétation."
        )

with col3:
    with st.container(border=True):
        st.markdown("**📥 Exploiter**")
        st.write(
            "Une exploration et un export des données."
        )

st.subheader("Notre identité visuelle — Pigeon irisé")

st.markdown("""
Une charte graphique commune assure la cohérence visuelle
des différentes pages du dashboard.
""")

# ------------------------------------------------------------------------------
# COULEURS DES ACADÉMIES
# ------------------------------------------------------------------------------

st.markdown("**Les académies**")

st.html("""
<div style="display:flex; gap:12px; flex-wrap:wrap;">

    <div style="
        background:#206C75;
        color:white;
        padding:18px;
        border-radius:12px;
        flex:1;
        min-width:140px;
    ">
        <strong>Lille</strong><br>
        #206C75
    </div>

    <div style="
        background:#9474B4;
        color:white;
        padding:18px;
        border-radius:12px;
        flex:1;
        min-width:140px;
    ">
        <strong>Amiens</strong><br>
        #9474B4
    </div>

</div>
""")

# ------------------------------------------------------------------------------
# COULEURS DES ANNÉES
# ------------------------------------------------------------------------------

st.markdown("**Les années**")

st.html("""
<div style="display:flex; gap:12px; flex-wrap:wrap;">

    <div style="
        background:#454B56;
        color:white;
        padding:18px;
        border-radius:12px;
        flex:1;
        min-width:140px;
    ">
        <strong>2024</strong><br>
        #454B56
    </div>

    <div style="
        background:#C34E83;
        color:white;
        padding:18px;
        border-radius:12px;
        flex:1;
        min-width:140px;
    ">
        <strong>2025</strong><br>
        #C34E83
    </div>

</div>
""")

# ------------------------------------------------------------------------------
# COULEURS DES VOIES DU BAC
# ------------------------------------------------------------------------------

st.markdown("**Les voies du baccalauréat**")

st.html("""
<div style="display:flex; gap:12px; flex-wrap:wrap;">

    <div style="
        background:#456BA8;
        color:white;
        padding:18px;
        border-radius:12px;
        flex:1;
        min-width:140px;
    ">
        <strong>Générale</strong><br>
        #456BA8
    </div>

    <div style="
        background:#C58B45;
        color:#203E48;
        padding:18px;
        border-radius:12px;
        flex:1;
        min-width:140px;
    ">
        <strong>Technologique</strong><br>
        #C58B45
    </div>

    <div style="
        background:#398F83;
        color:white;
        padding:18px;
        border-radius:12px;
        flex:1;
        min-width:140px;
    ">
        <strong>Professionnelle</strong><br>
        #398F83
    </div>

</div>
""")

st.divider()

# ==============================================================================
# 9. LIMITES DE L'ÉTUDE ET POINTS DE VIGILANCE
# ==============================================================================

st.header("9. Ce que les données ne nous disent pas")

st.markdown("""
Les données permettent de mieux comprendre certaines situations,
mais elles ne permettent pas de répondre à toutes les questions.

Connaître les limites de notre étude est indispensable
pour prendre des décisions éclairées.
""")

st.subheader("9.1. Les limites de notre étude")

with st.expander("📋 Vœux, propositions et admissions"):

    st.markdown("""
    - Un candidat peut formuler plusieurs vœux.
    - Le nombre de vœux ne correspond pas au nombre de candidats uniques.
    - Une proposition d'admission n'est pas nécessairement acceptée.
    - Le nombre d'admis ne correspond pas nécessairement au nombre
      d'étudiants inscrits à la rentrée.
    """)

with st.expander("👤 Absence de suivi individuel"):

    st.markdown("""
    - Les données du Bac et de Parcoursup ne permettent pas
      de suivre individuellement les candidats.
    - Tous les bacheliers ne poursuivent pas leurs études.
    - Tous les candidats Parcoursup ne sont pas des néobacheliers.
    """)

with st.expander("📍 Mobilité géographique et motivations"):

    st.markdown("""
    - Les candidats peuvent postuler en dehors de leur académie d'origine.
    - Les motivations des candidats ne sont pas connues :
      proximité, transports, logement, coût des études,
      réputation des établissements, etc.
    """)

with st.expander("🏛️ Comparabilité des formations"):

    st.markdown("""
    - L'offre de formation diffère selon les académies.
    - Certains intitulés de formations évoluent entre 2024 et 2025.
    - Des formations portant le même intitulé peuvent présenter
      des caractéristiques et des conditions d'accès différentes.
    """)

with st.expander("⚖️ Profils et situation sociale"):

    st.markdown("""
    - Le statut de boursier ne représente que partiellement
      la situation sociale des candidats.
    - Les écarts observés selon les profils ne permettent pas
      d'établir directement une relation de cause à effet
      ou de démontrer une discrimination.
    """)

with st.expander("📊 Interprétation des ratios"):

    st.markdown("""
    - Le ratio de propositions ne représente pas une probabilité
      individuelle d'admission.
    - Un nombre élevé de vœux par place indique une forte tension,
      mais ne permet pas de déterminer les chances individuelles
      d'admission.
    """)

with st.expander("📅 Périmètre géographique et temporel"):

    st.markdown("""
    - L'étude concerne uniquement les académies de Lille et d'Amiens.
    - Les résultats ne sont pas nécessairement généralisables
      à l'échelle nationale.
    - L'analyse de deux années ne permet pas d'établir
      une tendance durable.
    """)

st.subheader("9.2. Nos points de vigilance")

with st.expander("🧮 Calcul des indicateurs"):

    st.markdown("""
    - Distinguer les vœux, les candidats classés,
      les propositions et les admissions.
    - Vérifier les effectifs et les dénominateurs.
    - Éviter les divisions par zéro.
    - Privilégier les taux calculés à partir des sommes des effectifs.
    - Parler de taux de remplissage apparent et non
      de taux d'inscription définitif.
    """)

with st.expander("🔎 Comparaison des résultats"):

    st.markdown("""
    - Comparer les académies à formations comparables.
    - Tenir compte des capacités d'accueil.
    - Vérifier les changements d'intitulés entre les années.
    - Tenir compte des formations demandées lors
      des comparaisons par type de Bac.
    - Ne pas interpréter automatiquement un écart
      comme une relation de cause à effet.
    """)

with st.expander("🔗 Jointures et croisement des données"):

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

st.header("10. Observer aujourd'hui pour mieux décider demain")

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
💡 **Ce qu'il faut retenir :**

Les résultats doivent être interprétés en tenant compte
du périmètre de l'étude, des limites identifiées
et des précautions méthodologiques présentées sur cette page.
""")

st.html("""
<div style="
    background-color:#203E48;
    color:white;
    padding:35px;
    border-radius:18px;
    text-align:center;
    margin-top:25px;
">
    <div style="font-size:30px; margin-bottom:15px;">
        🎯
    </div>

    <div style="font-size:24px; font-weight:700;">
        Observer. Comprendre. Agir.
    </div>

    <div style="font-size:16px; margin-top:15px;">
        Des données au service de meilleures décisions.
    </div>

    <div style="font-size:13px; margin-top:20px; opacity:0.8;">
        CLOSE-KNIT HEROES
    </div>
</div>
""")