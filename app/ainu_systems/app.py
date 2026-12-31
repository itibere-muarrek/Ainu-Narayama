"""
ainu.systems — plataforma restrita a pesquisadores e formuladores de política.

Cálculos detalhados e os componentes do N* (NGII_Obs, Fator_Geracional, Fator_Alocativo) para os 33 países da amostra. A versão
pública e minimalista está em app/narayama_live/app.py (12 países).

Dados:
- data/processed/n_index_2024.csv: snapshot 2024, uma linha por país: codigo, n_base, n_estrela, farol, ngii_obs,
  fator_geracional, fator_alocativo, status, populacao (valores observados, N*_Obs) e, como referência, os cenários
  n_estrela_mig/ine/pol.
- data/processed/n_index_historico.csv: série histórica (codigo, ano, n_base, n_estrela).
Nome/perfil/região dos países vêm de src.config.PAISES_SITES; a TFR 2024 vem de docs/paises_perfil.csv.

`n_base` é o valor demográfico observado (N_Base_Obs); `n_estrela` é o N*_Obs (√n_base). A zona (`status`) é classificada com
src.indices.classificar_zona_5 a partir do N_Base (a raiz é monotônica); as zonas são provisórias (teste F4,
docs/testes_pqdf_n_estrela.md). O PEEC também é diagnosticado por TFR > 2,8.

Interface em 9 idiomas (PT fonte + EN/ES/JA/KO/IT/FI/FR/ZH), via src.i18n. Nomes de região são traduzidos; códigos de "perfil"
(ex.: A35/B40/C25) não precisam de tradução.
"""

import os
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from src.auth import exigir_login
from src.i18n_simulacao import ts
from src.config import (
    CODIGO_DDI_POR_PAIS,
    CORES_5_ZONAS,
    DATA_RAW_DIR,
    DOCS_DIR,
    LIMIAR_PEEC_TFR,
    PAISES_SITES,
)
from src.i18n import (
    glossario_markdown,
    nome_pais,
    nome_regiao,
    nome_zona,
    seletor_idioma,
    sem_dado,
    sufixo_milhoes,
    t,
)
from src.i18n_reino_unido import marcado, nota
from src.i18n_tendencia import caption as legenda_seta
from src.registro_n import calculo, historico
from src.tendencia import populacao_2074

# -----------------------------------------------------------------------
# Configuração da página
# -----------------------------------------------------------------------

st.set_page_config(page_title="ainu.systems", layout="wide")

lang = seletor_idioma()

# -----------------------------------------------------------------------
# Controle de acesso
# -----------------------------------------------------------------------
# Logins individuais (Visitor1..N) via variável AINU_USERS com hashes —
# ver src/auth.py e scripts/gerar_credenciais.py. Sem AINU_USERS, vale o
# modo antigo (senha única em AINU_SYSTEMS_PASSWORD); sem nenhuma das
# duas, acesso liberado com aviso (só desenvolvimento local).


exigir_login(lambda k: ts(k, lang))

# -----------------------------------------------------------------------
# Cabeçalho
# -----------------------------------------------------------------------

st.title("ainu.systems")
st.markdown(f"### {t('ainu_subtitulo', lang)}")
st.markdown(t("ainu_intro", lang))

# -----------------------------------------------------------------------
# Carregamento de dados
# -----------------------------------------------------------------------


@st.cache_data
def carregar_n_index_2024() -> pd.DataFrame:
    """Carrega o snapshot 2024 do N* e enriquece com metadados dos países."""
    df = calculo()  # 33 países: o Reino Unido pelos seus quatro países (31/12/2026)

    metadados = pd.DataFrame.from_dict(PAISES_SITES, orient="index").reset_index()
    metadados = metadados.rename(columns={"index": "codigo"})[["codigo", "nome", "regiao", "perfil"]]

    df = df.merge(metadados, on="codigo", how="left")

    try:
        tfr_df = pd.read_csv(DOCS_DIR / "paises_perfil.csv")[["codigo", "tfr_2024"]]
        df = df.merge(tfr_df, on="codigo", how="left")
        ru = pd.read_csv(DATA_RAW_DIR / "reino_unido" / "tfr_1982_2024.csv").set_index("ano").loc[2024]
        df["tfr_2024"] = df["tfr_2024"].fillna(df["codigo"].map(ru))
    except FileNotFoundError:
        df["tfr_2024"] = None

    # P_tendência e P_eq (2074): tendência mantida e volta a 2,1, src/tendencia.py
    conv_df = pd.DataFrame([{"codigo": c, **populacao_2074(c)} for c in df["codigo"]])
    df = df.merge(conv_df, on="codigo", how="left")

    return df


@st.cache_data
def carregar_n_index_historico() -> pd.DataFrame:
    """Carrega a série histórica do N* (1990-2024) por país."""
    df = historico()

    metadados = pd.DataFrame.from_dict(PAISES_SITES, orient="index").reset_index()
    metadados = metadados.rename(columns={"index": "codigo"})[["codigo", "nome"]]

    return df.merge(metadados, on="codigo", how="left")


df = carregar_n_index_2024()

if df.empty:
    st.warning(t("ainu_warning_sem_dado", lang))
else:
    df["nome_exibicao"] = df["codigo"].map(lambda c: marcado(c, lang))
    df["regiao_exibicao"] = df["regiao"].map(lambda r: nome_regiao(r, lang) if pd.notna(r) else r)

# -----------------------------------------------------------------------
# Filtros (sidebar)
# -----------------------------------------------------------------------

st.sidebar.header(t("filtros_header", lang))

_todos = t("todos", lang)
_todas = t("todas", lang)

perfis_disponiveis = [_todos] + sorted(df["perfil"].dropna().unique()) if not df.empty else [_todos]
perfil_selecionado = st.sidebar.selectbox(t("perfil_label", lang), perfis_disponiveis)

if not df.empty:
    _regioes_map = dict(zip(df["regiao_exibicao"], df["regiao"]))
    regioes_disponiveis_exibicao = [_todas] + sorted(df["regiao_exibicao"].dropna().unique())
else:
    _regioes_map = {}
    regioes_disponiveis_exibicao = [_todas]
regiao_selecionada_exibicao = st.sidebar.selectbox(t("regiao_label", lang), regioes_disponiveis_exibicao)
regiao_selecionada = _regioes_map.get(regiao_selecionada_exibicao, regiao_selecionada_exibicao)

busca_pais = st.sidebar.text_input(t("buscar_pais_label", lang))

df_filtrado = df.copy()
if not df_filtrado.empty:
    if perfil_selecionado != _todos:
        df_filtrado = df_filtrado[df_filtrado["perfil"] == perfil_selecionado]
    if regiao_selecionada_exibicao != _todas:
        df_filtrado = df_filtrado[df_filtrado["regiao"] == regiao_selecionada]
    if busca_pais:
        df_filtrado = df_filtrado[df_filtrado["nome_exibicao"].str.contains(busca_pais, case=False, na=False)]

# -----------------------------------------------------------------------
# Estatísticas (sidebar)
# -----------------------------------------------------------------------

st.sidebar.header(t("estatisticas_header", lang))

if not df.empty:
    contagem_zonas = df["status"].value_counts()
    st.sidebar.markdown(t("paises_por_zona_label", lang))
    for zona in [
        "Colapso de Narayama (PEC)",
        "Tensão Acelerada",
        "Ponto de Equilíbrio Autossustentável (PEA)",
        "Tensão Populacional",
        "Saturação por Excesso de Contingente (PEEC)",
    ]:
        st.sidebar.write(f"{nome_zona(zona, lang)}: {contagem_zonas.get(zona, 0)}")

    if "tfr_2024" in df.columns:
        risco_peec = int((df["tfr_2024"] > LIMIAR_PEEC_TFR).sum())
        st.sidebar.write(t("risco_peec_label", lang, limiar=LIMIAR_PEEC_TFR, valor=risco_peec))

    if "n_estrela" in df.columns and "perfil" in df.columns:
        st.sidebar.markdown(t("n_medio_perfil_label", lang))
        st.sidebar.dataframe(df.groupby("perfil")["n_estrela"].mean().round(3))

    if "fator_alocativo" in df.columns and "regiao_exibicao" in df.columns:
        st.sidebar.markdown(t("fator_alocativo_medio_regiao_label", lang))
        st.sidebar.dataframe(df.groupby("regiao_exibicao")["fator_alocativo"].mean().round(3))
else:
    st.sidebar.write(t("sem_dados_carregados", lang))

# -----------------------------------------------------------------------
# Tabela principal
# -----------------------------------------------------------------------

st.header(t("tabela_principal_header", lang))

st.caption(t("tabela_principal_caption", lang))

if not df_filtrado.empty:
    _pendente = t("pendente_nta", lang)
    _col_pais = t("col_pais", lang)
    _col_status = t("col_status", lang)
    _col_farol = t("col_farol", lang)

    df_tabela = df_filtrado.copy()
    df_tabela["farol"] = df_tabela["farol"].fillna(_pendente)
    df_tabela["fator_alocativo"] = df_tabela["fator_alocativo"].apply(
        lambda v: _pendente if pd.isna(v) else v
    )
    df_tabela[_col_pais] = df_tabela["nome_exibicao"]
    df_tabela[_col_status] = df_tabela["status"].map(lambda z: nome_zona(z, lang))
    df_tabela = df_tabela.sort_values("n_base").rename(
        columns={
            "n_estrela": "N*",
            "n_base": "N_Base",
            "farol": _col_farol,
            "ngii_obs": "NGII_Obs",
            "fator_geracional": "Fator_Ger",
            "fator_alocativo": "Fator_Aloc",
        }
    )

    colunas_exibidas = [
        c
        for c in [_col_pais, "N*", "N_Base", _col_farol, "NGII_Obs", "Fator_Ger", "Fator_Aloc", _col_status]
        if c in df_tabela.columns
    ]

    def colorir_por_zona(linha: pd.Series) -> list:
        """Cores das 5 zonas (Seção 9-A.7) — mesma fonte que a coluna Status."""
        status_exibido = linha.get(_col_status)
        status_pt = next((z for z in CORES_5_ZONAS if nome_zona(z, lang) == status_exibido), status_exibido)
        cor_hex = CORES_5_ZONAS.get(status_pt)
        cor = f"background-color: {cor_hex}" if cor_hex else ""
        return [cor] * len(linha)

    st.dataframe(
        df_tabela[colunas_exibidas].style.apply(colorir_por_zona, axis=1),
        use_container_width=True,
    )
    st.caption(t("n_obs_nota", lang))
    st.caption(nota(lang).replace("*", "\\*"))
else:
    st.write(t("nenhum_pais_filtro", lang))

# -----------------------------------------------------------------------
# Gráfico 1 — Scatter Plot (NGII_Obs vs Fator_Geracional)
# -----------------------------------------------------------------------
# Trocado de Fator_Alocativo pra Fator_Geracional em 2026-07-21: o
# usuário reportou o gráfico "não carregando" — não era bug de
# renderização, era fator_alocativo com 0/30 países preenchidos (NTA
# ainda não integrado na época). Fator_Geracional é o outro componente
# real do N_Base (N_Base = NGII_Obs × Fator_Geracional), sempre
# disponível pros 30 países — ver src/indices.py:calcular_n_base.
# Desde 09/12/2026 o Fator_Alocativo já está preenchido para 21/30 (24/30 desde 19/12/2026; 26/30 desde 24/12/2026)
# países (ver farol_gap_caption e docs/definitions.md, seção 5); o
# eixo deste gráfico não foi revertido de propósito, pra não reabrir
# o problema de 2026-07-21 pros 9 países que ainda ficam sem o dado.

st.header(t("scatter_header", lang))
st.caption(t("scatter_caption_leitura", lang))

colunas_scatter = {"ngii_obs", "fator_geracional", "perfil", "populacao"}
if not df_filtrado.empty and colunas_scatter.issubset(df_filtrado.columns):
    fig_scatter = px.scatter(
        df_filtrado,
        x="ngii_obs",
        y="fator_geracional",
        color="perfil",
        size="populacao",
        text="codigo",
        hover_name="nome_exibicao",
        title=t("scatter_header", lang),
        log_x=True,
        labels={"ngii_obs": t("scatter_eixo_x_label", lang), "fator_geracional": "Fator_Geracional"},
    )
    fig_scatter.update_traces(textposition="top center", textfont_size=10)
    st.plotly_chart(fig_scatter, use_container_width=True)
else:
    st.write(t("scatter_fallback", lang))

# -----------------------------------------------------------------------
# Gráfico 2 — Série Temporal do N*
# -----------------------------------------------------------------------

st.header(t("serie_historica_header", lang))

df_historico = carregar_n_index_historico()

if not df_historico.empty:
    df_historico["nome_exibicao"] = df_historico["codigo"].map(lambda c: nome_pais(c, lang))
    paises_disponiveis = sorted(df_historico["nome_exibicao"].dropna().unique())
    paises_selecionados = st.multiselect(
        t("selecione_paises_label", lang),
        options=paises_disponiveis,
        default=paises_disponiveis[: min(5, len(paises_disponiveis))],
        max_selections=5,
    )

    df_historico_filtrado = df_historico[df_historico["nome_exibicao"].isin(paises_selecionados)]

    if not df_historico_filtrado.empty:
        fig_linha = px.line(
            df_historico_filtrado,
            x="ano",
            y="n_estrela",
            color="nome_exibicao",
            title=t("serie_historica_header", lang).replace("\\*", "*"),
            labels={"ano": "Ano", "n_estrela": "N*", "nome_exibicao": t("col_pais", lang)},
        )
        st.plotly_chart(fig_linha, use_container_width=True)
    else:
        st.write(t("selecione_ao_menos_um_pais", lang))
else:
    st.write(t("serie_historica_indisponivel", lang))

# -----------------------------------------------------------------------
# Tabela Geracional de Narayama (visualização em formato periódico)
# -----------------------------------------------------------------------
# Layout fiel ao desenho original do usuário (2026-07-14): zonas como
# blocos lado a lado (eixo X = Índice Narayama), países ordenados
# dentro do bloco por tamanho de população (eixo Y), cada país
# identificado por nome + código DDI. Duas correções em relação à
# primeira versão (2026-07-13, linhas empilhadas por zona, código
# ISO3): não batiam com o desenho original.

st.header(t("tabela_geracional_header", lang))
st.caption(t("tabela_geracional_caption_ainu", lang))
st.caption(t("farol_gap_caption", lang))
st.caption(t("farol_provisorio_caption", lang))
st.caption(legenda_seta(lang))
st.caption(t("estoque_nao_e_fluxo", lang))

_ORDEM_ZONAS = [
    "Saturação por Excesso de Contingente (PEEC)",
    "Tensão Populacional",
    "Ponto de Equilíbrio Autossustentável (PEA)",
    "Tensão Acelerada",
    "Colapso de Narayama (PEC)",
]

if not df.empty and {"status", "n_estrela", "codigo", "nome", "populacao"}.issubset(df.columns):
    _sd = sem_dado(lang)
    _mi = sufixo_milhoes(lang)
    _atual_label = t("atual_label", lang)
    _tendencia_label = t("tendencia_label_curto", lang)
    _cenario_label = t("cenario_label_curto", lang)
    _blocos_html = []
    for _zona in _ORDEM_ZONAS:
        _paises_zona = df[df["status"] == _zona].sort_values("populacao", ascending=False)
        _cor = CORES_5_ZONAS.get(_zona, "#eeeeee")
        _cards = []
        for _linha in _paises_zona.itertuples():
            _ddi = CODIGO_DDI_POR_PAIS.get(_linha.codigo, "?")
            _pop_atual = f"{_linha.populacao:.0f}{_mi}" if pd.notna(_linha.populacao) else _sd
            _p_tendencia = getattr(_linha, "p_tendencia", None)
            _pop_tendencia = f"{_p_tendencia:.0f}{_mi}" if pd.notna(_p_tendencia) else _sd
            _p_eq = getattr(_linha, "p_eq", None)
            _pop_eq = f"{_p_eq:.0f}{_mi}" if pd.notna(_p_eq) else _sd
            _ano_eq = getattr(_linha, "ano_eq", None)
            _ano_eq_txt = f"{_ano_eq:.0f}" if pd.notna(_ano_eq) else "2074"
            # Tooltip nativo (title=) com os componentes técnicos — a
            # Tabela Principal (dataframe acima) já mostra essas colunas
            # por extenso; aqui é só um atalho pra quem passa o mouse
            # direto no card da Tabela Geracional (2026-07-30).
            _n_base = getattr(_linha, "n_base", None)
            _ngii_obs = getattr(_linha, "ngii_obs", None)
            _fator_ger = getattr(_linha, "fator_geracional", None)
            _fator_aloc = getattr(_linha, "fator_alocativo", None)
            _fator_aloc_txt = f"{_fator_aloc:.4f}" if pd.notna(_fator_aloc) else _sd
            _farol = getattr(_linha, "farol", None)
            _farol_txt = _farol if isinstance(_farol, str) and _farol else _sd
            _tooltip = (
                f"N_Base: {_n_base:.4f} | NGII_Obs: {_ngii_obs:.4f} | "
                f"Fator_Geracional: {_fator_ger:.4f} | "
                f"Fator_Alocativo: {_fator_aloc_txt}"
                if pd.notna(_n_base) and pd.notna(_ngii_obs) and pd.notna(_fator_ger)
                else f"N_Base: {_n_base} | Fator_Alocativo: {_fator_aloc_txt}"
            )
            _cards.append(
                f'<div title="{_tooltip}" style="background:{_cor};border:2px solid #1a1a1a;'
                f'border-radius:6px;padding:8px;margin-bottom:6px;'
                f'text-align:center;font-family:monospace;color:#1a1a1a;cursor:help;">'
                f'<div style="font-weight:700;font-size:0.8em;">{_linha.nome_exibicao} ({_ddi})</div>'
                f'<div style="font-weight:700;font-size:1.2em;">{_linha.n_estrela:.2f}'
                f'<span style="font-size:0.55em;font-weight:400;"> ({_farol_txt})</span></div>'
                f'<div style="font-size:0.72em;">{_atual_label}: {_pop_atual}</div>'
                f'<div style="font-size:0.72em;">{_ano_eq_txt}: {_pop_tendencia} → {_pop_eq}</div>'
                f'<div style="display:flex;justify-content:space-between;font-size:0.55em;opacity:0.75;">'
                f'<span>{_tendencia_label}</span><span>{_cenario_label}</span></div>'
                f"</div>"
            )
        _blocos_html.append(
            f'<div style="flex:1;min-width:130px;">'
            f'<div style="font-size:0.8em;font-weight:600;margin-bottom:6px;text-align:center;">'
            f"{nome_zona(_zona, lang)} ({len(_paises_zona)})</div>"
            f'{"".join(_cards)}'
            f"</div>"
        )
    _grade_html = (
        '<div style="display:flex;gap:8px;align-items:flex-start;'
        'border-bottom:2px solid #1a1a1a;padding-bottom:8px;">'
        + "".join(_blocos_html)
        + "</div>"
        + '<div style="text-align:right;font-size:0.8em;font-weight:600;margin-top:4px;">'
        + t("indice_narayama_seta", lang)
        + "</div>"
    )
    st.markdown(_grade_html, unsafe_allow_html=True)
else:
    st.write(t("dados_insuficientes_tabela_geracional", lang))

# -----------------------------------------------------------------------
# Glossário (versão completa — Anexo 14 da tese V1_1)
# -----------------------------------------------------------------------

st.markdown("---")
st.header(t("glossario_header", lang))
st.caption(t("glossario_intro", lang))
st.markdown(glossario_markdown(lang, apenas_resumido=False))

# -----------------------------------------------------------------------
# Rodapé
# -----------------------------------------------------------------------

st.markdown("---")
st.markdown(t("footer_ainu", lang))
