import streamlit as st

st.title("Exploration des données")

st.write("Consultez les données selon les filtres sélectionnés.")

# Sélection du jeu de données
choix = st.selectbox(
    "Jeu de données à afficher",
    ["Baccalauréat", "Parcoursup"],
)

# Récupération des données filtrées
if choix == "Baccalauréat":
    df = st.session_state["df_bac_filtre"]
else:
    df = st.session_state["df_pcs_filtre"]

# Suppression des colonnes entièrement vides
df = df.dropna(axis=1, how="all")

# Affichage du nombre de lignes et de colonnes
col1, col2 = st.columns(2)

col1.metric("Nombre de lignes", len(df))
col2.metric("Nombre de colonnes", len(df.columns))

# Affichage du tableau
st.dataframe(df, hide_index=True)

# Téléchargement des données filtrées
st.download_button(
    label="Télécharger les données filtrées (CSV)",
    data=df.to_csv(index=False, sep=";").encode("utf-8-sig"),
    file_name=f"{choix}_filtre.csv",
    mime="text/csv",
)
