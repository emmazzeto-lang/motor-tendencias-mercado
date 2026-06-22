from src.ingestion.test_api import buscar_multiplos_ativos, salvar_no_banco
from src.analysis.indicadores import calcular_indicadores
from src.analysis.graficos import plotar_grafico_ativo

def executar_pipeline():
    print ("==========================================")
    print (" INICIANDO MOTOR DE TENDÊNCIAS FINANCEIRO ")
    print ("==========================================")

    # Definindo a carteira centralizada aqui 
    ativos_carteira = ["PETR4.SA", "VALE3.SA", "ITUB4.SA", "WEGE3.SA"]

    # Executando a Ingestão e a Carga Incremental
    dados_extraidos = buscar_multiplos_ativos(ativos_carteira)
    salvar_no_banco(dados_extraidos)

    print ("\n--------------------------------------")
    print (" Iniciando Módulo de Inteligência ")
    print ("-------------------------------------\n")

    calcular_indicadores()

    # Módulo visual
    print ("\n--------------------------------------")
    print (" Iniciando Módulo de Relatórios Visuais ")
    print ("--------------------------------------\n")

    # Loop de Automação: Gerando um gráfico para cada ação da carteira
    for ativo in ativos_carteira:
        plotar_grafico_ativo(ativo)

        print("\n===========================================")
        print(" Pipeline Concluído com Sucesso! ")
        print("===========================================\n")

if __name__ == "__main__":
    executar_pipeline()

