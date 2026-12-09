"""Apresenta os registros de SRAG em um dashboard Streamlit.

Lê cinco tabelas Parquet de ``data/gold``, aplica um filtro comum de ano e
exibe indicadores, gráficos e um resumo anual para download em CSV.
Execute na pasta do projeto: ``python -m streamlit run app.py``.

Os valores representam registros, sem deduplicação de pessoas nesta etapa.
``ANO_DADOS`` identifica o ano do arquivo de origem; 2026 tem cobertura parcial.
"""

from pathlib import Path
from html import escape

import altair as alt
import pandas as pd
import streamlit as st

# O caminho parte deste arquivo para funcionar mesmo com outro diretório de execução.
PASTA_GOLD = Path(__file__).resolve().parent / "data" / "gold"
# Somente agregações anuais: todas permitem aplicar o mesmo filtro de período.
ARQUIVOS = {
    "ano": "gold_por_ano.parquet",
    "uf": "gold_por_ano_uf.parquet",
    "sexo": "gold_por_ano_sexo.parquet",
    "hospitalizacao": "gold_por_ano_hospitalizacao.parquet",
    "uti": "gold_por_ano_uti.parquet",
}
COR = "#147d92"
# A mesma categoria mantém sua cor nos gráficos e nas legendas externas.
CORES_CATEGORIAS = {
    "Feminino": "#8661c1", "Masculino": "#3478bd",
    "Sim": COR, "Não": "#64748b",
    "Ignorado": "#c88a16", "Não informado": "#a1a1aa",
}


@st.cache_data(ttl=300)
def carregar_dados() -> dict[str, pd.DataFrame]:
    """Carrega as cinco agregações Gold e mantém o resultado em cache por 300 s.

    Retorna um DataFrame por chave de ARQUIVOS. Erros de leitura são tratados
    na inicialização da interface, antes da construção dos indicadores.
    """
    return {nome: pd.read_parquet(PASTA_GOLD / arquivo) for nome, arquivo in ARQUIVOS.items()}


def formatar_numero(valor: int) -> str:
    """Formata contagens com ponto como separador de milhares (ex.: 1.234)."""
    return f"{valor:,}".replace(",", ".")


def resumir_categorias(dados: pd.DataFrame, coluna: str, rotulos: dict | None = None) -> pd.DataFrame:
    """Soma as contagens do período por categoria, da maior para a menor.

    ``dados`` já deve estar filtrado por ano e conter ``total_registros``.
    ``rotulos`` traduz códigos conhecidos; códigos inesperados continuam
    visíveis como 'Código X'. Valores nulos tornam-se 'Não informado',
    preservando sua distinção da resposta explícita 'Ignorado'.
    Retorna as colunas Categoria e Registros, sem alterar o DataFrame recebido.
    """
    categorias = dados[coluna].astype("string")
    if rotulos is not None:
        categorias = dados[coluna].map(rotulos).astype("string").fillna(categorias.radd("Código "))
    return (
        dados.assign(Categoria=categorias.fillna("Não informado"))
        .groupby("Categoria", as_index=False)["total_registros"].sum()
        .rename(columns={"total_registros": "Registros"})
        .sort_values("Registros", ascending=False)
    )


def grafico_categorias(dados: pd.DataFrame, mostrar_legenda: bool = False) -> alt.LayerChart:
    """Combina barras horizontais e rótulos externos com as contagens exatas.

    Recebe o resumo com Categoria e Registros. Reserva 40% além do maior
    total no eixo X para os rótulos. Quando ``mostrar_legenda`` é verdadeiro,
    aplica cores por categoria e altura de 260 px; a legenda é desenhada
    separadamente por ``exibir_legenda`` para não comprimir o gráfico.
    """
    dados = dados.assign(Rotulo=dados["Registros"].map(formatar_numero))
    maior_total = float(dados["Registros"].max()) if not dados.empty else 0
    base = alt.Chart(dados).encode(
        x=alt.X(
            "Registros:Q", title="Registros",
            scale=alt.Scale(domain=[0, max(1, maior_total * 1.4)]),
        ),
        y=alt.Y("Categoria:N", sort=dados["Categoria"].tolist(), title=None),
        tooltip=["Categoria:N", alt.Tooltip("Rotulo:N", title="Registros")],
    )
    grafico = (
        base.mark_bar(color=COR, cornerRadiusEnd=3)
    )
    if mostrar_legenda:
        categorias = dados["Categoria"].tolist()
        grafico = grafico.encode(
            color=alt.Color(
                "Categoria:N", title=None,
                scale=alt.Scale(domain=categorias, range=[CORES_CATEGORIAS.get(c, "#52525b") for c in categorias]),
                legend=None,
            )
        )
    rotulos = base.mark_text(
        align="left", baseline="middle", dx=7,
        fontSize=12, fontWeight="bold", color="#808080",
    ).encode(text="Rotulo:N")
    return (grafico + rotulos).properties(
        height=260 if mostrar_legenda else max(170, len(dados) * 26),
    )


def exibir_legenda(dados: pd.DataFrame) -> None:
    """Exibe as cores e categorias em HTML com quebra automática de linha.

    Usa o mesmo resumo do gráfico. Os rótulos são escapados antes de serem
    inseridos no HTML; apenas as categorias presentes no período aparecem.
    """
    # Fora do canvas, a legenda pode quebrar linhas sem reduzir a área das barras.
    itens = []
    for categoria in dados["Categoria"]:
        cor = CORES_CATEGORIAS.get(categoria, "#52525b")
        itens.append(
            '<span style="display:inline-flex;align-items:center;gap:6px">'
            f'<span style="width:12px;height:12px;border-radius:2px;background:{cor};'
            'display:inline-block;flex-shrink:0"></span>'
            f'{escape(categoria)}</span>'
        )
    st.html(
        '<div style="display:flex;flex-wrap:wrap;gap:8px 20px;font-size:14px;margin:4px 0 12px">'
        + "".join(itens) + "</div>"
    )


# 1. Inicialização da página e validação dos arquivos necessários.
st.set_page_config(page_title="SRAG | Panorama dos registros", page_icon="📊", layout="wide")
st.title("Panorama dos registros de SRAG")
st.caption("Síndrome Respiratória Aguda Grave · Dados do SUS")

faltantes = [arquivo for arquivo in ARQUIVOS.values() if not (PASTA_GOLD / arquivo).is_file()]
if faltantes:
    st.error("Arquivos Gold não encontrados: " + ", ".join(faltantes))
    st.info("Execute o notebook notebooks/03_gold.ipynb para gerar as agregações.")
    st.stop()
try:
    dados = carregar_dados()
except (OSError, ValueError) as erro:
    st.error(f"Não foi possível ler os arquivos da camada Gold: {erro}")
    st.stop()

anos = sorted(dados["ano"]["ANO_DADOS"].dropna().astype(int).unique().tolist())
if not anos:
    st.warning("A camada Gold ainda não possui registros anuais para exibir.")
    st.stop()

# 2. Seleção do período: o filtro é aplicado a cada tabela antes dos cálculos.
with st.sidebar:
    st.header("Período de análise")
    ano_selecionado = st.selectbox("Filtrar por ano", ["Todos os anos", *anos])
    st.caption("O filtro se aplica a todos os indicadores, gráficos e tabelas.")
    st.divider()
    st.caption("Fonte: Portal de Dados Abertos do SUS / SIVEP-Gripe.")
    st.caption("Ano corresponde ao arquivo de origem dos registros.")

exibidos = {
    nome: tabela if ano_selecionado == "Todos os anos"
    else tabela.loc[tabela["ANO_DADOS"] == ano_selecionado]
    for nome, tabela in dados.items()
}
periodo = f"{anos[0]}–{anos[-1]}" if ano_selecionado == "Todos os anos" else str(ano_selecionado)
st.subheader(f"Visão geral · {periodo}")
if 2026 in exibidos["ano"]["ANO_DADOS"].values:
    st.info("2026 é parcial: o pipeline referencia o arquivo de 16/11/2026. Considere essa cobertura ao comparar os anos.")

# 3. Indicadores: código 1 significa 'Sim' em HOSPITAL e UTI.
# O denominador dos percentuais é o total de registros, incluindo ausentes/ignorados.
total = int(exibidos["ano"]["total_registros"].sum())
cards = st.columns(3)
cards[0].metric("Registros de SRAG", formatar_numero(total))
for card, nome, coluna, titulo in [
    (cards[1], "hospitalizacao", "HOSPITAL", "Com hospitalização"),
    (cards[2], "uti", "UTI", "Com uso de UTI"),
]:
    tabela = exibidos[nome]
    quantidade = int(tabela.loc[tabela[coluna].eq(1), "total_registros"].sum())
    card.metric(titulo, formatar_numero(quantidade))
    percentual = 100 * quantidade / total if total else 0
    card.caption(f"{percentual:.1f}% de todos os registros do período".replace(".", ","))

st.caption("Contagens de registros; não representam incidência, risco ou pessoas únicas. Os percentuais incluem registros com informação ausente ou ignorada no denominador.")
st.divider()
# 4. Série anual do período selecionado (um único ano produz uma única barra).
st.subheader("Volume de registros por ano")
serie = exibidos["ano"].rename(columns={"ANO_DADOS": "Ano", "total_registros": "Registros"})
st.altair_chart(
    alt.Chart(serie).mark_bar(color=COR, cornerRadiusEnd=4).encode(
        x=alt.X("Ano:O", title="Ano do arquivo de origem", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("Registros:Q", title="Registros"),
        tooltip=["Ano:O", alt.Tooltip("Registros:Q", format=",")],
    ).properties(height=280), width="stretch",
)

# 5. Distribuição territorial e perfil: somas das agregações, sem unir as tabelas.
# SG_UF_NOT corresponde ao local de notificação, não necessariamente à residência.
territorio, perfil = st.columns(2, gap="large")
with territorio:
    st.subheader("Onde os registros foram notificados")
    st.caption("Todas as UFs de notificação. A localização não indica necessariamente a residência.")
    st.altair_chart(grafico_categorias(resumir_categorias(exibidos["uf"], "SG_UF_NOT")), width="stretch")
with perfil:
    for titulo, nome, coluna, rotulos in [
        ("Perfil por sexo", "sexo", "CS_SEXO", {"F": "Feminino", "M": "Masculino", "I": "Ignorado"}),
        ("Informação de hospitalização", "hospitalizacao", "HOSPITAL", {1: "Sim", 2: "Não", 9: "Ignorado"}),
        ("Informação de uso de UTI", "uti", "UTI", {1: "Sim", 2: "Não", 9: "Ignorado"}),
    ]:
        st.subheader(titulo)
        categorias = resumir_categorias(exibidos[nome], coluna, rotulos)
        st.altair_chart(
            grafico_categorias(categorias, mostrar_legenda=True),
            width="stretch",
        )
        exibir_legenda(categorias)
        if nome == "sexo":
            st.caption("Feminino e Masculino: sexo registrado na notificação. Ignorado: campo preenchido como ignorado.")
        else:
            descricao = "hospitalização" if nome == "hospitalizacao" else "uso de UTI"
            st.caption(
                f"Sim: registro com {descricao}. Não: registro sem {descricao}. "
                "Ignorado: campo preenchido como ignorado. Não informado: campo sem preenchimento."
            )

# 6. Resumo anual exportável, com as mesmas regras dos indicadores principais.
# O CSV usa ponto e vírgula e UTF-8 com BOM para facilitar sua abertura no Excel.
with st.expander("Consultar e baixar o resumo anual"):
    resumo = serie.copy()
    for nome, coluna, rotulo in [
        ("hospitalizacao", "HOSPITAL", "Com hospitalização"),
        ("uti", "UTI", "Com uso de UTI"),
    ]:
        tabela = exibidos[nome]
        contagens = tabela.loc[tabela[coluna].eq(1)].groupby("ANO_DADOS")["total_registros"].sum()
        resumo[rotulo] = resumo["Ano"].map(contagens).fillna(0).astype(int)
    resumo = resumo.sort_values("Ano")
    st.dataframe(resumo, hide_index=True, width="stretch")
    st.download_button(
        "Baixar resumo em CSV", resumo.to_csv(index=False, sep=";").encode("utf-8-sig"),
        file_name=f"resumo_srag_{periodo}.csv", mime="text/csv",
    )
