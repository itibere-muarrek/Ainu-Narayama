"""
Base Territorial do AINU — Brasil, municípios: exportações por município e produto (Comex Stat, MDIC), 2025.

Consulta a API pública do Comex Stat por estado (município do exportador × posição SH4, valor FOB em US$) e liga cada posição
a um dos 7 setores do IVAT (src/ivat.py, GRUPOS_7_1, ISIC rev. 4) pela correspondência entre capítulos e posições do SH e
as atividades da ISIC (regra em SETOR_SH abaixo; posições fora dela ficam em "outros").
Grava data/territorial/bra/raw/exportacoes_municipio_sh4_2025.csv.
Uso: python scripts/territorial/brasil/coletar_comex.py
"""

import json
import time
import urllib.request
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]
SAIDA = RAIZ / "data" / "territorial" / "bra" / "raw"
CACHE = SAIDA / ".cache"
# códigos de estado do próprio Comex Stat (tabela /tables/uf), diferentes dos do IBGE; só as 27 unidades da federação
UFS = [12, 27, 16, 13, 32, 23, 54, 34, 53, 21, 52, 55, 33, 42, 25, 15, 26, 22, 24, 45, 36, 11, 14, 44, 31, 41, 17]
ANO = 2025


def setor_ivat(sh4: str) -> str:
    """Posição SH4 -> setor do IVAT (ISIC rev. 4)."""
    c, p = int(sh4[:2]), int(sh4)
    if c in (1, 3, 6, 7, 8, 10, 12, 13, 14) or p in (901, 902, 4401, 4403, 5201) or c == 9 and p not in (901, 902) and p < 911:
        return "G7_alimentos_frescos"      # A01_02, A03: agricultura, pecuária, silvicultura e pesca
    if c in (2, 4, 5, 11) or 15 <= c <= 24:
        return "G4_alimentos_processados"  # C10T12: alimentos, bebidas e fumo
    if 5401 <= p <= 5406 or 5501 <= p <= 5507:
        return "outros"                    # fios e fibras sintéticos ou artificiais: química (ISIC C20), não têxtil
    if 50 <= c <= 63 or 41 <= c <= 43 or c == 64:
        return "G2_vestuario"              # C13T15: têxteis, vestuário, couro e calçados
    if c == 30:
        return "G5_farmaceuticos"          # C21
    if 8471 <= p <= 8473 or 8517 <= p <= 8531 or 8540 <= p <= 8543:
        return "G1_eletronicos"            # C26
    if 8702 <= p <= 8708:
        return "G3_autopecas"              # C29
    if c == 84 or c == 85:
        return "G6_maquinas"               # C27, C28
    return "outros"


def baixar(uf: int) -> list:
    arq = CACHE / f"comex_{ANO}_uf{uf}.json"
    if arq.exists():
        return json.loads(arq.read_text(encoding="utf-8"))
    corpo = json.dumps({"flow": "export", "monthDetail": False, "period": {"from": f"{ANO}-01", "to": f"{ANO}-12"},
                        "filters": [{"filter": "state", "values": [uf]}], "details": ["city", "heading"], "metrics": ["metricFOB"]}).encode()
    for tent in range(5):
        try:
            req = urllib.request.Request("https://api-comexstat.mdic.gov.br/cities", data=corpo, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=300) as r:
                d = json.load(r)["data"]["list"]
            arq.write_text(json.dumps(d), encoding="utf-8"); time.sleep(1)
            return d
        except Exception as e:
            print("  nova tentativa", uf, e, flush=True); time.sleep(10 * (tent + 1))
    raise RuntimeError(uf)


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    cid = json.load(urllib.request.urlopen("https://api-comexstat.mdic.gov.br/tables/cities?language=pt", timeout=60))["data"]
    # os códigos de município do Comex Stat não seguem um só padrão de estado: liga-se pelo nome ("Município - UF"), igual ao do IBGE
    import unicodedata
    norm = lambda x: unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower().replace("'", "").replace("-", " ").replace("  ", " ").strip()
    ibge = pd.read_csv(SAIDA / "pop_idade_2022.csv", usecols=["cod_mun", "municipio"], dtype={"cod_mun": str}).drop_duplicates()
    codigo = {norm(m): c for c, m in zip(ibge.cod_mun, ibge.municipio)}
    linhas = []
    for uf in UFS:
        for r in baixar(uf):
            linhas.append({"cod_mun": codigo.get(norm(r["noMunMinsgUf"])), "municipio": r["noMunMinsgUf"], "sh4": r["headingCode"], "produto": r["heading"],
                           "fob_usd": float(r["metricFOB"]), "setor_ivat": setor_ivat(r["headingCode"]), "ano": ANO})
        print("UF", uf, len(linhas), flush=True)
    df = pd.DataFrame(linhas)
    sem = df[df.cod_mun.isna()]
    print(f"sem código IBGE: {sem.municipio.nunique()} nomes, US$ {sem.fob_usd.sum() / 1e9:.2f} bi:", list(sem.municipio.unique()[:15]))
    assert sem.fob_usd.sum() < 0.01 * df.fob_usd.sum()
    df.to_csv(SAIDA / f"exportacoes_municipio_sh4_{ANO}.csv", index=False)
    print(f"exportações {ANO}: {len(df)} linhas, {df.cod_mun.nunique()} municípios, US$ {df.fob_usd.sum() / 1e9:.1f} bi")


if __name__ == "__main__":
    main()
