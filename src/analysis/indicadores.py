import os
import pandas as pd
import numpy as np
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Carregando as senhas do arquivo .env
load_dotenv()

def conectar_banco():
    # Criando a ponte de leitura com o banco de dados
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT")
    name = os.getenv("DB_NAME")

    string_conexao = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}"
    return create_engine(string_conexao)

def calcular_indicadores():
    print("--- Iniciando Motor de Análise ---")
    engine = conectar_banco()

    # 1. Leitura : O pandas executa um comando SQL nativo para puxar os dados
    # Vou ordenar por ação e por data para garantir que a linha do tempo fique correta
    query_sql = "SELECT * FROM cotacoes_historicas ORDER BY ticker, data_pregao ASC;"
    df_historico = pd.read_sql(query_sql, con=engine)

    print(f"Suceso! {len(df_historico)} linhas carregadas da base de dados.\n")

    # 2. Cálculo: Calculando a média móvel simples de 3 dias (SMA)
    # - o groupby('ticker') separa os cálculos por empresa (para não misturar)
    # - ['preco_fechamento']: A coluna que servirá como base matemática
    # - transform(...): Aplica a regra de janela móvel (rolling) e média (mean)
    df_historico['media_movel_3d'] = df_historico.groupby('ticker')['preco_fechamento'].transform(
        lambda x: x.rolling(3).mean()
        )
    
    # 3. Adicionando os sinais recomendados
    df_historico['sinal_recomendado'] = np.where(
        df_historico['preco_fechamento'] > df_historico['media_movel_3d'], 'COMPRAR',
        np.where(df_historico['preco_fechamento'] < df_historico['media_movel_3d'], 'VENDER', 'AGUARDAR')
    )
    print("Dados enriquecidos com Indicadores (Amostra das últimas 15 linhas):")
    # Selecionando apenas as colunas que importam para ficar mais limpo na tela
    tabela_final = df_historico[['data_pregao', 'ticker', 'preco_fechamento', 'media_movel_3d', 'sinal_recomendado']]
    print(tabela_final.tail(15))

    # Guardando sinais de Trading
    print("\nGuardando os sinais de Trading no banco de dados...")

    # Vou utilizar o mesmo engine para criar uma nova tabela chamada Analise Tecnica
    tabela_final.to_sql(name='analise_tecnica', con=engine, if_exists='replace', index=False)

    print("Sucesso! A Tabela Analise Tecnica foi criada no PostgreSQL")

if __name__ == "__main__":
    calcular_indicadores()

    