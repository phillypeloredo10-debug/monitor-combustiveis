import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

DATABASE_URL = "sqlite:///data/monitor_combustiveis.db"
engine = create_engine(DATABASE_URL)

st.set_page_config(page_title="Monitor de Combustiveis", layout="wide")
st.title("Monitor de Precos de Combustiveis - ANP")

st.sidebar.header("Filtros")

media_estado = pd.read_sql("SELECT * FROM media_estado_produto", engine)
media_regiao = pd.read_sql("SELECT * FROM media_regiao_produto", engine)
evolucao = pd.read_sql("SELECT * FROM evolucao_semanal", engine)

produtos = media_estado["produto"].unique().tolist()
produto_selecionado = st.sidebar.selectbox("Produto", produtos)

st.header("Preco Medio por Estado")
df_estado = media_estado[media_estado["produto"] == produto_selecionado]
df_estado = df_estado.sort_values("preco_medio", ascending=False)
st.bar_chart(df_estado.set_index("estado")["preco_medio"])
st.dataframe(df_estado)

st.header("Preco Medio por Regiao")
df_regiao = media_regiao[media_regiao["produto"] == produto_selecionado]
st.bar_chart(df_regiao.set_index("regiao")["preco_medio"])
st.dataframe(df_regiao)

st.header("Evolucao Semanal de Precos")
df_evolucao = evolucao[evolucao["produto"] == produto_selecionado]
df_evolucao = df_evolucao.sort_values("semana")
st.line_chart(df_evolucao.set_index("semana")["preco_medio"])
st.dataframe(df_evolucao)

st.caption("Fonte: ANP - Agencia Nacional do Petroleo")
