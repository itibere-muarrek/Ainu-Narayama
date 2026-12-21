"""
IVAT · tarifas aplicadas entre cada país das planilhas e os países que exportam para ele, nos dois sentidos, no setor G2.

Fonte: Banco Mundial, WITS (UNCTAD TRAINS), indicadores de tarifa por grupo de produtos (tradestats-tariff):
  AHS-SMPL-AVRG  tarifa efetivamente aplicada (preferencial onde houver, senão NMF), média simples das linhas
  AHS-WGHTD-AVRG a mesma, ponderada pelas importações
Grupos do setor G2: 50-63_TextCloth (têxteis e vestuário), 64-67_Footwear (calçados), 41-43_HidesSkins (couros e peles).
Para cada par e sentido, o ano mais recente com dado entre 2025 e 2018 (dado realizado). Cache em data/ivat/raw/.cache_wits/.
Saída: data/ivat/raw/tarifas_g2.csv (importador, exportador, grupo, indicador, ano, tarifa_pct).
Uso: python scripts/ivat/coletar_tarifas.py
"""

from __future__ import annotations

import re
import time
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data" / "ivat" / "raw"; CACHE = RAW / ".cache_wits"
URL = "https://wits.worldbank.org/API/V1/SDMX/V21/datasource/tradestats-tariff/reporter/{r}/year/{a}/partner/{p}/product/{g}/indicator/{i}"
GRUPOS = {"50-63_TextCloth": "têxteis e vestuário", "64-67_Footwear": "calçados", "41-43_HidesSkins": "couros e peles"}
INDICADORES = ("AHS-SMPL-AVRG", "AHS-WGHTD-AVRG")
ANOS = range(2025, 2017, -1)


def valor(r: str, p: str, g: str, i: str, a: int):
    arq = CACHE / f"{r}_{p}_{g}_{i}_{a}.xml"
    if not arq.exists():
        for t in range(4):
            try:
                req = urllib.request.Request(URL.format(r=r, a=a, p=p, g=g, i=i), headers={"User-Agent": "Mozilla/5.0 (AINU.Systems research)"})
                with urllib.request.urlopen(req, timeout=120) as resp:
                    arq.write_bytes(resp.read()); break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    arq.write_bytes(b""); break       # 404: sem dado para o par e o ano
                time.sleep(10 * (t + 1))              # recusa ou limite: tenta de novo, sem gravar
            except Exception:
                time.sleep(5 * (t + 1))
        time.sleep(0.3)
    m = re.search(rb'OBS_VALUE="([^"]+)"', arq.read_bytes() if arq.exists() else b"")
    return float(m.group(1)) if m else None


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    lista = pd.read_csv(RAW / "fornecedores_lista.csv")
    import sys
    alvo = sys.argv[1:] or sorted(set(lista.pais))             # ex.: python scripts/ivat/coletar_tarifas.py BRA
    pares = {(x, b) for x, b in zip(lista.pais, lista.parceiro) if re.fullmatch(r"[A-Z]{3}", b) and x in alvo}
    pares |= {(b, x) for x, b in pares}                 # o outro sentido: o exportador tarifando o país
    linhas = []
    for n, (imp, exp) in enumerate(sorted(pares)):
        for g in GRUPOS:
            for i in INDICADORES:
                for a in ANOS:
                    v = valor(imp.lower(), exp.lower(), g, i, a)
                    if v is not None:
                        linhas.append({"importador": imp, "exportador": exp, "grupo": g, "indicador": i, "ano": a, "tarifa_pct": round(v, 3)}); break
        if n % 20 == 0: print(n, "de", len(pares), flush=True)
    d = pd.DataFrame(linhas, columns=["importador", "exportador", "grupo", "indicador", "ano", "tarifa_pct"]); d.to_csv(RAW / "tarifas_g2.csv", index=False, lineterminator="\n")
    print(f"{len(d)} valores · pares com dado: {d[['importador', 'exportador']].drop_duplicates().shape[0]} de {len(pares)}")


if __name__ == "__main__":
    main()
