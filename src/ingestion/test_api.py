import os
import yfinance as yf
import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env para a memória do script
load_dotenv()

def buscar_multiplos_ativos(lista_tickers, periodo="5d"):
    print(f"Baixando histórico de: {', '.join(lista_tickers)}")
    dados_historicos = yf.download(lista_tickers, period=periodo)
    
    # Isolamos os preços de fechamento (Formato Largo)
    tabela_larga = dados_historicos['Close']
    return tabela_larga

def salvar_no_banco(df_largo):
    print("\n--- Iniciando Processo de Carga no Banco de Dados ---")
    
    # 1. PASSO DE MODELAGEM: Transformar o formato "Largo" em "Longo"
    # Resetamos o índice para a 'Date' virar uma coluna comum antes do melt
    df_resetado = df_largo.reset_index()
    
    # O método 'melt' gira a tabela: fixa a Data e transforma as colunas das empresas em linhas
    df_longo = df_resetado.melt(id_vars=['Date'], var_name='ticker', value_name='preco_fechamento')
    
    # Renomeamos as colunas para o padrão do banco (letras minúsculas e sem pontos)
    df_longo = df_longo.rename(columns={'Date': 'data_pregao'})
    
    print("\nDados formatados prontos para o Banco (Formato Longo):")
    print(df_longo.head(10)) # Mostra as 10 primeiras linhas do resultado final
    
    # 2. CONEXÃO: Buscando as credenciais do arquivo .env
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT")
    name = os.getenv("DB_NAME")
    
    # Criamos a String de Conexão no padrão do SQLAlchemy
    # Formato: postgresql+psycopg2://usuario:senha@servidor:porta/nome_do_banco
    string_conexao = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}"
    
    # Criamos o motor de conexão (Engine)
    engine = create_engine(string_conexao)

    # Criando Filtro Incremental
    try:
        # Pergunta ao banco de dados qual é a maior (a mais recente) já registrada
        query = "SELECT MAX(data_pregao) FROM cotacoes_historicas;"
        ultima_data_banco = pd.read_sql(query, con=engine).iloc[0, 0]

        if ultima_data_banco is not None:
            # Padronizando o formato de data com o do Pandas
            ultima_data_banco = pd.to_datetime(ultima_data_banco)
            print(f"Ultima data no Banco:{ultima_data_banco.date()}. Filtrando dados novos...")

            # Filtrando a tabela e mantendo apenas as linhas com datas maiores que as anteriores
            df_longo = df_longo[df_longo['data_pregao'] > ultima_data_banco]

        else:
            print("A tabela está vazia no Banco. Faremos a carga inicial.")
    except Exception as e:
        print("Tabela não encontrada no banco. Faremos a carga inicial.")

    # Validação causa e efeito. Se a tabela não tem nada novo para inserir
    if df_longo.empty:
        print("Nenhum dado novo para inserir. O seu banco já está atualizado!")
        return
    
    print(f"Injetando {len(df_longo)} linhas novas no banco...")


    # 3. CARGA: Injeta o DataFrame diretamente dentro do PostgreSQL
    # 'if_exists=replace' diz: se a tabela já existir, substitua; se não existir, crie do zero.
    df_longo.to_sql(name='cotacoes_historicas', con=engine, if_exists='append', index=False)
    
    print("\n Sucesso absoluto! Dados injetados com segurança no PostgreSQL.")

if __name__ == "__main__":
    ativos_carteira = ["PETR4.SA", "VALE3.SA", "ITUB4.SA", "WEGE3.SA"]
    
    # Passo 1: Extração
    dados_extraidos = buscar_multiplos_ativos(ativos_carteira)
    
    # Passo 2: Transformação e Carga
    salvar_no_banco(dados_extraidos)

