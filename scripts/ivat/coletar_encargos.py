"""
Base do IVAT · coleta dos encargos por país (OCDE, API SDMX, sem cadastro, licença CC BY 4.0). Decisão do autor de
13/12/2026: isometria de encargos entre trabalho, automação, meio ambiente e regulação.

Fontes:
  Global Revenue Statistics (DF_RSGLOBAL)    trabalho: contribuições sociais (2000) e impostos sobre a folha (3000),
                                             arrecadação do governo geral (S13) em % do PIB
  Corporate Tax Statistics, Effective tax rates (DF_ETR_BASELINE)
                                             automação: taxa efetiva marginal (EMTR) sobre investimento novo em
                                             máquinas e equipamentos (TAN) e em software adquirido (AWS), cenário de
                                             juros e inflação fixos; COMPOSITE como referência
  Environmental Policy Stringency (DF_EPS)  meio ambiente: índice de rigor da política ambiental, 0 a 6
  OIT, ILOSTAT (LAP_2GDP_NOC_RT_A)           renda do trabalho: participação do trabalho na renda, % do PIB
                                             (estimativas modeladas da OIT), denominador do τ efetivo
O bloco de regulação vem do WGI (qualidade regulatória), já coletado por coletar_wgi.py.

Saída: data/ivat/raw/oecd_encargos.csv  (codigo, bloco, indicador, ano, valor)
Uso:   python scripts/ivat/coletar_encargos.py
"""

from __future__ import annotations

import io
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src.config import PAISES  # noqa: E402

SAIDA = RAIZ / "data" / "ivat" / "raw" / "oecd_encargos.csv"
BASE = "https://sdmx.oecd.org/public/rest/data/"
UA = {"User-Agent": "AINU.Systems-research", "Accept": "application/vnd.sdmx.data+csv; charset=utf-8"}
AREAS = "+".join(sorted(PAISES))
CONSULTAS = {
    "trabalho": f"OECD.CTP.TPS,DSD_REV_COMP_GLOBAL@DF_RSGLOBAL,/{AREAS}.TAX_REV.S13.T_2000+T_3000._T.PT_B1GQ.A?startPeriod=2015",
    "automacao": f"OECD.CTP.TPS,DSD_ETR@DF_ETR_BASELINE,/{AREAS}.A.EMTR..BASELINE.FIXED.TAN+AWS+COMPOSITE._Z?startPeriod=2017",
    "ambiente": f"OECD.ECO.MAD,DSD_EPS@DF_EPS,/{AREAS}.A.POL_STRINGENCY.EPS?startPeriod=2010",
}
ILO = "https://rplumber.ilo.org/data/indicator/?id=LAP_2GDP_NOC_RT_A&ref_area={areas}&timefrom=2015&format=.csv"
INDICADOR = {"trabalho": "STANDARD_REVENUE", "automacao": "ETR_TAX_TYPE", "ambiente": "CLIM_POL"}


def baixar(q: str) -> pd.DataFrame:
    for tentativa in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + q, headers=UA), timeout=600) as r:
                texto = r.read().decode("utf-8-sig")
            time.sleep(5)  # limite de uso da API da OCDE
            return pd.read_csv(io.StringIO(texto))
        except Exception as e:  # noqa: BLE001
            print(f"[aviso] tentativa {tentativa + 1}: {e}")
            time.sleep(30 * (tentativa + 1))
    raise RuntimeError("OCDE não respondeu")


def main() -> None:
    linhas = []
    for bloco, q in CONSULTAS.items():
        d = baixar(q)
        linhas.append(pd.DataFrame({"codigo": d["REF_AREA"], "bloco": bloco, "indicador": d[INDICADOR[bloco]],
                                    "ano": d["TIME_PERIOD"], "valor": d["OBS_VALUE"]}))
        print(f"[ok] {bloco}: {d.REF_AREA.nunique()} países, {d.TIME_PERIOD.min()}–{d.TIME_PERIOD.max()}")
    with urllib.request.urlopen(urllib.request.Request(ILO.format(areas="+".join(sorted(PAISES))), headers=UA),
                                timeout=300) as r:
        o = pd.read_csv(io.StringIO(r.read().decode("utf-8-sig")))
    linhas.append(pd.DataFrame({"codigo": o["ref_area"], "bloco": "renda_trabalho", "indicador": "LAP_2GDP",
                                "ano": o["time"], "valor": o["obs_value"]}))
    print(f"[ok] renda_trabalho (OIT): {o.ref_area.nunique()} países, {o.time.min()}–{o.time.max()}")
    out = pd.concat(linhas, ignore_index=True).sort_values(["bloco", "codigo", "indicador", "ano"])
    out.to_csv(SAIDA, index=False, lineterminator="\n")
    print(f"[ok] {SAIDA.relative_to(RAIZ)}: {len(out)} linhas")


if __name__ == "__main__":
    main()
