import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

def load_to_supabase():
    print("Conectando ao banco de dados...")
    engine = create_engine(DATABASE_URL)

    print("Carregando dados transformados...")
    media_estado = pd.read_csv("data/transform/media_estado_produto.csv")
    media_regiao = pd.read_csv("data/transform/media_regiao_produto.csv")
    evolucao = pd.read_csv("data/transform/evolucao_semanal.csv")

    print("Enviando media_estado_produto...")
    media_estado.to_sql("media_estado_produto", engine, if_exists="replace", index=False)
    print("Enviado: " + str(len(media_estado)) + " linhas")

    print("Enviando media_regiao_produto...")
    media_regiao.to_sql("media_regiao_produto", engine, if_exists="replace", index=False)
    print("Enviado: " + str(len(media_regiao)) + " linhas")

    print("Enviando evolucao_semanal...")
    evolucao.to_sql("evolucao_semanal", engine, if_exists="replace", index=False)
    print("Enviado: " + str(len(evolucao)) + " linhas")

    print("")
    print("--- Load concluido! ---")
    print("Banco de dados: data/monitor_combustiveis.db")

if __name__ == "__main__":
    load_to_supabase()
