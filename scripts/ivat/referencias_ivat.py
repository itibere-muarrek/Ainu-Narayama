"""Referências e listas de concorrentes do IVAT (ordem do autor, 22/12/2026).

Prioridade: os cinco países selecionados (BRA, ITA, JPN, KOR, CRI); depois da varredura deles, os demais países do painel de 30
com N* (data/publicado/n_estrela.json). Quem está ativo como referência fica em data/ivat/registro/referencias.csv (coluna ativo).
Concorrentes de cada referência = exportadores que, em ordem de valor, cobrem 90% das importações do setor:
  1. data/ivat/raw/fornecedores_lista.csv (lista conferida, seis países);
  2. para as demais, OCDE TiVA 2024 (data/ivat/raw/oecd_bilateral.csv, setor C13T15);
  3. sem TiVA, data/ivat/raw/importacoes_origem_g2.csv (coletado pelos agentes, com fonte).
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data/ivat/raw"
REF = RAIZ / "data/ivat/registro/referencias.csv"
COBERTURA = 0.90


def referencias() -> list[str]:
    """Só entram nas análises (e na publicação) os países com ativo = sim. Regra do autor (22/12/2026): os demais só são
    publicados depois de terem dados completos e compatíveis com os dos selecionados e de liberados por ele
    (colunas completo_compativel e liberado_pelo_autor); os agentes coletam, mas não ativam nem liberam."""
    r = pd.read_csv(REF)
    ok = r.ativo.eq("sim") & r.liberado_pelo_autor.eq("sim")
    return list(r.loc[ok, "pais"])


def _cobrir(d: pd.DataFrame) -> pd.DataFrame:
    d = d[d.parceiro != d.pais].sort_values("imgr_musd", ascending=False)
    d["parte"] = d.imgr_musd / d.imgr_musd.sum()
    corte = d.parte.cumsum().shift(fill_value=0) < COBERTURA
    return d[corte]


def lista() -> pd.DataFrame:
    base = pd.read_csv(RAW / "fornecedores_lista.csv")
    partes = [base]
    tem = set(base.pais)
    refs = [p for p in referencias() if p not in tem]
    if refs:
        b = pd.read_csv(RAW / "oecd_bilateral.csv")
        b = b[(b.setor == "C13T15") & b.codigo.isin(refs) & (b.imgr_musd > 0)].rename(columns={"codigo": "pais"})
        for p, g in b.groupby("pais"):
            partes.append(_cobrir(g[["pais", "parceiro", "imgr_musd"]].copy()))
        falta = [p for p in refs if p not in set(b.pais)]
        o = pd.read_csv(RAW / "importacoes_origem_g2.csv")
        for p, g in o[o.pais.isin(falta)].groupby("pais"):
            partes.append(_cobrir(g[["pais", "parceiro", "imgr_musd"]].copy()))
    return pd.concat(partes, ignore_index=True)[["pais", "parceiro", "imgr_musd", "parte"]]
