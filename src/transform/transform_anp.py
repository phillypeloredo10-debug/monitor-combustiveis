import pandas as pd
import os

def load_clean_data():
    print("Carregando dados limpos...")
    df = pd.read_csv("data/clean/anp_precos_limpo.csv", parse_dates=["data_da_coleta"])
    df = df.dropna(subset=["produto", "valor_de_venda"])
    print("Linhas carregadas: " + str(len(df)))
    return df

def media_por_estado_produto(df):
    print("Calculando media por estado e produto...")
    resultado = (
        df.groupby(["estado___sigla", "produto"])["valor_de_venda"]
        .agg(["mean", "min", "max", "count"])
        .reset_index()
    )
    resultado.columns = ["estado", "produto", "preco_medio", "preco_min", "preco_max", "total_registros"]
    resultado["preco_medio"] = resultado["preco_medio"].round(3)
    resultado["preco_min"] = resultado["preco_min"].round(3)
    resultado["preco_max"] = resultado["preco_max"].round(3)
    return resultado

def media_por_regiao_produto(df):
    print("Calculando media por regiao e produto...")
    resultado = (
        df.groupby(["regiao___sigla", "produto"])["valor_de_venda"]
        .agg(["mean", "min", "max"])
        .reset_index()
    )
    resultado.columns = ["regiao", "produto", "preco_medio", "preco_min", "preco_max"]
    resultado["preco_medio"] = resultado["preco_medio"].round(3)
    resultado["preco_min"] = resultado["preco_min"].round(3)
    resultado["preco_max"] = resultado["preco_max"].round(3)
    return resultado

def evolucao_semanal(df):
    print("Calculando evolucao semanal de precos...")
    df = df.copy()
    df["semana"] = df["data_da_coleta"].dt.to_period("W").dt.start_time
    resultado = (
        df.groupby(["semana", "produto"])["valor_de_venda"]
        .mean()
        .reset_index()
    )
    resultado.columns = ["semana", "produto", "preco_medio"]
    resultado["preco_medio"] = resultado["preco_medio"].round(3)
    resultado = resultado.sort_values("semana")
    return resultado

if __name__ == "__main__":
    os.makedirs("data/transform", exist_ok=True)

    df = load_clean_data()

    estado_produto = media_por_estado_produto(df)
    estado_produto.to_csv("data/transform/media_estado_produto.csv", index=False)
    print("Salvo: data/transform/media_estado_produto.csv")
    print(estado_produto.head(10))

    print("")

    regiao_produto = media_por_regiao_produto(df)
    regiao_produto.to_csv("data/transform/media_regiao_produto.csv", index=False)
    print("Salvo: data/transform/media_regiao_produto.csv")
    print(regiao_produto)

    print("")

    evolucao = evolucao_semanal(df)
    evolucao.to_csv("data/transform/evolucao_semanal.csv", index=False)
    print("Salvo: data/transform/evolucao_semanal.csv")
    print(evolucao.head(10))

    print("")
    print("--- Transform concluido! ---")
    print("Arquivos gerados em data/transform/")
