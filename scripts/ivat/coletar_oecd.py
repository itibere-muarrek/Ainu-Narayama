"""
Base do IVAT · coleta setorial e bilateral da OCDE (API SDMX, sem cadastro).

Fontes (OECD, licença CC BY 4.0):
  TiVA 2026 (Trade in Value Added), Principal Indicators, levels   -> L setorial e comércio bilateral
  TiM 2025 (Trade in Employment)                                     -> λ setorial (produtividade) e participação do trabalho

Saídas (data/ivat/raw/):
  oecd_setores.csv     codigo, setor, medida, unidade, mult, ano, valor
                        medidas TiVA (parceiro = mundo): PROD produção, VALU valor adicionado, EXGR exportações, IMGR importações
                        medidas TiM: EMPN pessoas ocupadas, VALU_EMPN valor adicionado por pessoa ocupada, LABR remuneração do trabalho
                        para os 30 países do AINU cobertos pela OCDE, 45 setores + total (_T), de ANO_INICIAL ao último ano
  oecd_bilateral.csv   codigo (importador), parceiro (exportador), setor, ano, imgr
                        importações brutas por setor e parceiro, só o último ano do TiVA, para os 21 países com NTA

As edições ficam em EDICOES: quando a OCDE publicar uma nova (o vigia do dia 6 avisa), trocar aqui e rodar de novo.
Uso:  python scripts/ivat/coletar_oecd.py
"""

from __future__ import annotations

import csv
import io
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src.config import PAISES  # noqa: E402
from src.nta_derivados import NOME_NTA_IVAT  # noqa: E402

PASTA = RAIZ / "data" / "ivat" / "raw"
ANO_INICIAL = 2018
EDICOES = {
    "tiva": ("https://sdmx.oecd.org/sti-public/rest", "OECD.STI.PIE,DSD_TIVA_MAINLV@DF_MAINLV,1.2"),
    "tim": ("https://sdmx.oecd.org/public/rest", "OECD.STI.PIE,DSD_TIM_2025@DF_TIM_2025,1.0"),
}
# 45 setores da matriz insumo-produto da OCDE (ISIC rev. 4) + total da economia.
SETORES = ["_T", "A01_02", "A03", "B05_06", "B07_08", "B09", "C10T12", "C13T15", "C16", "C17_18", "C19", "C20", "C21",
           "C22", "C23", "C24", "C25", "C26", "C27", "C28", "C29", "C30", "C31T33", "D", "E", "F", "G", "H49", "H50",
           "H51", "H52", "H53", "I", "J58T60", "J61", "J62_63", "K", "L", "M", "N", "O", "P", "Q", "R", "S", "T"]
AGREGADOS = {"G20"}  # códigos de 3 letras que não são países
UA = {"User-Agent": "AINU.Systems-research", "Accept": "application/vnd.sdmx.data+csv; charset=utf-8"}
PAUSA = 3  # segundos entre consultas (limite de uso da API da OCDE)


def consulta(fonte: str, chave: str, params: str) -> list[dict]:
    base, fluxo = EDICOES[fonte]
    url = f"{base}/data/{fluxo}/{chave}?{params}"
    for tentativa in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r:
                texto = r.read().decode("utf-8-sig")
            time.sleep(PAUSA)
            return list(csv.DictReader(io.StringIO(texto)))
        except urllib.error.HTTPError as e:
            if e.code == 404:  # "NoResultsFound": nenhum dado para a consulta
                time.sleep(PAUSA)
                return []
            if tentativa == 5:
                raise
            # 429 = limite de consultas da API: esperar o que o servidor pede (ou 2 minutos)
            espera = int(e.headers.get("Retry-After") or 0) or (120 if e.code == 429 else 15 * (tentativa + 1))
            print(f"[aviso] HTTP {e.code}; nova tentativa em {espera} s")
            time.sleep(espera)
        except Exception:
            if tentativa == 5:
                raise
            time.sleep(15 * (tentativa + 1))
    return []


def main() -> None:
    # Poucas consultas grandes (todos os países de uma vez): a API da OCDE limita o número de chamadas por hora.
    setores = "+".join(SETORES)
    todos = "+".join(sorted(PAISES))
    tiva = consulta("tiva", f"VALU+PROD+EXGR+IMGR.{todos}.{setores}.W.USD.A", f"startPeriod={ANO_INICIAL}")
    print(f"[ok] TiVA: {len(tiva)} observações")
    tim = consulta("tim", f"EMPN+VALU_EMPN+LABR.{todos}.{setores}.W..A", f"startPeriod={ANO_INICIAL}")
    print(f"[ok] TiM: {len(tim)} observações")
    linhas_set = [(o["REF_AREA"], o["ACTIVITY"], o["MEASURE"], o["UNIT_MEASURE"], o.get("UNIT_MULT", ""),
                   int(o["TIME_PERIOD"]), float(o["OBS_VALUE"]))
                  for o in tiva + tim if o.get("OBS_VALUE") not in (None, "")]
    sem_dado = sorted(set(PAISES) - {x[0] for x in linhas_set})
    linhas_set.sort()
    with open(PASTA / "oecd_setores.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["codigo", "setor", "medida", "unidade", "mult", "ano", "valor"])
        w.writerows(linhas_set)
    print(f"[ok] {len(linhas_set)} linhas em data/ivat/raw/oecd_setores.csv · sem dados na OCDE: {', '.join(sem_dado) or 'nenhum'}")

    ultimo = max((a for c, s, m, u, k, a, v in linhas_set if m == "IMGR"), default=None)
    if ultimo is None:
        raise SystemExit("TiVA sem importações: não há como montar o bilateral")
    linhas_bi = []
    nta = sorted(NOME_NTA_IVAT)
    for i in range(0, len(nta), 7):  # 3 consultas de 7 países
        grupo = nta[i:i + 7]
        dados = consulta("tiva", f"IMGR.{'+'.join(grupo)}.{setores}..USD.A", f"startPeriod={ultimo}&endPeriod={ultimo}")
        for o in dados:
            c, p = o["REF_AREA"], o["COUNTERPART_AREA"]
            if len(p) != 3 or p in AGREGADOS or p == c or o.get("OBS_VALUE") in (None, ""):
                continue
            linhas_bi.append((c, p, o["ACTIVITY"], int(o["TIME_PERIOD"]), float(o["OBS_VALUE"])))
        print(f"[ok] bilateral {', '.join(grupo)}: {len(dados)} observações")
    linhas_bi.sort()
    with open(PASTA / "oecd_bilateral.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["codigo", "parceiro", "setor", "ano", "imgr_musd"])
        w.writerows(linhas_bi)
    print(f"[ok] {len(linhas_bi)} linhas em data/ivat/raw/oecd_bilateral.csv (ano {ultimo})")


if __name__ == "__main__":
    main()
