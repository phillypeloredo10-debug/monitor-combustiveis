import requests
import pandas as pd
import os
from io import StringIO
from dotenv import load_dotenv
from bs4 import BeautifulSoup

load_dotenv()

ANP_PAGE = "https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis"

def find_csv_url():
    print("Buscando link do CSV mais recente na pagina da ANP...")
    response = requests.get(ANP_PAGE, timeout=60)
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    links = []
    for link in soup.find_all("a", href=True):
        href = link["href"]
        if href.endswith(".csv") and "ca-" in href:
            links.append(href)
    if not links:
        return None
    links.sort(reverse=True)
    url = links[0]
    print("Link encontrado: " + url)
    return url

def download_anp_data():
    print("Baixando dados da ANP...")
    try:
        url = find_csv_url()
        if url is None:
            raise Exception("Nenhum CSV encontrado na pagina da ANP")
        print("Aguarde, baixando arquivo...")
        response = requests.get(url, timeout=300, stream=True)
        response.raise_for_status()
        chunks = []
        total = 0
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                chunks.append(chunk)
                total += len(chunk)
                print("Baixado: " + str(round(total / 1024 / 1024, 1)) + " MB", end="\r")
        print("")
        print("Download concluido!")
        return b"".join(chunks)
    except Exception as e:
        print("Falhou: " + str(e))
        print("Usando dados de exemplo.")
        return None

def create_sample_data():
    data = {
        "regiao_sigla": ["NE","NE","NE","SE","SE","SE","S","S","S","NE"],
        "estado_sigla": ["PE","PE","PE","SP","SP","SP","PR","PR","PR","PE"],
        "municipio": ["RECIFE","RECIFE","RECIFE","SAO PAULO","SAO PAULO","SAO PAULO","CURITIBA","CURITIBA","CURITIBA","RECIFE"],
        "revenda": ["POSTO A","POSTO B","POSTO C","POSTO D","POSTO E","POSTO F","POSTO G","POSTO H","POSTO I","POSTO J"],
        "cnpj_da_revenda": ["11111111000101","22222222000102","33333333000103","44444444000104","55555555000105","66666666000106","77777777000107","88888888000108","99999999000109","10101010000110"],
        "produto": ["GASOLINA COMUM","ETANOL","GASOLINA COMUM","GASOLINA COMUM","ETANOL","GASOLINA COMUM","ETANOL","GASOLINA COMUM","ETANOL","ETANOL"],
        "data_da_coleta": ["01/03/2025","01/03/2025","08/03/2025","01/03/2025","01/03/2025","08/03/2025","01/03/2025","08/03/2025","08/03/2025","08/03/2025"],
        "valor_de_venda": [5.89,3.99,5.79,6.15,4.29,6.09,5.69,5.75,3.89,3.92],
        "valor_de_compra": [5.10,3.20,5.10,5.30,3.50,5.30,4.90,4.95,3.10,3.15],
        "unidade_de_medida": ["R$/l","R$/l","R$/l","R$/l","R$/l","R$/l","R$/l","R$/l","R$/l","R$/l"],
        "bandeira": ["BRANCA","SHELL","IPIRANGA","BR","BRANCA","SHELL","IPIRANGA","BR","BRANCA","SHELL"],
    }
    return pd.DataFrame(data)

def clean_anp_data(raw_content=None):
    print("Limpando dados...")
    if raw_content is not None:
        try:
            text = raw_content.decode("latin-1")
            df = pd.read_csv(StringIO(text), sep=";", decimal=",")
        except Exception:
            text = raw_content.decode("utf-8")
            df = pd.read_csv(StringIO(text), sep=";", decimal=",")
    else:
        df = create_sample_data()

    df.columns = (
        df.columns.str.strip().str.lower()
        .str.replace(" ", "_").str.replace("-", "_")
        .str.normalize("NFKD")
        .str.encode("ascii", errors="ignore")
        .str.decode("ascii")
    )

    if "data_da_coleta" in df.columns:
        df["data_da_coleta"] = pd.to_datetime(
            df["data_da_coleta"], format="%d/%m/%Y", errors="coerce"
        )

    for col in ["valor_de_venda", "valor_de_compra"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(how="all")
    print("Dados limpos: " + str(len(df)) + " linhas, " + str(len(df.columns)) + " colunas")
    return df

if __name__ == "__main__":
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/clean", exist_ok=True)

    raw_content = download_anp_data()

    if raw_content is not None:
        with open("data/raw/anp_precos.csv", "wb") as f:
            f.write(raw_content)
        print("Arquivo bruto salvo em: data/raw/anp_precos.csv")

    df = clean_anp_data(raw_content)

    df.to_csv("data/clean/anp_precos_limpo.csv", index=False)
    print("Arquivo limpo salvo em: data/clean/anp_precos_limpo.csv")

    print("")
    print("--- Resumo ---")
    print("Linhas: " + str(len(df)))
    if "data_da_coleta" in df.columns:
        print("Periodo: " + str(df["data_da_coleta"].min()) + " a " + str(df["data_da_coleta"].max()))
    if "produto" in df.columns:
        print("Produtos: " + str(df["produto"].unique()))
    print("")
    print(df.head(20))
