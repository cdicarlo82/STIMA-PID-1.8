import streamlit as st
import pandas as pd
import re

@st.cache_data
def load_data():
    df = pd.read_excel('stima_p_id_pfd.xlsx')
    df['TIPO DI DOCUMENTO'] = df['TIPO DI DOCUMENTO'].str.strip().str.upper()
    df['TOOL UTILIZZATO'] = df['TOOL UTILIZZATO'].str.strip().str.capitalize()
    df['COMPLESSITA\''] = df['COMPLESSITA\''].apply(lambda x: re.sub(r'\s+', ' ', str(x).strip()).upper())
    return df

def normalize_input(tipo_doc, tool, complessita):
    tipo_doc = tipo_doc.strip().upper()
    tool = tool.strip().capitalize()
    complessita = re.sub(r'\s+', ' ', complessita.strip()).upper()
    return tipo_doc, tool, complessita

def lookup_ore(df, tipo_doc, tool, emissioni, complessita):
    tipo_doc, tool, complessita = normalize_input(tipo_doc, tool, complessita)
    filtro = (
        (df['TIPO DI DOCUMENTO'] == tipo_doc) &
        (df['TOOL UTILIZZATO'] == tool) &
        (df['NUMERO DI EMISSIONI'] == emissioni) &
        (df['COMPLESSITA\''] == complessita)
    )
    risultati = df.loc[filtro, 'ORE TOTALI']
    if len(risultati) == 1:
        return risultati.values[0]
    else:
        return None

COMPLESSITA_OPTIONS = [
    "SOLO DRAFTING STANDARD",
    "PARTENDO DA SEMILAVORATO",
    "PARTENDO DA ZERO",
    "SOLO DRAFTING P&ID COMPLESSO",
    "SOLO DRAFTING P&ID STANDARD",
    "GESTIONE + DRAFTING",
    "AS BUILT"
]

def main():
    st.title("Stima ore per PFD e P&ID")

    df = load_data()

    tipo_doc = st.selectbox("Tipo di documento", ["PFD", "P&ID"])

    tool = st.selectbox("Tool utilizzato", ["Autocad", "Microstation", "SmartPlant P&ID"])

    emissioni = st.slider("Numero di emissioni", 1, 5, 1)

    durata_progetto = st.number_input("Durata progetto (mesi)", min_value=1, max_value=60, value=6)

    if tipo_doc == "PFD":
        numero_pfd = st.number_input("Numero di PFD da realizzare", min_value=0, value=1)
        complessita = "SOLO DRAFTING STANDARD"  # fisso per PFD
    else:
        numero_p_id = st.number_input("Numero di P&ID da realizzare", min_value=0, value=1)
        complessita = st.selectbox("Complessità", COMPLESSITA_OPTIONS)

    if st.button("Calcola stima"):
        ore_unitarie = lookup_ore(df, tipo_doc, tool, emissioni, complessita)
        if ore_unitarie is None:
            st.error("Nessun dato trovato per i parametri selezionati.")
            return

        if tipo_doc == "PFD":
            ore_totali = ore_unitarie * numero_pfd
        else:
            ore_totali = ore_unitarie * numero_p_id

        st.success(f"Ore totali stimate: {ore_totali} ore")
        st.info(f"Stima calcolata su {emissioni} emissioni e complessità '{complessita}'.")

if __name__ == "__main__":
    main()
