"""
Base do IVAT · regras de produção dos países que exportam para os países das planilhas, num setor (padrão: G2, ISIC C13T15).

Os exportadores de cada planilha saem das importações do país no setor (OCDE, TiVA, último ano): os que, em ordem de valor,
cobrem COBERTURA das importações. Para os que não estão entre os 30 países do AINU, coleta as mesmas fontes da base do IVAT:
  Banco Mundial, Employing Workers 2020: jornada, dias, adicional de hora extra, férias, aviso e indenização
  OIT, ILOSTAT: horas semanais (HOW_TEMP_SEX_ECO_NB_A) e participação do trabalho na renda (LAP_2GDP_NOC_RT_A)
  OCDE: contribuições sociais e impostos sobre a folha (% do PIB), EMTR de máquinas e software, rigor ambiental (EPS)
  OCDE, TiVA 2026 e TiM 2025: produção, valor adicionado, exportações, importações e remuneração do trabalho do setor
Saídas em data/ivat/raw/, nos mesmos formatos da base: fornecedores_lista.csv, fornecedores_trabalhista.csv,
fornecedores_encargos.csv, fornecedores_setores.csv.
Uso: python scripts/ivat/coletar_fornecedores.py
"""

from __future__ import annotations

import csv
import io
import re
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "scripts" / "ivat"))
from src.config import PAISES  # noqa: E402
import coletar_encargos as CE  # noqa: E402
import coletar_oecd as CO  # noqa: E402
import coletar_trabalhista as CT  # noqa: E402

PASTA = RAIZ / "data" / "ivat" / "raw"
PLANILHAS = ["BRA", "ITA", "JPN", "KOR", "CRI", "DEU"]
SETOR_ISIC, COBERTURA = "C13T15", 0.90
NOMES = {"BGD": "Bangladesh", "PAK": "Pakistan", "TUR": "Turkey", "ESP": "Spain", "AUT": "Austria", "BEL": "Belgium", "BGR": "Bulgaria",
         "CHE": "Switzerland", "COL": "Colombia", "CZE": "Czech Republic", "KHM": "Cambodia", "MMR": "Myanmar", "NLD": "Netherlands",
         "PER": "Peru", "PRT": "Portugal", "ROU": "Romania", "TUN": "Tunisia", "TWN": "Taiwan, China", "IND": "India"}


def fornecedores() -> pd.DataFrame:
    b = pd.read_csv(PASTA / "oecd_bilateral.csv"); b = b[(b.setor == SETOR_ISIC) & (b.ano == b.ano.max())]
    out = []
    for x in PLANILHAS:
        d = b[(b.codigo == x) & (b.parceiro != x) & (b.imgr_musd > 0)].sort_values("imgr_musd", ascending=False)
        tot = d.imgr_musd.sum(); d = d.assign(parte=d.imgr_musd / tot, acum=d.imgr_musd.cumsum() / tot)
        out.append(d[d.acum.shift(fill_value=0) < COBERTURA].assign(pais=x)[["pais", "parceiro", "imgr_musd", "parte"]])
    return pd.concat(out, ignore_index=True)


def main() -> None:
    f = fornecedores(); f.to_csv(PASTA / "fornecedores_lista.csv", index=False, lineterminator="\n")
    novos = sorted(p for p in set(f.parceiro) if p not in PAISES and re.fullmatch(r"[A-Z]{3}", p))
    fora = sorted(p for p in set(f.parceiro) if not re.fullmatch(r"[A-Z]{3}", p))
    print("planilhas:", f.groupby("pais").size().to_dict(), "| exportadores novos:", novos, "| agregados da OCDE (sem regras):", fora)
    # 1. trabalho (EW20 + horas da OIT)
    CT.NOMES_EW = {v: k for k, v in NOMES.items() if k in novos}
    ew = CT.employing_workers()
    o = pd.read_csv(io.StringIO(CT.ler(CT.ILO.format("+".join(novos))).decode("utf-8-sig")))
    o = o[o["classif1"].isin(["ECO_SECTOR_IND", "ECO_SECTOR_TOTAL"])]
    nome = {"ECO_SECTOR_IND": "horas_semana_industria", "ECO_SECTOR_TOTAL": "horas_semana_total"}
    hrs = pd.DataFrame({"codigo": o["ref_area"], "fonte": "OIT ILOSTAT", "indicador": o["classif1"].map(nome), "ano": o["time"], "valor": o["obs_value"], "n_unidades": 1})
    t = pd.concat([ew, hrs], ignore_index=True)[["codigo", "fonte", "indicador", "ano", "valor", "n_unidades"]].sort_values(["codigo", "indicador", "ano"])
    t.to_csv(PASTA / "fornecedores_trabalhista.csv", index=False, lineterminator="\n")
    print("trabalho:", {k: g.codigo.nunique() for k, g in t.groupby("fonte")}, "| sem EW20:", sorted(set(novos) - set(ew.codigo)))
    # 2. encargos (OCDE e OIT)
    areas = "+".join(novos); linhas = []
    for bloco, q in CE.CONSULTAS.items():
        q = re.sub(r"/[A-Z+]+\.", f"/{areas}.", q, count=1)
        try:
            d = CE.baixar(q)
            linhas.append(pd.DataFrame({"codigo": d["REF_AREA"], "bloco": bloco, "indicador": d[CE.INDICADOR[bloco]], "ano": d["TIME_PERIOD"], "valor": d["OBS_VALUE"]}))
            print(f"{bloco}: {d.REF_AREA.nunique()} países")
        except Exception as e:  # sem dado para esses países
            print(f"{bloco}: sem dado ({e})")
    o = pd.read_csv(io.StringIO(CT.ler(CE.ILO.format(areas=areas)).decode("utf-8-sig")))
    linhas.append(pd.DataFrame({"codigo": o["ref_area"], "bloco": "renda_trabalho", "indicador": "LAP_2GDP", "ano": o["time"], "valor": o["obs_value"]}))
    e = pd.concat(linhas, ignore_index=True); e.to_csv(PASTA / "fornecedores_encargos.csv", index=False, lineterminator="\n")
    print("encargos:", e.groupby("bloco").codigo.nunique().to_dict())
    # 3. setor (TiVA e TiM): o setor e o total
    st = "_T+" + SETOR_ISIC
    tiva = CO.consulta("tiva", f"VALU+PROD+EXGR+IMGR.{areas}.{st}.W.USD.A", f"startPeriod={CO.ANO_INICIAL}")
    tim = CO.consulta("tim", f"EMPN+VALU_EMPN+LABR.{areas}.{st}.W..A", f"startPeriod={CO.ANO_INICIAL}")
    s = pd.DataFrame([(r["REF_AREA"], r["ACTIVITY"], r["MEASURE"], r["UNIT_MEASURE"], r.get("UNIT_MULT", ""), int(r["TIME_PERIOD"]), float(r["OBS_VALUE"]))
                      for r in tiva + tim if r.get("OBS_VALUE") not in (None, "")], columns=["codigo", "setor", "medida", "unidade", "mult", "ano", "valor"])
    s.sort_values(["codigo", "setor", "medida", "ano"]).to_csv(PASTA / "fornecedores_setores.csv", index=False, lineterminator="\n")
    print("setor:", s.codigo.nunique(), "países com TiVA/TiM; sem:", sorted(set(novos) - set(s.codigo)))


if __name__ == "__main__":
    main()
