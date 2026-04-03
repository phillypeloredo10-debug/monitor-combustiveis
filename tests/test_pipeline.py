import pytest
import pandas as pd
from sqlalchemy import create_engine, inspect
import os

DATABASE_URL = "sqlite:///data/monitor_combustiveis.db"

def test_conexao_banco():
    engine = create_engine(DATABASE_URL)
    conn = engine.connect()
    conn.close()
    assert True

def test_tabelas_existem():
    engine = create_engine(DATABASE_URL)
    inspector = inspect(engine)
    tabelas = inspector.get_table_names()
    assert "media_estado_produto" in tabelas
    assert "media_regiao_produto" in tabelas
    assert "evolucao_semanal" in tabelas

def test_media_estado_produto_nao_vazia():
    engine = create_engine(DATABASE_URL)
    df = pd.read_sql("SELECT * FROM media_estado_produto", engine)
    assert len(df) > 0
    assert "estado" in df.columns
    assert "produto" in df.columns
    assert "preco_medio" in df.columns

def test_media_regiao_produto_nao_vazia():
    engine = create_engine(DATABASE_URL)
    df = pd.read_sql("SELECT * FROM media_regiao_produto", engine)
    assert len(df) > 0
    assert "regiao" in df.columns
    assert "preco_medio" in df.columns

def test_precos_validos():
    engine = create_engine(DATABASE_URL)
    df = pd.read_sql("SELECT * FROM media_estado_produto", engine)
    assert df["preco_medio"].min() > 0
    assert df["preco_medio"].max() < 50

def test_evolucao_semanal_nao_vazia():
    engine = create_engine(DATABASE_URL)
    df = pd.read_sql("SELECT * FROM evolucao_semanal", engine)
    assert len(df) > 0
    assert "semana" in df.columns
    assert "produto" in df.columns
