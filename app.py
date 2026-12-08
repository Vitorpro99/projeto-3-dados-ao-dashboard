import streamlit as st

st.set_page_config(page_title="Dashboard SRAG", layout="wide")
st.title("Dashboard SRAG")

st.selectbox("Período", ["Todos"])

col1, col2, col3 = st.columns(3)
col1.metric("Registros", "—")
col2.metric("Óbitos", "—")
col3.metric("Estados", "—")

st.subheader("Evolução dos registros")
st.info("Gráfico será adicionado aqui.")
