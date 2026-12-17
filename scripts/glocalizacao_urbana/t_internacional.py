"""
Componente T (3-30-300) para países sem as bases nacionais do Brasil, pelo mesmo critério do autor, com fontes
internacionais harmonizadas. Calculado EM PARALELO (não entra no L até o autor definir).

  Unidade: Centro Urbano da base GHS-UCDB R2024A (Comissão Europeia, JRC): células contíguas de 1 km² com
    ≥ 1.500 hab./km² e ≥ 50 mil hab. — equivale à Cidade Composta (aglomerados que se unem).
  Grande Cidade: população 2020 ≥ 500 mil e densidade ≥ 800 hab./km² (sobre a área construída do GHSL).
  C = min(1, cobertura de árvores ÷ 30%): florestas fechadas e abertas (classes 111–126) do Copernicus Global
    Land Cover 2019 (100 m) dentro do centro urbano, tirado da própria UCDB (tema LULC). É copa em escala de 100 m;
    árvores de rua isoladas não aparecem.
  Ac = população a até 300 m (linha reta) de espaço verde público do OpenStreetMap (park, garden,
    recreation_ground; sem access=private/no), com a grade GHS-POP 2020 (100 m).
  T = √(C × Ac), piso 0,05; fora da Grande Cidade, T = 1.

Leitura da grade com tifffile (Python puro): a biblioteca rasterio foi bloqueada pela política de controle de
aplicativos do Windows deste computador.

Uso: python scripts/glocalizacao_urbana/t_internacional.py CRI KOR [JPN ITA]
Saída: data/glocalizacao_urbana/t_internacional_2020.csv
"""

from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
import tifffile

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / "data" / "glocalizacao_urbana"
FONTE = PASTA / "fonte"
UCDB = FONTE / "ghsl_ucdb"
POP = FONTE / "ghs_pop"
GEOF = FONTE / "geofabrik"
SAIDA = PASTA / "t_internacional_2020.csv"
MOLL = "ESRI:54009"
LIMIAR_POP, LIMIAR_DENS, META_COPA, PISO, DIST = 500_000, 800.0, 0.30, 0.05, 300.0

PAISES = {  # código: (nome na UCDB, extratos Geofabrik)
    "CRI": ("Costa Rica", ["costa-rica"]),
    "KOR": ("South Korea", ["south-korea"]),
    "JPN": ("Japan", ["japan"]),
    "ITA": ("Italy", ["italy"]),
    "BRA": ("Brazil", ["norte", "nordeste", "centro-oeste", "sudeste", "sul"]),
}
ARVORES = [f"LU_HEC_{k}_2019" for k in (111, 112, 113, 114, 115, 116, 121, 122, 123, 124, 125, 126)]


def _csv(tema: str, colunas: list[str]) -> pd.DataFrame:
    arq = UCDB / f"GHS_UCDB_THEME_{tema}_GLOBE_R2024A.csv"
    d = pd.read_csv(arq, encoding="latin-1")
    d.columns = [c.replace("ï»¿", "").lstrip("﻿") for c in d.columns]
    return d[["ID_UC_G0"] + colunas]


def grandes_cidades(nome: str) -> gpd.GeoDataFrame:
    u = pyogrio.read_dataframe(UCDB / "GHS_UCDB_THEME_GHSL_GLOBE_R2024A.gpkg", layer="GHSL_UCDB_THEME_GHSL_GLOBE_R2024A",
                               columns=["ID_UC_G0", "GC_UCN_MAI_2025", "GC_CNT_GAD_2025", "GC_UCA_KM2_2025",
                                        "GH_POP_TOT_2020", "GH_BUS_TOT_2020"],
                               where=f"GC_CNT_GAD_2025 = '{nome}'")
    u["densidade_construida"] = u["GH_POP_TOT_2020"] / (u["GH_BUS_TOT_2020"] / 1e6)
    u = u[(u["GH_POP_TOT_2020"] >= LIMIAR_POP) & (u["densidade_construida"] >= LIMIAR_DENS)].copy()
    lu = _csv("LULC", ARVORES)
    lu[ARVORES] = lu[ARVORES].apply(pd.to_numeric, errors="coerce")
    u = u.merge(lu, on="ID_UC_G0", how="left")
    u["cobertura_arvores"] = u[ARVORES].sum(axis=1, min_count=1) / (u["GC_UCA_KM2_2025"] * 100)  # ha ÷ (km² × 100)
    u["C"] = (u["cobertura_arvores"] / META_COPA).clip(upper=1.0)
    return u.drop(columns=ARVORES)


def _ler_tile(caminho: Path):
    z = zipfile.ZipFile(caminho)
    nome = next(n for n in z.namelist() if n.endswith(".tif"))
    with tifffile.TiffFile(io.BytesIO(z.read(nome))) as tf:
        p = tf.pages[0]
        x0, y0 = p.tags["ModelTiepointTag"].value[3:5]
        dx, dy = p.tags["ModelPixelScaleTag"].value[:2]
        return p.asarray(), (x0, y0, dx, dy)


def celulas(u: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Células de 100 m com população > 0 cujo centro cai em cada Grande Cidade (CRS Mollweide)."""
    esquema = gpd.read_file(POP / "GHSL2_0_MWD_L1_tile_schema_land.shp")
    um = u.to_crs(esquema.crs)
    tiles = gpd.sjoin(esquema, um[["geometry"]], predicate="intersects")["tile_id"].unique()
    partes = []
    for t in tiles:
        arq = POP / f"GHS_POP_E2020_GLOBE_R2023A_54009_100_V1_0_{t}.zip"
        if not arq.exists():
            raise FileNotFoundError(f"falta o bloco {arq.name}")
        a, (x0, y0, dx, dy) = _ler_tile(arq)
        for _, row in um.iterrows():
            bx0, by0, bx1, by1 = row.geometry.bounds
            c0, c1 = int(max(0, (bx0 - x0) // dx)), int(min(a.shape[1], (bx1 - x0) // dx + 1))
            r0, r1 = int(max(0, (y0 - by1) // dy)), int(min(a.shape[0], (y0 - by0) // dy + 1))
            if c0 >= c1 or r0 >= r1:
                continue
            w = a[r0:r1, c0:c1]
            rr, cc = np.nonzero(w > 0)
            if not len(rr):
                continue
            xs = x0 + (c0 + cc + 0.5) * dx
            ys = y0 - (r0 + rr + 0.5) * dy
            pts = gpd.GeoDataFrame({"pop": w[rr, cc].astype(float), "ID_UC_G0": row["ID_UC_G0"]},
                                   geometry=gpd.points_from_xy(xs, ys), crs=esquema.crs)
            partes.append(pts[pts.within(row.geometry)])
        del a
    return pd.concat(partes, ignore_index=True)


def verdes(extratos: list[str], bounds_wgs84) -> gpd.GeoDataFrame:
    partes = [pyogrio.read_dataframe(GEOF / f"verdes_{e}.gpkg", bbox=tuple(bounds_wgs84), columns=["osm_id", "osm_way_id"])
              for e in extratos]
    g = pd.concat([p for p in partes if len(p)] or partes[:1])
    g = gpd.GeoDataFrame(g.drop_duplicates(["osm_id", "osm_way_id"]), geometry="geometry", crs=partes[0].crs)
    return g[g.is_valid & (g.area > 0)][["geometry"]]


def calcular(cod: str) -> pd.DataFrame:
    nome, extrato = PAISES[cod]
    u = grandes_cidades(nome)
    if u.empty:
        return pd.DataFrame()
    cel = celulas(u)
    out = []
    for _, row in u.iterrows():
        c = cel[cel["ID_UC_G0"] == row["ID_UC_G0"]]
        wgs = gpd.GeoSeries([row.geometry], crs=u.crs).to_crs(4326)
        utm = wgs.estimate_utm_crs()
        gv = verdes(extrato, wgs.total_bounds).to_crs(utm)
        cu = c.to_crs(utm)
        if len(gv) and len(cu):
            d = gpd.sjoin_nearest(cu, gv, how="left", max_distance=DIST, distance_col="dist")
            perto = d[~d.index.duplicated()]["dist"].notna().values
        else:
            perto = np.zeros(len(cu), bool)
        pop = cu["pop"].sum()
        ac = cu.loc[perto, "pop"].sum() / pop if pop else np.nan
        t = max(PISO, min(1.0, float(np.sqrt(row["C"] * ac)))) if pd.notna(row["C"]) and pd.notna(ac) else np.nan
        out.append({"pais": cod, "centro_urbano": row["GC_UCN_MAI_2025"], "id_ucdb": row["ID_UC_G0"],
                    "pop_2020": round(row["GH_POP_TOT_2020"]), "densidade_construida": round(row["densidade_construida"]),
                    "cobertura_arvores": row["cobertura_arvores"], "C": row["C"], "pop_grade": round(pop),
                    "espacos_verdes_osm": len(gv), "Ac": ac, "T_b": t})
        print(out[-1], flush=True)
    return pd.DataFrame(out)


def main() -> None:
    cods = [c.upper() for c in sys.argv[1:]] or ["CRI", "KOR"]
    novo = pd.concat([calcular(c) for c in cods], ignore_index=True)
    if SAIDA.exists():
        antigo = pd.read_csv(SAIDA)
        novo = pd.concat([antigo[~antigo["pais"].isin(cods)], novo], ignore_index=True)
    novo.to_csv(SAIDA, index=False, float_format="%.4f")


if __name__ == "__main__":
    main()
