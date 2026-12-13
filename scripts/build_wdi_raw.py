"""
Reconstrói data/raw/wdi_glocalizacao.csv: três séries do Banco Mundial (WDI) para os 30 países, base do Fator L e do λ (proxy).

Indicadores (WDI, licença CC BY 4.0, https://data.worldbank.org/):
  NE.IMP.GNFS.ZS  importações de bens e serviços (% do PIB)
  NV.IND.TOTL.ZS  indústria, incluindo construção, valor adicionado (% do PIB)
  SL.IND.EMPL.ZS  emprego na indústria (% do emprego total; estimativa modelada da OIT)

Para cada país e indicador fica o último ano com valor entre 2018 e 2024.
Uso:  python scripts/build_wdi_raw.py [--output CAMINHO]
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.config import PAISES  # noqa: E402

INDICADORES = ["NE.IMP.GNFS.ZS", "NV.IND.TOTL.ZS", "SL.IND.EMPL.ZS"]
ANO_MIN, ANO_MAX = 2018, 2024


def baixar(indicador: str, codigos: list[str]) -> list[dict]:
    url = (f"https://api.worldbank.org/v2/country/{';'.join(codigos)}/indicator/{indicador}"
           f"?format=json&date={ANO_MIN}:{ANO_MAX}&per_page=2000")
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "AINU.Systems-research"}), timeout=90) as r:
        j = json.loads(r.read())
    return j[1] or []


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", default=str(RAIZ / "data" / "raw" / "wdi_glocalizacao.csv"))
    args = p.parse_args()
    codigos = sorted(PAISES)
    linhas = ["pais_codigo,indicador,ano,valor"]
    for ind in INDICADORES:
        melhor: dict[str, tuple[int, float]] = {}
        for x in baixar(ind, codigos):
            if x["value"] is None:
                continue
            iso, ano = x["countryiso3code"], int(x["date"])
            if iso not in melhor or ano > melhor[iso][0]:
                melhor[iso] = (ano, float(x["value"]))
        for iso in codigos:
            if iso in melhor:
                linhas.append(f"{iso},{ind},{melhor[iso][0]},{melhor[iso][1]:.4f}")
            else:
                print(f"[sem dado] {iso} {ind}")
    Path(args.output).write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"[ok] {len(linhas) - 1} linhas em {args.output}")


if __name__ == "__main__":
    main()
