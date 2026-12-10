import streamlit as st
from pathlib import Path
from html import escape

# ==============================================================================
# PRÉSENTATION DE LA PAGE
# ==============================================================================

image_exploration = (
    Path(__file__).resolve().parents[1]
    / "assets"
    / "images"
    / "exploration.jpg"
)

if image_exploration.is_file():
    st.image(str(image_exploration), use_container_width=True)
    from pathlib import Path


st.title("Les données à portée de main")

st.markdown(
    "Derrière chaque graphique se cachent des données. "
    "Explorez les informations qui alimentent notre observatoire "
    "et retrouvez les chiffres selon vos propres critères."
)

st.caption(
    "Académies de Lille et d'Amiens · Sessions 2024 et 2025"
)

st.divider()

# ==============================================================================
# SÉLECTION DU JEU DE DONNÉES
# ==============================================================================

st.subheader("🔎 À vous d'explorer")

choix = st.selectbox(
    "Jeu de données à afficher",
    ["Baccalauréat", "Parcoursup"],
)

# Récupération des données filtrées

if choix == "Baccalauréat":
    df = st.session_state["df_bac_filtre"].copy()
else:
    df = st.session_state["df_pcs_filtre"].copy()

# Suppression des colonnes entièrement vides

df = df.dropna(axis=1, how="all")

# ==============================================================================
# CARTES KPI
# ==============================================================================

def carte_kpi(titre, valeur, icone, couleur):
    st.html(f"""
        <div style="
            background-color: {couleur};
            border: 1px solid #CBD5DB;
            border-radius: 18px;
            padding: 24px;
            min-height: 190px;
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
        </div>
    """)


st.subheader("Votre sélection en un coup d'œil")

st.caption(
    "Les indicateurs évoluent selon les filtres sélectionnés."
)

col1, col2, col3 = st.columns(3)

with col1:
    carte_kpi(
        "Jeu de données",
        choix,
        "📚",
        "#EDE8F2"
    )

with col2:
    carte_kpi(
        "Nombre de lignes",
        f"{len(df):,}".replace(",", " "),
        "📋",
        "#E4ECE9"
    )

with col3:
    carte_kpi(
        "Nombre de colonnes",
        len(df.columns),
        "📊",
        "#E4ECEE"
    )

st.divider()

# ==============================================================================
# EXPLORATION DU TABLEAU
# ==============================================================================

st.subheader("Plongez au cœur des données")

st.markdown(
    "Retrouvez les données correspondant au périmètre sélectionné. "
    "Vous pouvez consulter et trier les informations directement "
    "dans le tableau."
)

st.dataframe(
    df,
    hide_index=True,
    width="stretch"
)

st.info(
    "💡 **Le saviez-vous ?** "
    "Les données affichées dans ce tableau sont les données "
    "préparées qui alimentent les analyses de notre observatoire. "
    "Elles évoluent selon les filtres sélectionnés."
)

st.divider()

# ==============================================================================
# EXPORT DES DONNÉES
# ==============================================================================

st.subheader("📥 Emportez les données avec vous")

st.markdown(
    "Téléchargez votre sélection au format CSV pour poursuivre "
    "vos propres analyses dans Excel, Python ou un autre outil."
)

st.download_button(
    label="Télécharger les données filtrées (CSV)",
    data=df.to_csv(
        index=False,
        sep=";"
    ).encode("utf-8-sig"),
    file_name=f"{choix}_filtre.csv",
    mime="text/csv",
)

st.caption(
    "Le fichier exporté correspond aux données actuellement affichées."
)