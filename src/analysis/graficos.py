import os
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
from dotenv import load_dotenv
from datetime import datetime

# Carregando as variáveis de segurança
load_dotenv()

def plotar_grafico_ativo(ativo="PETR4.SA"):
    print(f"--- Gerando Gráfico Visual para {ativo} ---")

    # Conexão com o banco de dados
    user = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    host = os.getenv("DB_HOST")
    port = os.getenv("DB_PORT")
    name = os.getenv("DB_NAME")
    
    string_conexao = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{name}"
    engine = create_engine(string_conexao)

    # Leitura: Buscando os dados já processados pela inteligência
    query = f"SELECT * FROM analise_tecnica WHERE ticker = '{ativo}' ORDER BY data_pregao ASC;"
    df = pd.read_sql(query, con=engine)

    if df.empty:
        print(f"Nenhuma dado encontrado para {ativo}.")
        return
    
    # Preparando o CANVAS
    # A figura vai ter 12 polegadas de largura e 6 de altura
    plt.figure(figsize = (12, 6))

    # Desenhando as linhas continuas (plot)
    plt.plot(df['data_pregao'], df['preco_fechamento'], label='Preço de Fechamento', color='blue', marker='o', alpha=0.5)

    # Linha da Média Móvel
    plt.plot(df['data_pregao'], df['media_movel_3d'], label='Média Móvel (3d)', color='orange', linestyle='--')

    # Desenhando os Marcadores de Sinais (scatter)
    # Filtrando na tabela apenas os dias em que o sinal foi "Comprar"
    compras = df[df['sinal_recomendado'] == 'COMPRAR']
    # Marcador '^'
    plt.scatter(compras['data_pregao'], compras['preco_fechamento'], marker='^', color='green', s=150, label='Sinal de Compra', zorder=5)

    # Filtrando na tabela apenas os dias em que o sinal foi "Vender"
    vendas= df[df['sinal_recomendado'] == 'VENDER']
    # Marcador 'v'
    plt.scatter(vendas['data_pregao'], vendas['preco_fechamento'], marker='v', color='red', s=150, label='Sinal de Venda', zorder=5)

    # Acabamentos visuais
    plt.title(f'Análise de Tendências e Sinais - {ativo}', fontsize=16)
    plt.xlabel('Data do Pregão', fontsize=12)
    plt.ylabel('Preço (R$)', fontsize=12)
    plt.legend(loc='best') # O python escolhe o melhor lugar para a legenda
    plt.grid(True, linestyle=':', alpha=0.7) # Adiciona uma grade de fundo

    # Rotaciona as datas no eixo X em 45 graus para os textos não se atropelarem
    plt.xticks(rotation=45)
    plt.tight_layout() # Ajusta as margens automaticamente para caber tudo

    # Exportação automática 
    os.makedirs('relatorios', exist_ok=True)

    # Pegando a data de hoje para o arquivo
    data_hoje = datetime.now().strftime('%Y-%m-%d')

    # Trocand oo ponto do ticker por um underline para não bugar a extensão do arquivo
    nome_arquivo = f"relatorios/tendencias_{ativo.replace('.', '_')}_{data_hoje}.png"

    # Salvando a imagem em alta resolução e fecha o Canvas
    plt.savefig(nome_arquivo, dpi=300)
    plt.close() # IMPORTANTE para limpar a memória RAM e não sobrepor o próximo gráfico

    print(f"Gráfico exportado com sucesso: {nome_arquivo}")


if __name__ == "__main__":
    plotar_grafico_ativo("PETR4.SA")