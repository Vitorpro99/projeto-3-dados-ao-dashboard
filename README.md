# Projeto 3 — Do dado bruto ao dashboard

Pipeline de Engenharia de Dados com Python, arquitetura Medallion e Streamlit para explorar registros públicos de Síndrome Respiratória Aguda Grave (SRAG), disponibilizados pelo Portal de Dados Abertos do SUS.

## Objetivo

Construir um pipeline reproduzível que preserve os dados brutos, prepare uma camada padronizada, gere agregações para análise e disponibilize um dashboard que consuma exclusivamente a camada Gold.

## Arquitetura

```text
Portal de Dados Abertos do SUS
              |
              v
        data/bronze/       Dados brutos preservados
              |
              v
        data/silver/       Dados limpos e padronizados
              |
              v
        data/gold/         Agregações e indicadores
              |
              v
          app.py           Dashboard Streamlit
```

## Estrutura do repositório

```text
.
├── app.py
├── data/
│   ├── bronze/
│   ├── silver/
│   └── gold/
├── notebooks/
│   ├── 01_bronze.ipynb
│   ├── 02_silver.ipynb
│   └── 03_gold.ipynb
├── requirements.txt
└── README.md
```

## Como executar

### 1. Criar e ativar o ambiente virtual

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Instalar as dependências

```powershell
pip install -r requirements.txt
```

### 3. Executar os notebooks

Abra os notebooks em ordem:

1. `notebooks/01_bronze.ipynb` — coleta e preservação dos arquivos originais;
2. `notebooks/02_silver.ipynb` — limpeza, tipagem, tratamento de ausências e padronização;
3. `notebooks/03_gold.ipynb` — agregações necessárias para responder às perguntas do projeto.

Com o Jupyter Notebook:

```powershell
jupyter notebook
```

Depois, abra `notebooks/01_bronze.ipynb` e execute uma célula por vez com **Shift + Enter**. Para executar todas as células, use **Run > Run All Cells**.

Ao abrir o notebook no VS Code, selecione o kernel `.venv (Python 3.x)` antes da execução.

### 4. Executar o dashboard

```powershell
streamlit run app.py
```

O dashboard deve ler somente arquivos da pasta `data/gold/`.

## Fonte dos dados

Os dados devem ser coletados do Portal de Dados Abertos do SUS, preservando a referência da fonte, a data da coleta e os arquivos originais na camada Bronze.

## Critérios de desenvolvimento

- Não alterar analiticamente os arquivos da camada Bronze.
- Registrar nos notebooks as decisões de limpeza e padronização.
- Manter transformações reproduzíveis e executáveis em ordem.
- Gerar na Gold apenas as tabelas necessárias ao dashboard.
- Não apresentar contagens como incidência ou risco sem população de referência e método apropriado.
- Não inventar valores ou descobertas epidemiológicas.

## Status

Estrutura inicial criada. Marcos concluídos e pendentes:

1. **Bronze — Concluído:** coleta reproduzível dos arquivos SRAG de 2019 a 2026;
2. Silver — Preparar
3. Gold — Responder
4. Dashboard — Comunicar

### Entrega do marco Bronze

- Notebook executável em `notebooks/01_bronze.ipynb`;
- Fontes oficiais identificadas no notebook;
- Download organizado em `data/bronze/`;
- Arquivos preservados sem limpeza ou transformação;
- Tratamento simples de falhas, com uma nova tentativa;
- Arquivos CSV mantidos localmente por serem muito grandes e ignorados pelo `.gitignore`.
