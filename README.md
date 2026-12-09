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

### 1. Conferir os pré-requisitos e criar o ambiente

O projeto foi validado no **Windows com Python 3.12.10**. Use Python 3.12 para reproduzir o ambiente; a execução com outras versões não foi validada.

Antes de começar:

- Instale o Python 3.12 e seu launcher `py`.
- Garanta acesso à internet para instalar as dependências e baixar os dados na Bronze.
- Reserve espaço para aproximadamente **5,04 GB de CSVs na Bronze**, além da Silver, da Gold, do ambiente virtual e dos arquivos temporários. Na entrega atual, a Silver ocupa aproximadamente 0,39 GB; esses volumes podem mudar com a atualização das fontes.
- Considere o tempo de download e processamento das oito bases. Aguarde a conclusão de cada notebook antes de iniciar o seguinte.

Abra o **PowerShell na raiz do projeto**, a pasta que contém `app.py`, `requirements.txt` e `notebooks/`. Todos os comandos abaixo devem partir dessa pasta.

Confira a versão e crie o ambiente virtual:

```powershell
py -3.12 --version
py -3.12 -m venv .venv
```

Os comandos seguintes usam o executável da `.venv` diretamente, garantindo que instalação, Jupyter e dashboard utilizem o mesmo ambiente. Se já existir uma `.venv`, confira sua versão com `.\.venv\Scripts\python.exe --version` antes de continuar.

### 2. Instalar as dependências

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
```

O `requirements.txt` inclui as dependências de coleta, processamento, leitura e gravação de Parquet, Jupyter e visualização. O segundo comando verifica conflitos entre os pacotes instalados.

### 3. Executar os notebooks

Registre o kernel do projeto no ambiente virtual e inicie o Jupyter:

```powershell
.\.venv\Scripts\python.exe -m ipykernel install --sys-prefix --name srag-projeto --display-name "SRAG (.venv Python 3.12)"
.\.venv\Scripts\python.exe -m notebook
```

No navegador, abra cada notebook e selecione o kernel **SRAG (.venv Python 3.12)**. No VS Code, também é possível selecionar diretamente o interpretador `.venv\Scripts\python.exe`.

Execute **todas as células de cada notebook, na ordem abaixo**, utilizando **Run > Run All Cells** ou **Shift + Enter** célula por célula:

| Ordem | Notebook | Etapa | Saída esperada |
|---|---|---|---|
| 1 | `notebooks/01_bronze.ipynb` | Download e preservação dos arquivos originais | 8 CSVs em `data/bronze/`, de `INFLUD2019.csv` a `INFLUD2026.csv` |
| 2 | `notebooks/02_silver.ipynb` | Limpeza, tipagem e padronização em lotes | 8 Parquets em `data/silver/`, de `srag_silver_2019.parquet` a `srag_silver_2026.parquet` |
| 3 | `notebooks/03_gold.ipynb` | Agregações anuais e cruzamentos | 15 Parquets em `data/gold/` |

Ao final de cada etapa, confira se todas as células terminaram sem erro e se os arquivos esperados foram gerados. Na Bronze, confira o resultado de **cada ano**: a mensagem final pode ser exibida mesmo quando um download falhou definitivamente. Arquivos finais existentes e não vazios são reutilizados pela coleta.

Para listar as saídas no PowerShell:

```powershell
Get-ChildItem data/bronze/INFLUD*.csv
Get-ChildItem data/silver/srag_silver_*.parquet
Get-ChildItem data/gold/*.parquet
```

Os dados gerados nas três camadas são ignorados pelo `.gitignore`. Ao obter uma cópia nova do repositório, execute o pipeline para produzi-los localmente.

A Bronze utiliza download por streaming. A Silver processa lotes de 50 mil linhas para limitar o uso de RAM; o consumo também depende das características dos arquivos e do computador. A Gold lê as colunas necessárias de um arquivo anual por vez.

### 4. Executar o dashboard

Após concluir a Gold, abra **outro terminal na raiz do projeto** e execute:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Abra o **Local URL** informado pelo Streamlit no terminal, normalmente `http://localhost:8501`. Mantenha esse terminal aberto enquanto utiliza o painel; pressione **Ctrl + C** para encerrar.

O dashboard consome exclusivamente estas cinco tabelas de `data/gold/`:

- `gold_por_ano.parquet`;
- `gold_por_ano_uf.parquet`;
- `gold_por_ano_sexo.parquet`;
- `gold_por_ano_hospitalizacao.parquet`;
- `gold_por_ano_uti.parquet`.

O painel apresenta registros totais, hospitalizações, uso de UTI, distribuição anual, por UF e por sexo, além de um resumo anual para download em CSV. O filtro de ano se aplica a todos os indicadores, gráficos e à exportação.

### Problemas comuns

- **Python 3.12 não encontrado:** confira a instalação e os interpretadores disponíveis com `py -0p`.
- **Módulo não encontrado:** reinstale as dependências no executável da `.venv` e confira o kernel selecionado no notebook.
- **Arquivo Bronze ou Silver ausente:** conclua a etapa anterior e confira os oito anos antes de continuar.
- **Arquivo Gold ausente no dashboard:** execute todas as células de `03_gold.ipynb` e confira os cinco arquivos exigidos pelo painel.
- **Falha de download:** consulte o log do ano afetado, confira a conexão e reexecute a Bronze. As URLs são versionadas; se uma fonte ficar indisponível, será necessário verificar seu endereço no portal do SUS.
- **Memória insuficiente na Silver:** confira o valor de `TAMANHO_LOTE` no notebook; lotes menores podem reduzir o pico de memória, com maior tempo de processamento.

## Fonte dos dados

Os dados são coletados do Portal de Dados Abertos do SUS. As URLs e versões anuais estão registradas em `notebooks/01_bronze.ipynb`; a execução registra fonte, tamanho e data da coleta nas saídas do notebook, preservando os arquivos originais na Bronze.

O período disponível vai de **2019 a 2026**. A versão de 2026 referenciada pelo pipeline é de **16/11/2026** e possui cobertura parcial. O campo `ANO_DADOS` identifica o ano do arquivo de origem. As contagens representam registros, sem deduplicação de pessoas nesta etapa, e não devem ser interpretadas como incidência ou risco.

## Critérios de desenvolvimento

- Não alterar analiticamente os arquivos da camada Bronze.
- Registrar nos notebooks as decisões de limpeza e padronização.
- Manter transformações reproduzíveis e executáveis em ordem.
- Gerar na Gold apenas as tabelas necessárias ao dashboard.
- Não apresentar contagens como incidência ou risco sem população de referência e método apropriado.
- Não inventar valores ou descobertas epidemiológicas.

## Status

Etapas implementadas na versão atual:

1. **Bronze — Concluído:** coleta reproduzível dos arquivos SRAG de 2019 a 2026;
2. **Silver — Concluído:** limpeza, tipagem e padronização em lotes, com saída anual em Parquet;
3. **Gold — Concluído:** geração de nove agregações anuais e seis cruzamentos complementares;
4. **Dashboard — Concluído:** painel Streamlit com filtro de ano, indicadores, gráficos, legendas, rótulos nas barras horizontais e exportação do resumo anual.

### Entrega do marco Bronze

- Notebook executável em `notebooks/01_bronze.ipynb`;
- Fontes oficiais identificadas no notebook;
- Download organizado em `data/bronze/`;
- Arquivos preservados sem limpeza ou transformação;
- Tratamento simples de falhas, com uma nova tentativa;
- Arquivos CSV mantidos localmente por serem muito grandes e ignorados pelo `.gitignore`.
