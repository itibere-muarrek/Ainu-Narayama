"""
Glocalização Urbana (piloto Brasil): prepara as entradas do componente T a partir dos arquivos-fonte oficiais em
data/glocalizacao_urbana/fonte/ (ver FONTES.md). Só lê e reorganiza; não estima nada.

Saídas (data/glocalizacao_urbana/):
  entrada_municipios.csv  um registro por município: população 2022 (total e urbana, Censo), área urbanizada 2022
                          (IBGE, km²) e vegetação urbana do MapBiomas C11 (ha) por classe em 2022 e 2025
  arranjos.csv            municípios de cada Arranjo Populacional (IBGE, 2ª ed.), com núcleo e mancha urbanizada contígua

Uso: python scripts/glocalizacao_urbana/preparar_fontes.py
"""

from __future__ import annotations

import json
from pathlib import Path

import openpyxl
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
FONTE = RAIZ / "data" / "glocalizacao_urbana" / "fonte"
SAIDA = RAIZ / "data" / "glocalizacao_urbana"
ANOS_VEG = (2022, 2025)
CLASSES = {1: "veg_intraurbana_ha", 2: "veg_macicos_periurbana_ha", 3: "urbanizada_nao_vegetada_ha"}


def _sidra(arq: str, col: str) -> pd.Series:
    linhas = json.loads((FONTE / arq).read_text(encoding="utf-8"))[1:]
    s = pd.Series({int(r["D1C"]): r["V"] for r in linhas}, name=col)
    return pd.to_numeric(s.replace({"-": "0", "...": None, "X": None}), errors="coerce")


def area_urbanizada() -> pd.DataFrame:
    """Aba MUNICIPIOS: coluna 10 = subcategoria 'Áreas urbanizadas' (km²); coluna 6 = feições urbanizadas sem
    loteamentos vazios (áreas urbanizadas + outros equipamentos urbanos + vazios intraurbanos)."""
    t = pd.read_excel(FONTE / "areas_urbanizadas_2022_estatisticas_2026_09_14.xlsx", "MUNICIPIOS", header=None)
    t = t[pd.to_numeric(t[2], errors="coerce").notna()]
    return pd.DataFrame({
        "cod_mun": t[2].astype(int).values,
        "municipio": t[3].values,
        "area_territorial_km2": pd.to_numeric(t[4]).values,
        "area_urbanizada_km2": pd.to_numeric(t[10]).values,
        "feicoes_urbanizadas_km2": pd.to_numeric(t[6]).values,
    }).set_index("cod_mun")


def vegetacao() -> pd.DataFrame:
    arq = FONTE / "mapbiomas_c11_veg_urbana" / "MAPBIOMAS-BRAZIL-URBAN-30M-URBAN-VEGETATION-COLLECTION_11-MUNICIPALITIES.xlsm"
    wb = openpyxl.load_workbook(arq, read_only=True, data_only=True)  # lido como dados; macros não executadas
    linhas = wb["URBAN_VEGETATION"].iter_rows(values_only=True)
    cab = list(next(linhas))
    i_geo, i_cls = cab.index("GEOCODE"), cab.index("CLASS_ID")
    i_ano = {a: cab.index(f"y{a}") for a in ANOS_VEG}
    reg: dict[int, dict] = {}
    for r in linhas:
        if r[i_geo] is None:
            continue
        d = reg.setdefault(int(r[i_geo]), {})
        for a, i in i_ano.items():
            d[f"{CLASSES[int(r[i_cls])]}_{a}"] = r[i] or 0.0
    return pd.DataFrame.from_dict(reg, orient="index")


def arranjos() -> pd.DataFrame:
    t = pd.read_excel(FONTE / "TabelasDeDados_2ed.xls", "Tabela 1.1_Revisada", header=None).iloc[2:]
    out, atual = [], None
    for _, r in t.iterrows():
        cod = pd.to_numeric(r[1], errors="coerce")
        if pd.isna(cod):
            if isinstance(r[0], str) and r[0].strip():
                atual = r[0].strip()
            continue
        out.append({"arranjo": atual, "cod_mun": int(cod), "municipio": str(r[0]).strip(),
                    "nucleo": r[3] == "Sim", "mancha_contigua": r[6] == "Sim"})
    return pd.DataFrame(out)


def main() -> None:
    m = area_urbanizada()
    m["pop_total_2022"] = _sidra("censo2022_pop_municipio_sidra4709.json", "pop_total_2022")
    m["pop_urbana_2022"] = _sidra("censo2022_pop_urbana_municipio_sidra9923.json", "pop_urbana_2022")
    m = m.join(vegetacao())
    m.index.name = "cod_mun"
    m.to_csv(SAIDA / "entrada_municipios.csv", float_format="%.4f")
    a = arranjos()
    a.to_csv(SAIDA / "arranjos.csv", index=False)
    print(len(m), "municípios;", m["veg_intraurbana_ha_2022"].notna().sum(), "com MapBiomas;",
          a["arranjo"].nunique(), "arranjos,", len(a), "municípios em arranjos")


if __name__ == "__main__":
    main()
