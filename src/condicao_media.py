"""
Condição média em TFT de reposição (exploratório) — cálculo por país.

Usa o motor de projeção (src/projecao.py): a única alavanca é a TFT; mortalidade e migração seguem a projeção média da UN
WPP 2024 (com `migracao="zero"`, a mesma conta é refeita sem migração líquida). Para cada país compara a Tendência (TFT da ONU) com uma Meta (TFT -> alvo em `anos_rampa` anos e mantida), nos
ciclos de 25 anos (2024, 2049, 2074, 2099), e devolve, por país/cenário/ano:

  N*                 N*_Obs da trajetória (função da TFT e da estrutura etária: serve como checagem de coerência do
                     índice, não como evidência de sustentabilidade);
  A_E                razão Ascendentes / Estruturadores (cortes etários do país, Pop_Topo e Pop_Base do N*);
  A_D                razão Ascendentes / Descendentes (sucessão: quem precisa de sustentação x a coorte que virá sustentar);
  E_80               Estruturadores por pessoa de 80+ (cuidador POTENCIAL, não cuidador efetivo);
  pop, D, E, A       populações em milhões.

Cenário ≠ previsão. Hipótese H8 do plano do Paper 3: resultado exploratório, limiares ainda não pré-registrados.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.config import COMPOSICAO_PERFIL_POR_PAIS, PAISES, cortes_por_composicao
from src.nta_derivados import NOME_NTA, perfil
from src.projecao import ANO_BASE, n_estrela_serie, projetar, trajetoria_tfr

ANOS_CICLO = (2024, 2049, 2074, 2099)
ANOS_SUPORTE = (2024, 2050, 2099)


def _linhas(pais: str, cenario: str, res, serie_n: dict) -> list[dict]:
    base_max, topo_min = cortes_por_composicao(COMPOSICAO_PERFIL_POR_PAIS[pais])
    tot = res.pop.sum(axis=0)  # [idade, ano], em milhares
    out = []
    for ano in ANOS_CICLO:
        k = ano - ANO_BASE
        d = tot[: base_max + 1, k].sum()
        e = tot[base_max + 1 : topo_min, k].sum()
        a = tot[topo_min:, k].sum()
        o80 = tot[80:, k].sum()
        out.append(
            {
                "pais": pais,
                "cenario": cenario,
                "ano": ano,
                "tfr": float(res.tfr[k]),
                "n_estrela": float(serie_n["n_estrela"][k]),
                "zona": serie_n["zona"][k],
                "pop": float(tot[:, k].sum() / 1000),
                "D": float(d / 1000),
                "E": float(e / 1000),
                "A": float(a / 1000),
                "A_E": float(a / e) if e > 0 else np.nan,
                "A_D": float(a / d) if d > 0 else np.nan,
                "E_80": float(e / o80) if o80 > 0 else np.nan,
            }
        )
    return out


def tabela_condicao(paises: list[str] | None = None, alvo: float = 2.1, anos_rampa: int = 25, migracao: str = "un") -> pd.DataFrame:
    """Uma linha por país × cenário ("tendencia" | "meta") × ano de ciclo. `migracao`: "un" (ONU) ou "zero"."""
    paises = paises or list(PAISES.keys())
    linhas: list[dict] = []
    for p in paises:
        base = projetar(p, migracao=migracao)
        meta = projetar(p, trajetoria_tfr(p, alvo, anos_rampa), migracao=migracao)
        linhas += _linhas(p, "tendencia", base, n_estrela_serie(base))
        linhas += _linhas(p, "meta", meta, n_estrela_serie(meta))
    return pd.DataFrame(linhas)


def resumo_2099(df: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por país: N* e razões em 2024 e em 2099, Tendência × Meta, e a zona da Meta em 2099."""
    t24 = df[(df.cenario == "tendencia") & (df.ano == 2024)].set_index("pais")
    t99 = df[(df.cenario == "tendencia") & (df.ano == 2099)].set_index("pais")
    m99 = df[(df.cenario == "meta") & (df.ano == 2099)].set_index("pais")
    m74 = df[(df.cenario == "meta") & (df.ano == 2074)].set_index("pais")
    return pd.DataFrame(
        {
            "n_2024": t24["n_estrela"],
            "n_2099_tendencia": t99["n_estrela"],
            "n_2099_meta": m99["n_estrela"],
            "zona_2099_meta": m99["zona"],
            "a_e_2024": t24["A_E"],
            "a_e_2074_meta": m74["A_E"],
            "a_e_2099_meta": m99["A_E"],
            "a_e_2099_tendencia": t99["A_E"],
            "e80_2024": t24["E_80"],
            "e80_2099_meta": m99["E_80"],
            "e80_2099_tendencia": t99["E_80"],
        }
    ).reset_index(names="pais")


def resumo_migracao(df_un: pd.DataFrame, df_zero: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por país, com e sem migração: N* (2024, 2074 e 2099 na Tendência; 2099 na Meta) e a variação dos
    Estruturadores entre 2024 e 2099 na Tendência (%)."""
    def col(df, cen, ano, campo):
        return df[(df.cenario == cen) & (df.ano == ano)].set_index("pais")[campo]

    out = {"n_2024": col(df_un, "tendencia", 2024, "n_estrela")}
    for sufixo, df in (("com", df_un), ("sem", df_zero)):
        out[f"n_2074_t_{sufixo}"] = col(df, "tendencia", 2074, "n_estrela")
        out[f"n_2099_t_{sufixo}"] = col(df, "tendencia", 2099, "n_estrela")
        out[f"n_2099_m_{sufixo}"] = col(df, "meta", 2099, "n_estrela")
        out[f"e_var_{sufixo}"] = (col(df, "tendencia", 2099, "E") / col(df, "tendencia", 2024, "E") - 1) * 100
    return pd.DataFrame(out).reset_index(names="pais")


def contagem_migracao(rm: pd.DataFrame, piso: float = 0.90) -> dict:
    """Contagens exibidas na página: países em que o N* cai até 2074 mesmo com migração e países abaixo do piso."""
    return {
        "cai": int((rm.n_2074_t_com < rm.n_2024).sum()),
        "total": int(len(rm)),
        "a24": int((rm.n_2024 < piso).sum()),
        "a74c": int((rm.n_2074_t_com < piso).sum()),
        "a74s": int((rm.n_2074_t_sem < piso).sum()),
    }


def razao_suporte(paises: list[str] | None = None, alvo: float = 2.1, anos_rampa: int = 25, migracao: str = "un") -> pd.DataFrame:
    """
    Razão de suporte econômica: renda do trabalho agregada / consumo agregado = soma YL(a)·P(a) / soma C(a)·P(a), com o perfil
    NTA do próprio país mantido constante (definição de Lee e Mason, 2010). Uma linha por país com perfil NTA no repositório:
    valor em 2024 e, na Tendência e na Meta, em 2050 e 2099. Validação: scripts/validar_razao_suporte_lee_mason.py.
    """
    linhas = []
    for p in paises or list(PAISES.keys()):
        if p not in NOME_NTA:
            continue
        ano_perfil, c = perfil(p, "C")
        _, y = perfil(p, "YL")
        tend = projetar(p, migracao=migracao)
        meta = projetar(p, trajetoria_tfr(p, alvo, anos_rampa), migracao=migracao)

        def sr(res, ano):
            pop = res.pop.sum(axis=0)[:, ano - ANO_BASE]
            return float((y * pop).sum() / (c * pop).sum())

        linhas.append({"pais": p, "ano_perfil": int(ano_perfil), "sr_2024": sr(tend, 2024),
                       "sr_2050_t": sr(tend, 2050), "sr_2050_m": sr(meta, 2050),
                       "sr_2099_t": sr(tend, 2099), "sr_2099_m": sr(meta, 2099)})
    return pd.DataFrame(linhas)


def contagem_suporte(sr: pd.DataFrame) -> dict:
    """Contagens exibidas na página: em quantos países a Meta fica abaixo da Tendência em 2050, acima em 2099 e abaixo de 2024."""
    return {
        "total": int(len(sr)),
        "antes": int((sr.sr_2050_m < sr.sr_2050_t).sum()),
        "depois": int((sr.sr_2099_m > sr.sr_2099_t).sum()),
        "hoje": int((sr.sr_2099_m < sr.sr_2024).sum()),
    }
