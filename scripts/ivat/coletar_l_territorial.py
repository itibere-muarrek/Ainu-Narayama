"""
L territorial (Simetria Reprodutiva Homem-Meio-ambiente) · coleta dos componentes com dados gratuitos.
Decisão do autor de 14/12/2026: calcular a fórmula proposta L = (A × D × T × (1 − R))^(1/4) AO LADO do L atual, sem
substituir, começando por A, D e um proxy de R; T fica pendente (sem fonte nacional comparável).

Fontes (dados abertos):
  A  FAOSTAT, Food Balance Sheets (FBS): produção, importação e exportação (t) de cereais (2905), raízes e
     tubérculos (2907), hortaliças (2918) e leguminosas (2911)
  D  FAOSTAT, Land Use (RL): área de LAVOURA sob agricultura orgânica (item 6668) ÷ área de lavoura (6620), em
     hectares (elemento 5110), decisão do autor de 14/12/2026; a parcela orgânica da área agrícola total (6671/7208)
     fica como referência
  R  ONU, ODS 6.3.1 (EN_WWT_WWDS): esgoto doméstico tratado com segurança, % (proxy: mede tratamento, não a remoção
     de hormônios como o EE2)

Os arquivos completos da FAO (~65 MB) são baixados numa pasta temporária e apagados; só os recortes vão para
data/ivat/raw/l_territorial.csv  (codigo, componente, indicador, ano, valor).
Coleta ANUAL (janeiro), decisão de 14/12/2026: a FAO atualiza uma vez por ano.
Uso:  python scripts/ivat/coletar_l_territorial.py
"""

from __future__ import annotations

import io
import json
import tempfile
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "data" / "ivat" / "raw" / "l_territorial.csv"
UA = {"User-Agent": "AINU.Systems-research"}
FAO = "https://bulks-faostat.fao.org/production/{}_E_All_Data_(Normalized).zip"
SDG = "https://unstats.un.org/sdgapi/v1/sdg/Series/Data?seriesCode=EN_WWT_WWDS&areaCode={}&pageSize=2000"
ANO_INICIAL = 2015
# M49 (código numérico da ONU) → ISO3, para os 30 países do AINU. China = China continental (M49 156).
M49 = {32: "ARG", 36: "AUS", 76: "BRA", 152: "CHL", 156: "CHN", 180: "COD", 188: "CRI", 276: "DEU", 818: "EGY",
       231: "ETH", 250: "FRA", 826: "GBR", 360: "IDN", 356: "IND", 364: "IRN", 380: "ITA", 392: "JPN", 410: "KOR",
       504: "MAR", 484: "MEX", 566: "NGA", 616: "POL", 600: "PRY", 643: "RUS", 682: "SAU", 752: "SWE", 764: "THA",
       840: "USA", 704: "VNM", 710: "ZAF"}
ITENS_A = {2905: "cereais", 2907: "raizes", 2918: "hortalicas", 2911: "leguminosas"}
ELEM_A = {5511: "producao", 5611: "importacao", 5911: "exportacao"}


def baixar(url: str, destino: Path) -> Path:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=900) as r:
        destino.write_bytes(r.read())
    return destino


def recorte_fao(zip_path: Path, itens: set[int], elementos: set[int]) -> pd.DataFrame:
    z = zipfile.ZipFile(zip_path)
    nome = next(n for n in z.namelist() if n.endswith("(Normalized).csv"))
    partes = []
    cols = ["Area Code (M49)", "Item Code", "Element Code", "Year", "Value"]
    for ch in pd.read_csv(z.open(nome), encoding="latin1", usecols=cols, chunksize=500_000):
        ch["m49"] = pd.to_numeric(ch["Area Code (M49)"].astype(str).str.strip("'"), errors="coerce")
        ch = ch[ch.m49.isin(list(M49)) & ch["Item Code"].isin(itens) & ch["Element Code"].isin(elementos)
                & (ch.Year >= ANO_INICIAL)]
        partes.append(ch)
    d = pd.concat(partes, ignore_index=True)
    d["codigo"] = d.m49.astype(int).map(M49)
    return d


def main() -> None:
    linhas = []
    with tempfile.TemporaryDirectory() as tmp:
        fbs = recorte_fao(baixar(FAO.format("FoodBalanceSheets"), Path(tmp) / "fbs.zip"), set(ITENS_A), set(ELEM_A))
        linhas.append(pd.DataFrame({"codigo": fbs.codigo, "componente": "A",
                                    "indicador": fbs["Item Code"].map(ITENS_A) + "_" + fbs["Element Code"].map(ELEM_A),
                                    "ano": fbs.Year, "valor": fbs.Value}))
        lu = recorte_fao(baixar(FAO.format("Inputs_LandUse"), Path(tmp) / "lu.zip"), {6671, 6668, 6620},
                         {7208, 5110})
        lu = lu[((lu["Item Code"] == 6671) & (lu["Element Code"] == 7208))
                | (lu["Item Code"].isin([6668, 6620]) & (lu["Element Code"] == 5110))]
        nome = {6671: "organico_pct_area_agricola", 6668: "lavoura_organica_mil_ha", 6620: "lavoura_mil_ha"}
        linhas.append(pd.DataFrame({"codigo": lu.codigo, "componente": "D", "indicador": lu["Item Code"].map(nome),
                                    "ano": lu.Year, "valor": lu.Value}))
    areas = ",".join(str(k) for k in M49)
    with urllib.request.urlopen(urllib.request.Request(SDG.format(areas), headers=UA), timeout=300) as r:
        sdg = json.load(r)["data"]
    s = pd.DataFrame([{"codigo": M49.get(int(x["geoAreaCode"])), "ano": int(float(x["timePeriodStart"])),
                       "valor": float(x["value"])} for x in sdg if x.get("value") not in (None, "", "NaN")])
    s = s.dropna(subset=["codigo"])
    linhas.append(s.assign(componente="R", indicador="esgoto_tratado_seguro_pct"))
    out = pd.concat(linhas, ignore_index=True)[["codigo", "componente", "indicador", "ano", "valor"]]
    out = out.sort_values(["componente", "codigo", "indicador", "ano"])
    out.to_csv(SAIDA, index=False, lineterminator="\n")
    for c, g in out.groupby("componente"):
        print(f"[ok] {c}: {g.codigo.nunique()} países, {g.ano.min()}–{g.ano.max()}")
    print(f"[ok] {SAIDA.relative_to(RAIZ)}: {len(out)} linhas")


if __name__ == "__main__":
    main()
