"""
Registro único do N* (AINU.Systems): um número, um lugar.

Todo valor do N* publicado (ainu.systems, narayama.live, páginas de conceito, aplicativo e tabelas da EcoPol) sai daqui.
O registro é gerado a partir do cálculo (data/processed/n_index_2024.csv, produzido por src.data_pipeline) por
scripts/publicar_registro_n.py, com o Reino Unido pelos seus quatro países
(n_index_reino_unido_2024.csv, de scripts/build_reino_unido.py; ordem do autor, 31/12/2026), e gravado em data/publicado/n_estrela.json (e .csv, para o conjunto de dados citável).

`atualizado_em` só muda quando algum valor muda: regenerar sem mudança não mexe no arquivo.
"""

from __future__ import annotations

import csv
import json
from datetime import date
from pathlib import Path

import pandas as pd

from src.config import COMPOSICAO_PERFIL_POR_PAIS, LIMIARES_5_ZONAS_NORMALIZADOS, PAISES, PAISES_REINO_UNIDO, PAISES_SITES, cortes_por_composicao

RAIZ = Path(__file__).resolve().parent.parent
CSV_CALCULO = RAIZ / "data" / "processed" / "n_index_2024.csv"
CSV_REINO_UNIDO = CSV_CALCULO.with_name("n_index_reino_unido_2024.csv")
CONJUNTO_REINO_UNIDO = CSV_CALCULO.with_name("reino_unido_conjunto.json")
REGISTRO = RAIZ / "data" / "publicado" / "n_estrela.json"
REGISTRO_CSV = REGISTRO.with_suffix(".csv")
ANO_DADO = 2024
CAMPOS = ["n_estrela", "n_base", "ngii_obs", "fator_geracional", "fator_alocativo", "farol", "status", "populacao"]
SIGLA_ZONA = {"Saturação": "PEEC", "Populacional": "TP", "Equilíbrio": "PEA", "Acelerada": "TA", "Colapso": "PEC"}


def sigla_zona(status: str) -> str:
    return next(v for k, v in SIGLA_ZONA.items() if k in status)


def _rotulo(comp: dict) -> str:
    return "/".join(f"{p}{round(w * 100):g}" for p, w in sorted(comp.items()))


def calculo() -> pd.DataFrame:
    """O cálculo dos 33 países dos sites: os 30 da ONU, com os quatro do Reino Unido no lugar do Reino Unido."""
    df, ru = pd.read_csv(CSV_CALCULO), pd.read_csv(CSV_REINO_UNIDO)
    assert len(df) == 30 and set(df.codigo) == set(PAISES), "o cálculo deve ter os 30 países da ONU"
    assert set(ru.codigo) == set(PAISES_REINO_UNIDO), "faltam países do Reino Unido"
    df = pd.concat([df[df.codigo != "GBR"], ru.dropna(axis=1, how="all")], ignore_index=True)
    assert set(df.codigo) == set(PAISES_SITES)
    return df


def historico() -> pd.DataFrame:
    """N* por ano dos 33 países dos sites (os quatro do Reino Unido a partir de 2010)."""
    d = RAIZ / "data" / "processed"; h = pd.read_csv(d / "n_index_historico.csv")
    return pd.concat([h[h.codigo != "GBR"], pd.read_csv(d / "n_index_historico_reino_unido.csv")], ignore_index=True)


def montar() -> dict:
    """Registro a partir do cálculo. Valores com 4 casas, como no cálculo."""
    df = calculo()
    paises = []
    for r in df.sort_values("n_estrela", ascending=False).itertuples():
        comp = COMPOSICAO_PERFIL_POR_PAIS[r.codigo]; base_max, topo_min = cortes_por_composicao(comp)
        fa = None if pd.isna(r.fator_alocativo) else round(float(r.fator_alocativo), 4)
        paises.append({
            "iso": r.codigo, "nome": PAISES_SITES[r.codigo]["nome"],
            "n_estrela": round(float(r.n_estrela), 4), "zona": r.status, "zona_sigla": sigla_zona(r.status),
            "n_base": round(float(r.n_base), 4), "ngii_obs": round(float(r.ngii_obs), 4), "fator_geracional": round(float(r.fator_geracional), 4),
            "fator_alocativo": fa, "farol": r.farol if isinstance(r.farol, str) and fa is not None else None,
            "populacao_milhoes": round(float(r.populacao), 3),
            "composicao": _rotulo(comp), "cortes": {"descendentes_ate": base_max, "ascendentes_desde": topo_min},
        })
    lim = LIMIARES_5_ZONAS_NORMALIZADOS
    return {
        "nome": "AINU.Systems — Índice de Narayama Sistêmico (N*_Obs)",
        "ano_do_dado": ANO_DADO,
        "metodo": "N* = √(NGII_Obs × Fator_Geracional); zonas PEC < 0,71 ≤ TA < 0,90 ≤ PEA < 1,40 ≤ TP < 2,00 ≤ PEEC; "
                  "farol: Fator_Alocativo = C(0–25)/C(65+), + acima de 1,10, − abaixo de 0,90, n entre os dois",
        "fontes": ["UN World Population Prospects 2024 (variante média)", "National Transfer Accounts (perfis de consumo por idade)",
                   "Inglaterra, Escócia, País de Gales e Irlanda do Norte: ONS, NRS e NISRA (2024)"],
        "limiares": {k: round(v, 4) for k, v in lim.items()},
        "farol_cobertura": f"{sum(p['farol'] is not None for p in paises)} de {len(paises)}",
        "reino_unido": {"paises": list(PAISES_REINO_UNIDO), **json.loads(CONJUNTO_REINO_UNIDO.read_text(encoding="utf-8"))},
        "paises": paises,
    }


def carregar() -> dict:
    return json.loads(REGISTRO.read_text(encoding="utf-8"))


def como_dataframe() -> pd.DataFrame:
    """O registro com os nomes de coluna do cálculo (codigo, n_estrela, status, ...), para os geradores das páginas."""
    r = carregar()["paises"]
    return pd.DataFrame([{"codigo": p["iso"], "n_estrela": p["n_estrela"], "n_base": p["n_base"], "ngii_obs": p["ngii_obs"],
                          "fator_geracional": p["fator_geracional"], "fator_alocativo": p["fator_alocativo"], "farol": p["farol"],
                          "status": p["zona"], "populacao": p["populacao_milhoes"]} for p in r])


def como_linhas() -> list[dict]:
    """Igual ao csv.DictReader do cálculo (valores em texto), para os geradores que leem linha a linha."""
    return [{k: ("" if v is None or (isinstance(v, float) and pd.isna(v)) else str(v)) for k, v in row.items()}
            for row in como_dataframe().to_dict("records")]


def publicar() -> bool:
    """Grava o registro. Devolve True se algum valor mudou."""
    novo = montar()
    antigo = json.loads(REGISTRO.read_text(encoding="utf-8")) if REGISTRO.exists() else None
    if antigo and {k: v for k, v in antigo.items() if k not in ("atualizado_em", "versao")} == novo:
        return False
    hoje = date.today()
    novo = {"versao": hoje.strftime("%Y-%m"), "atualizado_em": hoje.isoformat(), **novo}
    REGISTRO.parent.mkdir(parents=True, exist_ok=True)
    REGISTRO.write_text(json.dumps(novo, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with REGISTRO_CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["iso", "pais", "n_estrela", "zona", "n_base", "ngii_obs", "fator_geracional", "fator_alocativo", "farol",
                    "populacao_milhoes", "composicao", "descendentes_ate", "ascendentes_desde", "ano_do_dado", "versao"])
        for p in novo["paises"]:
            w.writerow([p["iso"], p["nome"], p["n_estrela"], p["zona_sigla"], p["n_base"], p["ngii_obs"], p["fator_geracional"],
                        "" if p["fator_alocativo"] is None else p["fator_alocativo"], p["farol"] or "", p["populacao_milhoes"],
                        p["composicao"], p["cortes"]["descendentes_ate"], p["cortes"]["ascendentes_desde"], ANO_DADO, novo["versao"]])
    return True
