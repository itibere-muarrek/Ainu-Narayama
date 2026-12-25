"""
Derivados da NTA pública (National Transfer Accounts, ntaccounts.org) com o motor do AINU.Systems.

Fonte dos perfis: data/raw/nta_perfis_C_YL_S.csv (perfis por idade "Smooth Mean" de consumo C, renda do trabalho YL e poupança S; ver docs/nta_perfis_fonte.md).
Exceções: Brasil (2018, Correa, Gutierrez e Turra, 2025) e Itália, Alemanha, França, Suécia e Polônia (2023, European NTA 2.0.1), desde 25/12/2026;
EUA (2024), Rússia (2019) e a poupança do Japão (2019) vêm do arquivo mestre do NTA Lab; Irã, Reino Unido, Indonésia e Vietnã, do NTA
Interactive Data Explorer (unidade do Explorer, não moeda local: só proporções e formas); as linhas de consumo e renda do trabalho do Japão (2019, IPSS v3.0) e da Coreia do Sul (2024, KOSIS) vêm de fontes nacionais, sem a suavização do portal; ver docs/nta_perfis_fonte.md.
Os cortes etários vêm de src/config.py (composição de perfis) e a população por idade, do motor (UN WPP 2024, variante média). Nada daqui depende de arquivos
fora do repositório.

Funções:
  perfil(iso, var)                  -> (ano do perfil, vetor por idade simples 0..100), ou None se o país não tem perfil
  cfcc_por_coorte(iso, ano_pop)     -> participação (%) de Descendentes, Estruturadores e Ascendentes no consumo total (privado e público):
                                       perfil NTA x população da ONU do ano_pop, com os cortes vigentes.

Limites: perfil suavizado, de um ano que pode diferir do ano da população; a última idade do perfil (85+ ou 90+) é estendida às idades acima; consumo total, sem
separar privado e público. Os valores são estimativas (natureza EST).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from src.config import COMPOSICAO_PERFIL_POR_PAIS, cortes_por_composicao
from src.projecao import ANO_BASE, projetar

ARQUIVO = Path(__file__).resolve().parent.parent / "data" / "raw" / "nta_perfis_C_YL_S.csv"
# Itália 2008 (portal NTA): perfil do Paper 3 publicado. Desde 25/12/2026 o CSV vigente traz a Itália de 2023 (ENTA)
ARQUIVO_ITA_2008 = ARQUIVO.with_name("nta_perfil_ita_2008_paper3.csv")
NOME_NTA = {"ARG": "Argentina", "BRA": "Brazil", "CHN": "China", "FRA": "France", "IND": "India", "ITA": "Italy", "JPN": "Japan",
            "MEX": "Mexico", "NGA": "Nigeria", "KOR": "South Korea", "USA": "US",
            # incluídos em 18/11/2026 (portal NTA, último ano de cada país; ver docs/nta_perfis_fonte.md)
            "RUS": "Russia", "SWE": "Sweden", "THA": "Thailand", "AUS": "Australia", "POL": "Poland", "ZAF": "South Africa",
            "IDN": "Indonesia", "DEU": "Germany", "CHL": "Chile",
            # incluída em 18/11/2026 (portal NTA, perfil de 2013, Smooth Mean; equipe do CCP-UCR)
            "CRI": "Costa Rica",
            # incluídos em 24/12/2026 (NTA Interactive Data Explorer: Irã 2011, Reino Unido 2012, Vietnã 2012)
            "IRN": "Iran", "GBR": "United Kingdom", "VNM": "Vietnam"}
# países com perfil NTA na base setorial do IVAT (OCDE, bilateral de 21 países); os de 24/12/2026 não entram nela
NOME_NTA_IVAT = {k: v for k, v in NOME_NTA.items() if k not in ("IRN", "GBR", "VNM")}


def _ler(arquivo: Path | None = None) -> dict:
    perfis = {}
    with open(arquivo or ARQUIVO, encoding="utf-8") as fh:
        next(fh)
        for ln in fh:
            p = ln.rstrip("\n").split(",", 6)
            perfis[(p[0], p[1])] = (int(p[2]), np.array([float(x) for x in p[6].split(" ")]))
    return perfis


def perfil(iso: str, var: str = "C", arquivo: Path | None = None):
    """(ano do perfil, vetor de 101 idades) ou None. `arquivo`: outro CSV no mesmo formato (padrão: ARQUIVO)."""
    nome = NOME_NTA.get(iso)
    dados = _ler(arquivo).get((nome, var)) if nome else None
    if dados is None:
        return None
    ano, v = dados
    out = np.empty(101)
    out[: len(v)] = v[:101]
    if len(v) < 101:
        out[len(v):] = v[-1]
    return ano, out


# Costa Rica: o working paper v2.6 (Tabela 16) usou o perfil do CCP-UCR (CNT_CR2013) com a população da ONU de 2013 e cortes 0–22 / 23–60 / 61+.
# Desde 18/11/2026 o perfil por idade vem do portal NTA (mesmo ano, 2013) e reproduz esses valores (31,49 / 56,18 / 12,33 %). O agregado do paper fica como referência de validação.
CFCC_AGREGADO = {"CRI": {"pct": [31.5, 56.2, 12.3], "ano_perfil": 2013, "ano_pop": 2013, "cortes": (22, 61)}}


def cfcc_por_coorte(iso: str, ano_pop: int = 2025):
    """Participação (%) de [Descendentes, Estruturadores, Ascendentes] no consumo total, ou None se não houver perfil NTA.
    Costa Rica: o perfil do portal (2013) reproduz o agregado do paper (CFCC_AGREGADO), que usa a população de 2013."""
    p = perfil(iso, "C")
    if p is None:
        return None
    ano_perfil, c = p
    bm, tm = cortes_por_composicao(COMPOSICAO_PERFIL_POR_PAIS[iso])
    pop = projetar(iso).pop.sum(axis=0)[:, ano_pop - ANO_BASE]
    pesos = np.array([(c[: bm + 1] * pop[: bm + 1]).sum(), (c[bm + 1: tm] * pop[bm + 1: tm]).sum(), (c[tm:101] * pop[tm:101]).sum()])
    return {"pct": [float(100 * x / pesos.sum()) for x in pesos], "ano_perfil": ano_perfil, "ano_pop": ano_pop, "cortes": (bm, tm)}


# Fator_Alocativo / Farol Institucional (Seção V.III-bis) — definição do autor de 19/12/2026:
#     Fator_Alocativo = C(0-25) / C(65+),  C = consumo total (público e privado) por idade do NTA, ponderado pela população de 2024
# (UN WPP 2024) e somado nas faixas FIXAS 0-25 e 65+. O consumo do NTA já soma o que é financiado por renda do trabalho, pensões,
# patrimônio e transferências públicas e privadas; é o mesmo consumo total do CFCc. Faixa do farol: + > 1,10; n 0,90-1,10; − < 0,90.
# Substituiu o proxy anterior (déficit do ciclo de vida C − YL, de 09/12/2026), que exigia também a renda do trabalho.
# Cobre os países com perfil C do NTA (NOME_NTA + FAROL_PAISES_EXTRA); os demais ficam com farol "s/d", lacuna documentada.
FAROL_IDADE_JOVEM_ATE = 25
FAROL_IDADE_IDOSO_DESDE = 65


# Etiópia e Paraguai (19/12/2026): têm C "Smooth Mean" no portal NTA, já em data/raw/nta_transferencias_ihc.csv
# (docs/nta_transferencias_fonte.md), mas não em nta_perfis_C_YL_S.csv. Só o Fator_Alocativo os lê dali;
# perfil(), o CFCc e as páginas de perfis continuam como estavam.
ARQUIVO_TRANSFERENCIAS = Path(__file__).resolve().parent.parent / "data" / "raw" / "nta_transferencias_ihc.csv"
FAROL_PAISES_EXTRA = ("ETH", "PRY")


def _perfil_transferencias(iso: str, var: str):
    """(ano do perfil, vetor de 101 idades) de C ou YL ("Smooth Mean") em nta_transferencias_ihc.csv, ou None."""
    with open(ARQUIVO_TRANSFERENCIAS, encoding="utf-8") as fh:
        next(fh)
        for ln in fh:
            p = ln.rstrip("\n").split(";")
            if p[0] == iso and p[1] == var and p[4] == "Smooth Mean":
                v = np.array([float(x.replace(",", ".")) for x in p[6].split(",")])
                out = np.empty(101)
                out[: len(v)] = v[:101]
                out[len(v):] = v[-1]
                return int(p[2]), out
    return None


def fluxo_etario_farol(iso: str, ano_pop: int = 2024):
    """(C(0-25), C(65+)) — ver Fator_Alocativo acima —, ou None se o país não tiver perfil de consumo NTA."""
    pc = perfil(iso, "C")
    if pc is None and iso in FAROL_PAISES_EXTRA:
        pc = _perfil_transferencias(iso, "C")
    if pc is None:
        return None
    _, lcd = pc  # (nome histórico da variável: agora é o consumo total por idade)
    pop = projetar(iso).pop.sum(axis=0)[:, ano_pop - ANO_BASE]
    nta_jovem = float((lcd[: FAROL_IDADE_JOVEM_ATE + 1] * pop[: FAROL_IDADE_JOVEM_ATE + 1]).sum())
    nta_idoso = float((lcd[FAROL_IDADE_IDOSO_DESDE:101] * pop[FAROL_IDADE_IDOSO_DESDE:101]).sum())
    return nta_jovem, nta_idoso
