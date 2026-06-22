#  Motor de Tendências de Mercado (ETL & Análise Quantitativa)

Um pipeline de dados financeiro automatizado (ponta a ponta) construído em Python. Este sistema extrai dados reais da B3, aplica regras de negócio matemáticas para gerar sinais de Trading (Compra/Venda), armazena o histórico em um banco de dados relacional e gera relatórios visuais de forma autônoma.

![Exemplo do Gráfico Gerado](exemplo_grafico.png)

#  Arquitetura do Sistema

O projeto foi estruturado utilizando a arquitetura clássica de Engenharia de Dados (ETL - Extract, Transform, Load) somada a uma Camada de Apresentação visual:

* **Extração:** Integração com a API do Yahoo Finance (`yfinance`) para download em lote do histórico de cotações de ações da bolsa brasileira (B3).
* **Transformação e Inteligência:** Uso intensivo do `pandas` para modelagem vetorial dos dados (Largo para Longo) e cálculo de indicadores técnicos.
* **Carga Incremental:** Persistência segura em um banco de dados **PostgreSQL**, utilizando `SQLAlchemy` e validações de Chave Primária Composta para evitar dados duplicados.
* **Camada Visual (Relatórios):** Geração automatizada de gráficos em alta resolução (`.png`) utilizando `matplotlib`, plotando preços reais, médias móveis e marcadores de decisão.

##  A Regra de Negócio (O Algoritmo)

O "cérebro" do motor de tendências utiliza uma estratégia clássica de Análise Técnica quantitativa: a **Média Móvel de 3 Dias**.

1.  O sistema calcula a média de preço dos últimos 3 pregões.
2.  **Sinal de COMPRA (🔺):** Disparado matematicamente quando o preço de fechamento atual cruza a linha da média móvel de baixo para cima (tendência de alta).
3.  **Sinal de VENDA (🔻):** Disparado quando o preço de fechamento "perde" a média móvel, cruzando-a de cima para baixo (tendência de baixa).

##  Como Executar o Projeto

O sistema foi modularizado sob um orquestrador central (`main.py`).

### 1. Pré-requisitos
* Python 3.x instalado.
* PostgreSQL rodando localmente (ou em nuvem).
* Criar um arquivo `.env` na raiz do projeto com as credenciais do seu banco:
    ```env
    DB_USER=seu_usuario
    DB_PASSWORD=sua_senha
    DB_HOST=localhost
    DB_PORT=5432
    DB_NAME=motor_tendencias
    ```

### 2. Instalação
Crie um ambiente virtual e instale as dependências:
```bash
python -m venv venv
venv\Scripts\activate
pip install pandas yfinance psycopg2-binary sqlalchemy python-dotenv matplotlib