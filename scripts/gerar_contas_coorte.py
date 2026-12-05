"""
Gera data/contas_coorte/base.json: totais anuais por faixa de idade (Descendentes, Estruturadores, Ascendentes) usados por
src/contas_coorte.py. Só agregados derivados vão para o repositório; os arquivos de origem não são redistribuídos aqui.

Origem de cada país (baixar na fonte e apontar o caminho):
  ITA 2023  European National Transfer Accounts 2.0.1, CSV por idade e sexo (--enta)
  JPN 2019  IPSS, NTA_profile2019_public_v300.xlsx (--ipss)
  KOR 2024  KOSIS, três tabelas lidas na página e salvas em CSV (--kosis)
  CRI 2013  CCP-UCR, CNT_CR2013.xlsx (--ccp) e população da ONU de 2013 em data/raw/_cache/hist.csv.gz (--hist)

Rodar da raiz:
  python scripts/gerar_contas_coorte.py --enta ENTA.csv --ipss IPSS.xlsx --kosis PASTA --ccp CNT_CR2013.xlsx
"""

from __future__ import annotations

import argparse
import collections
import csv
import json
import sys
import warnings
from datetime import date
from pathlib import Path

import openpyxl
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.projecao import ANO_BASE, projetar  # noqa: E402

SAIDA = RAIZ / "data" / "contas_coorte" / "base.json"
GRUPOS = ("D", "E", "A")
CORTES = {"ITA": (22, 61), "KOR": (22, 61), "JPN": (24, 63), "CRI": (22, 61)}  # (última idade D, primeira idade A)


def somar(serie: dict, cortes: tuple) -> dict:
    """{idade: valor} -> totais por faixa."""
    d, a = cortes
    return {
        "D": sum(v for i, v in serie.items() if i <= d),
        "E": sum(v for i, v in serie.items() if d < i < a),
        "A": sum(v for i, v in serie.items() if i >= a),
    }


def italia(caminho: Path) -> dict:
    """Totais em bilhões de euros; população em milhares."""
    d = collections.defaultdict(dict)
    with open(caminho, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["SEX"] == "Total" and r["YEAR"] == "2023" and r["VALUE"] != "":
                d[r["IND"]][int(r["AGE"])] = float(r["VALUE"])
    pop = d["POP"]

    def ag(*variaveis):
        return somar({i: sum(d[v].get(i, 0) for v in variaveis) * pop[i] / 1e9 for i in pop}, CORTES["ITA"])

    return dict(
        ano=2023, moeda="EUR", escala="bilhoes",
        pop_mil={k: v / 1e3 for k, v in somar(dict(pop), CORTES["ITA"]).items()},
        renda_trabalho=ag("YL"), consumo=ag("C"), servicos=ag("CGE", "CGH", "CGX"),
        pensoes=ag("TGICPEN"), familia_publica=ag("TGICF"), outras_transferencias=ag("TGICU", "TGICX"),
        estado_recebido=ag("TGI"), tributos=ag("TGO"), familia_privada_saldo=ag("TF"),
    )


def japao(caminho: Path) -> dict:
    """Totais em trilhões de ienes; população em milhares."""
    linhas = list(openpyxl.load_workbook(caminho, read_only=True, data_only=True)["population_aggregate"].iter_rows(values_only=True))
    cab = linhas[0]
    t = {int(r[3]): r for r in linhas[1:] if r[2] == "total"}

    def ag(*variaveis):
        return somar({i: sum(float(t[i][cab.index(v)] or 0) for v in variaveis) / 1000 for i in t}, CORTES["JPN"])

    return dict(
        ano=2019, moeda="JPY", escala="trilhoes",
        pop_mil=somar({i: float(t[i][1]) for i in t}, CORTES["JPN"]),
        renda_trabalho=ag("yl"), consumo=ag("c"), servicos=ag("tgci", "tgei", "tghi", "tgli", "tgxii"),
        pensoes=ag("tgsoai"), familia_publica=ag("tgjteatei"), outras_transferencias=ag("tgrosaii", "tgempi", "tgxci"),
        estado_recebido=ag("tgi"), tributos=ag("tgo"), familia_privada_saldo=ag("tf"),
    )


def costa_rica(caminho: Path, hist: Path) -> dict:
    """Totais em bilhões de colones; população em milhares. O perfil per capita está em mil colones."""
    linhas = list(openpyxl.load_workbook(caminho, read_only=True, data_only=True)["NTA-CR2013"].iter_rows(values_only=True))
    cab = next(r for r in linhas if r[1] == "VarName")
    cols = [(i, int(str(x).replace("+", ""))) for i, x in enumerate(cab) if i >= 5 and x is not None and str(x).replace("+", "").isdigit()]
    perfis = {r[1]: {idade: float(r[i] or 0) for i, idade in cols} for r in linhas if r[1] and r[1] != "VarName"}
    h = pd.read_csv(hist, usecols=["ISO3_code", "Time", "AgeGrpStart", "PopTotal"], low_memory=False)
    h = h[(h.ISO3_code == "CRI") & (h.Time.astype(int) == 2013)]
    onu = {int(i): float(v) for i, v in zip(h.AgeGrpStart, h.PopTotal)}
    topo = cols[-1][1]
    pop = {i: onu.get(i, 0) for i in range(topo)}
    pop[topo] = sum(v for i, v in onu.items() if i >= topo)

    def ag(*variaveis):
        return somar({i: sum(perfis[v].get(i, 0) for v in variaveis) * pop.get(i, 0) / 1e3 for i in pop}, CORTES["CRI"])

    return dict(
        ano=2013, moeda="CRC", escala="bilhoes",
        pop_mil=somar(pop, CORTES["CRI"]),
        renda_trabalho=ag("YL"), consumo=ag("C"), servicos=ag("TGEI", "TGHI", "TGXII"),
        pensoes=ag("TGSOAI"), familia_publica=None, outras_transferencias=ag("TGSI"),
        estado_recebido=ag("TGI"), tributos=ag("TGO"), familia_privada_saldo=ag("TF"),
    )


def coreia(pasta: Path) -> dict:
    """Totais em trilhões de won; população em milhares (projeção do repositório, 2024). Transferências públicas e privadas em saldo."""
    def numero(x):
        return 0.0 if x in ("-", "") else float(x)

    def ler(nome):
        with open(pasta / nome, encoding="utf-8-sig") as f:
            return {int(r["idade"]): r for r in csv.DictReader(f, delimiter=";")}

    realoc = ler("kosis_realocacao_por_idade_2024_bilhoes_won.csv")
    ciclo = ler("kosis_ciclo_de_vida_total_2024_bilhoes_won.csv")

    def ag(tabela, *variaveis):
        return somar({i: sum(numero(tabela[i][v]) for v in variaveis) / 1000 for i in tabela}, CORTES["KOR"])

    with open(pasta / "kosis_tempo_sem_pagamento_por_grupo_2024_bilhoes_won.csv", encoding="utf-8-sig") as f:
        tempo = {r["grupo"]: {k: float(v) / 1000 for k, v in r.items() if k not in ("sexo", "grupo")}
                 for r in csv.DictReader(f, delimiter=";") if r["sexo"] == "total"}
    pk = projetar("KOR").pop.sum(axis=0)[:, 2024 - ANO_BASE]
    if pk.sum() < 2e6:                      # população em milhares
        pk = pk * 1000
    return dict(
        ano=2024, moeda="KRW", escala="trilhoes",
        pop_mil={k: v / 1000 for k, v in somar({i: float(pk[i]) for i in range(101)}, CORTES["KOR"]).items()},
        renda_trabalho=ag(ciclo, "renda_trabalho"), consumo=ag(ciclo, "consumo"), servicos=ag(ciclo, "c_pub_educacao", "c_pub_saude", "c_pub_outros"),
        pensoes_protecao_social=ag(realoc, "tp_aposentadoria", "tp_protecao_social"),
        estado_saldo=ag(realoc, "transf_publica"), familia_privada_saldo=ag(realoc, "transf_privada"),
        tempo_saldo_dado={g: -tempo[g]["tr"] for g in GRUPOS},     # trilhões de won; negativo = recebe mais do que dá
    )


def arredondar(x):
    if isinstance(x, dict):
        return {k: arredondar(v) for k, v in x.items()}
    return round(x, 6) if isinstance(x, float) else x


def main() -> None:
    warnings.filterwarnings("ignore")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--enta", type=Path, required=True)
    p.add_argument("--ipss", type=Path, required=True)
    p.add_argument("--kosis", type=Path, required=True)
    p.add_argument("--ccp", type=Path, required=True)
    p.add_argument("--hist", type=Path, default=RAIZ / "data" / "raw" / "_cache" / "hist.csv.gz")
    a = p.parse_args()
    base = {
        "gerado_em": date.today().isoformat(),
        "observacao": "Totais anuais por faixa de idade, derivados das fontes citadas em docs/contas_coorte_fonte.md. D = Descendentes; E = Estruturadores; A = Ascendentes.",
        "cortes": {k: list(v) for k, v in CORTES.items()},
        "paises": {"ITA": italia(a.enta), "KOR": coreia(a.kosis), "JPN": japao(a.ipss), "CRI": costa_rica(a.ccp, a.hist)},
    }
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text(json.dumps(arredondar(base), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("ok", SAIDA.relative_to(RAIZ))


if __name__ == "__main__":
    main()
