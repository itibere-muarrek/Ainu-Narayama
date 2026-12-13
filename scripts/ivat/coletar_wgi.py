"""
Base do IVAT · coleta do NSII (Sustentabilidade Institucional): Worldwide Governance Indicators (Banco Mundial, fonte 3).

Indicadores (nota de 0 a 100, "Governance score"):
  GOV_WGI_GE.SC  efetividade do governo
  GOV_WGI_RL.SC  Estado de direito
  GOV_WGI_RQ.SC  qualidade regulatória
Decisão de 13/12/2026: NSII = média das três notas / 100 (ver docs/ivat_dicionario.md). O cálculo fica em montar_paineis.py.

Saída: data/ivat/raw/wgi.csv  (codigo, indicador, ano, valor), 30 países do AINU, de 2018 ao último ano publicado.
Licença: WGI, CC BY 4.0 (Kaufmann e Kraay, www.govindicators.org).
Uso:  python scripts/ivat/coletar_wgi.py
"""

from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src.config import PAISES  # noqa: E402

SAIDA = RAIZ / "data" / "ivat" / "raw" / "wgi.csv"
INDICADORES = ["GOV_WGI_GE.SC", "GOV_WGI_RL.SC", "GOV_WGI_RQ.SC"]
ANO_INICIAL = 2018
UA = {"User-Agent": "AINU.Systems-research"}


def baixar(indicador: str) -> list[dict]:
    paises = ";".join(PAISES)
    url = (f"https://api.worldbank.org/v2/country/{paises}/indicator/{indicador}"
           f"?source=3&format=json&per_page=2000&date={ANO_INICIAL}:2100")
    for tentativa in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                dados = json.loads(r.read().decode("utf-8"))
            if len(dados) < 2 or dados[1] is None:
                raise RuntimeError(f"resposta sem dados: {str(dados)[:200]}")
            return dados[1]
        except Exception:
            if tentativa == 3:
                raise
            time.sleep(5 * (tentativa + 1))
    return []


def main() -> None:
    linhas = []
    for ind in INDICADORES:
        n = 0
        for o in baixar(ind):
            if o.get("value") is None:
                continue
            linhas.append((o["countryiso3code"], ind, int(o["date"]), round(float(o["value"]), 4)))
            n += 1
        print(f"[ok] {ind}: {n} valores")
    linhas.sort()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text("codigo,indicador,ano,valor\n" + "".join(f"{a},{b},{c},{d}\n" for a, b, c, d in linhas), encoding="utf-8")
    print(f"[ok] {len(linhas)} linhas em {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
