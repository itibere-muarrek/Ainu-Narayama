"""
Fator_Alocativo líquido e componentes do EIS a partir dos perfis NTA de transferências públicas e de capital humano.

Fonte: data/raw/nta_transferencias_ihc.csv (portal NTA, ntaccounts.org, acessado em 11/12/2026; tipo "Smooth Mean", ou "Mean" nas variáveis de
educação que o portal não suaviza; ver docs/nta_transferencias_fonte.md). Separador ";", valores por idade 0 a 90 separados por vírgula.
Linhas por país: C (consumo total), IHC (educação pública e privada + saúde pública e privada, por idade), TGI e TGO (transferências públicas
recebidas e pagas, por idade; só nos países com as duas séries).

Fator_Alocativo líquido (Seção V.III-bis, "por fluxo líquido de transferências"):
    FA_liq = Σ_{0..25} (TGI − TGO)(a) · pop(a)  /  Σ_{65+} (TGI − TGO)(a) · pop(a)
Variante em benefícios brutos (sensibilidade): FA_ben = Σ_{0..25} TGI · pop / Σ_{65+} TGI · pop.
EIS, componente de investimento: I_HC(0-25) / C(65+) = Σ_{0..25} IHC · pop / Σ_{65+} C · pop. A tese inclui no I_HC o valor das horas parentais (CHR);
o NTA do portal não traz essa parte, e ela fica de fora (o resultado é, portanto, um piso do investimento).
População: UN WPP 2024 (variante média) de 2024, do motor, como no farol por proxy; o perfil é de outro ano (coluna `ano`).
Limites: perfil suavizado de um ano que difere de 2024; Chile (TG de 1997), Alemanha (2003), México (2004), Japão (2004) e China (2009) têm transferências antigas.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

from src.projecao import ANO_BASE, projetar

ARQUIVO = Path(__file__).resolve().parent.parent / "data" / "raw" / "nta_transferencias_ihc.csv"
IDADE_JOVEM_ATE = 25
IDADE_IDOSO_DESDE = 65


@lru_cache(maxsize=1)
def _ler() -> dict:
    d: dict = {}
    with open(ARQUIVO, encoding="utf-8") as fh:
        next(fh)
        for ln in fh:
            p = ln.rstrip("\n").split(";")
            v = np.array([float(x) for x in p[6].split(",")])
            out = np.empty(101)
            out[: len(v)] = v[:101]
            out[len(v):] = v[-1]  # a última idade do perfil vale para as idades acima
            d[(p[0], p[1])] = (int(p[2]), out)
    return d


def serie(iso: str, var: str):
    """(ano, vetor de 101 idades) de C, IHC, TGI ou TGO, ou None."""
    return _ler().get((iso, var))


def paises(var: str) -> list[str]:
    return sorted({k[0] for k in _ler() if k[1] == var})


def _pop(iso: str, ano_pop: int) -> np.ndarray:
    return projetar(iso).pop.sum(axis=0)[:, ano_pop - ANO_BASE]


def fator_alocativo_liquido(iso: str, ano_pop: int = 2024):
    """Dict com FA_liq, FA_ben, os quatro totais e o ano do perfil, ou None sem TGI e TGO."""
    ti, to = serie(iso, "TGI"), serie(iso, "TGO")
    if ti is None or to is None:
        return None
    pop = _pop(iso, ano_pop)
    j, i = slice(0, IDADE_JOVEM_ATE + 1), slice(IDADE_IDOSO_DESDE, 101)
    liq = ti[1] - to[1]
    nj, ni = float((liq[j] * pop[j]).sum()), float((liq[i] * pop[i]).sum())
    bj, bi = float((ti[1][j] * pop[j]).sum()), float((ti[1][i] * pop[i]).sum())
    return {"fa_liq": nj / ni if ni > 0 else None, "fa_ben": bj / bi if bi > 0 else None,
            "liq_0_25": nj, "liq_65mais": ni, "ben_0_25": bj, "ben_65mais": bi, "ano_tg": ti[0]}


def investimento_sobre_consumo(iso: str, ano_pop: int = 2024):
    """I_HC(0-25) / C(65+) (sem horas parentais), ou None."""
    ih, c = serie(iso, "IHC"), serie(iso, "C")
    if ih is None or c is None or ih[0] != c[0]:
        return None
    pop = _pop(iso, ano_pop)
    inv = float((ih[1][: IDADE_JOVEM_ATE + 1] * pop[: IDADE_JOVEM_ATE + 1]).sum())
    con = float((c[1][IDADE_IDOSO_DESDE:] * pop[IDADE_IDOSO_DESDE:]).sum())
    return {"ihc_sobre_c65": inv / con, "ano_ihc": ih[0]}


def renda_trabalho(iso: str):
    """(ano, perfil YL de 101 idades) no MESMO ano do IHC: do próprio arquivo (ETH, PRY, VNM, JPN, KOR) ou do perfil já coletado em
    data/raw/nta_perfis_C_YL_S.csv (src.nta_derivados) quando o ano coincide. None se não houver."""
    ih = serie(iso, "IHC")
    if ih is None:
        return None
    y = serie(iso, "YL")
    if y is not None:
        return y
    from src.nta_derivados import perfil
    p = perfil(iso, "YL")
    return p if p is not None and p[0] == ih[0] else None


def capital_humano_por_crianca(iso: str):
    """Razão de Lee & Mason (2010): gasto médio em educação e saúde por pessoa de 0 a 25 anos ÷ renda média do trabalho de 30 a 49 anos
    (mesmo perfil, mesmo ano). Adimensional. None se faltar IHC ou YL no mesmo ano."""
    ih, y = serie(iso, "IHC"), renda_trabalho(iso)
    if ih is None or y is None:
        return None
    ren = float(y[1][30:50].mean())
    return {"razao": float(ih[1][: IDADE_JOVEM_ATE + 1].mean()) / ren, "ano": ih[0]} if ren > 0 else None
