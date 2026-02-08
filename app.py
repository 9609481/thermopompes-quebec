import streamlit as st
import pandas as pd

# Configuration de la page
st.set_page_config(page_title="Thermopompes Hydro-Québec", layout="wide")

st.title("🏡 Explorateur de Thermopompes Admissibles")
st.markdown("Recherchez et filtrez les modèles admissibles aux subventions.")

# Chargement des données (avec cache pour la rapidité)
@st.cache_data
def load_data():
    file_path = "donnees_thermopompes_final.xlsx"
    # On relit l'Excel. Attention, la colonne lien contient le texte "Voir sur Google"
    # dans l'Excel formaté, mais le lien est un hyperlien. 
    # Pour le web, on recrée le lien propre depuis les données brutes si besoin,
    # ou on laisse Pandas gérer. Ici, on va simplifier :
    # On recrée le lien car Pandas ne lit pas toujours les hyperliens Excel par défaut.
    df = pd.read_excel(file_path)
    
    # On recrée les liens cliquables proprement pour le web
    df["Lien Recherche"] = df.apply(
        lambda x: f"https://www.google.com/search?q={x['Marque']}+{x['Modèle Extérieur']}", axis=1
    )
    return df

try:
    df = load_data()

    # Filtres latéraux
    st.sidebar.header("Filtres")
    marques = st.sidebar.multiselect("Marque", options=df["Marque"].unique())
    puissance_min = st.sidebar.slider("Puissance Min (BTU)", 
                                      int(df["Puissance (-8°C BTU)"].min()), 
                                      int(df["Puissance (-8°C BTU)"].max()), 
                                      0)

    # Application des filtres
    df_filtered = df.copy()
    if marques:
        df_filtered = df_filtered[df_filtered["Marque"].isin(marques)]
    
    df_filtered = df_filtered[df_filtered["Puissance (-8°C BTU)"] >= puissance_min]

    # Affichage du tableau interactif
    st.data_editor(
        df_filtered,
        column_config={
            "Lien Recherche": st.column_config.LinkColumn(
                "Lien Web", 
                display_text="🔍 Google"
            ),
            "Aide ($)": st.column_config.NumberColumn(
                "Aide Financière",
                format="$%d"
            ),
            "Puissance (-8°C BTU)": st.column_config.NumberColumn(
                "Puissance (-8°C)",
                format="%d BTU"
            )
        },
        hide_index=True,
        use_container_width=True,
        height=800
    )
    
    st.caption(f"{len(df_filtered)} modèles trouvés.")

except FileNotFoundError:
    st.error("⚠️ Fichier Excel introuvable. Veuillez d'abord lancer 'main.py' !")