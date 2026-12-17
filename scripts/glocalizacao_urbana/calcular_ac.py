"""
Ac (critério 300 do 3-30-300) para as Grandes Cidades do piloto Brasil: parcela da população que mora a até 300 m de
um espaço verde público. Primeira versão, marcada como proxy:
  - população: Grade Estatística do Censo 2022 (IBGE), células de 200 m, só as que têm o centro dentro das áreas
    urbanizadas 2022 (IBGE) e dentro da unidade (município ou Cidade Composta);
  - espaços verdes públicos: OpenStreetMap (leisure=park, leisure=garden, landuse=recreation_ground; fora os de
    access=private/no), baixados pela Overpass API e guardados em data/glocalizacao_urbana/fonte/osm/;
  - distância: em LINHA RETA do centro da célula ao espaço verde mais próximo (a rede de pedestres, preferida pelo
    documento-base 4.3, fica para a segunda versão). Qualidade e acessibilidade do espaço não são avaliadas.

Fonte dos espaços verdes: por padrão, os extratos regionais da Geofabrik já filtrados por
extrair_verdes_geofabrik.py (um só retrato do OSM para as 41 unidades). Com --overpass, a Overpass API.
Saída: data/glocalizacao_urbana/ac_2022.csv (Geofabrik) ou ac_2022_overpass.csv.
Uso: python scripts/glocalizacao_urbana/calcular_ac.py [--overpass [--offline]]
(--offline: usa só as respostas da Overpass já guardadas; as unidades sem elas ficam com Ac vazio)
"""

from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pyogrio
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
PASTA = RAIZ / "data" / "glocalizacao_urbana"
FONTE = PASTA / "fonte"
GRADE = FONTE / "grade"
OSM = FONTE / "osm"
AU = FONTE / "areas_urbanizadas_2022_shp" / "AreasUrbanizadas2022_Brasil" / "AU_2026_AreasUrbanizadas_2022_Brasil.shp"
DIST = 300.0
OVERPASS = ("https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter")
CONSULTA = """[out:json][timeout:300];
(way["leisure"~"^(park|garden)$"]({b});relation["leisure"~"^(park|garden)$"]({b});
 way["landuse"="recreation_ground"]({b});relation["landuse"="recreation_ground"]({b}););
out geom;"""


def _consultar(bounds, nivel: int = 0) -> list[dict]:
    """Consulta a Overpass; se o servidor falhar duas vezes, divide o retângulo em quatro (até 3 níveis)."""
    x0, y0, x1, y1 = bounds
    q = CONSULTA.format(b=f"{y0},{x0},{y1},{x1}")
    for tentativa in range(2 if nivel < 3 else 6):
        url = OVERPASS[tentativa % len(OVERPASS)]
        req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(),
                                     headers={"User-Agent": "ainu-glocalizacao-urbana/0.1"})
        try:
            with urllib.request.urlopen(req, timeout=400) as r:
                els = json.loads(r.read())["elements"]
            time.sleep(5)
            return els
        except Exception as e:  # servidor ocupado (429/502/504) ou resposta incompleta
            print("  Overpass:", nivel, url, e, flush=True)
            time.sleep(20 * (tentativa + 1))
    if nivel >= 3:
        raise RuntimeError(f"Overpass sem resposta para {bounds}")
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    els = []
    for b in ((x0, y0, xm, ym), (xm, y0, x1, ym), (x0, ym, xm, y1), (xm, ym, x1, y1)):
        els += _consultar(b, nivel + 1)
    return list({(e["type"], e["id"]): e for e in els}.values())


def verdes_geofabrik(bounds) -> gpd.GeoDataFrame:
    partes = [pyogrio.read_dataframe(a, bbox=tuple(bounds), columns=["osm_id", "osm_way_id"])
              for a in sorted((FONTE / "geofabrik").glob("verdes_*.gpkg"))]
    g = pd.concat([p for p in partes if len(p)])
    g["chave"] = g["osm_id"].fillna("r") + "|" + g["osm_way_id"].fillna("w")
    g = gpd.GeoDataFrame(g.drop_duplicates("chave"), geometry="geometry", crs=partes[0].crs)
    return g[g.is_valid & (g.area > 0)][["geometry"]]


def espacos_verdes(nome: str, bounds) -> gpd.GeoDataFrame:
    if "--overpass" not in sys.argv:
        return verdes_geofabrik(bounds)
    arq = OSM / f"{nome.replace('/', '_')}.json"
    if not arq.exists():
        if "--offline" in sys.argv:
            return None
        arq.write_text(json.dumps({"elements": _consultar(bounds)}), encoding="utf-8")
    els = json.loads(arq.read_text(encoding="utf-8"))["elements"]
    geoms = []
    for e in els:
        tags = e.get("tags", {})
        if tags.get("access") in ("private", "no"):
            continue
        if e["type"] == "way" and len(e.get("geometry", [])) >= 4:
            pts = [(p["lon"], p["lat"]) for p in e["geometry"]]
            if pts[0] == pts[-1]:
                geoms.append(Polygon(pts))
        elif e["type"] == "relation":
            linhas = [LineString([(p["lon"], p["lat"]) for p in m["geometry"]])
                      for m in e.get("members", []) if m.get("role") == "outer" and len(m.get("geometry", [])) >= 2]
            ps = list(polygonize(unary_union(linhas))) if linhas else []
            geoms.extend(ps)
    gv = gpd.GeoDataFrame(geometry=[g for g in geoms if g.is_valid and g.area > 0], crs="EPSG:4326")
    return gv


def celulas(geom, tiles: list[Path]) -> gpd.GeoDataFrame:
    partes = []
    for z in tiles:
        caminho = f"/vsizip/{z.as_posix()}/{z.stem}.shp"
        b = pyogrio.read_info(caminho)["total_bounds"]
        x0, y0, x1, y1 = geom.bounds
        if b[0] > x1 or b[2] < x0 or b[1] > y1 or b[3] < y0:
            continue
        c = pyogrio.read_dataframe(caminho, bbox=geom.bounds, where="TOTAL > 0", columns=["ID_UNICO", "TOTAL"])
        if len(c):
            partes.append(c)
    if not partes:
        return gpd.GeoDataFrame(columns=["ID_UNICO", "TOTAL", "geometry"], geometry="geometry", crs="EPSG:4674")
    c = pd.concat(partes).drop_duplicates("ID_UNICO")
    c = gpd.GeoDataFrame(c, geometry=c.geometry.to_crs(5880).centroid.to_crs(c.crs), crs=c.crs)
    return c[c.within(geom)]


def main() -> None:
    OSM.mkdir(parents=True, exist_ok=True)
    uni = gpd.read_file(PASTA / "grandes_cidades_2022.gpkg").set_index("unidade")
    tiles = sorted(GRADE.glob("grade_id*.zip"))
    out = []
    for nome, geom in uni.geometry.items():
        au = pyogrio.read_dataframe(AU, bbox=geom.bounds, columns=["Tipo"])
        c = celulas(geom, tiles)
        c = gpd.sjoin(c, au[["geometry"]], predicate="within", how="inner").drop(columns="index_right")
        c = c[~c.index.duplicated()]
        utm = c.estimate_utm_crs()
        gv = espacos_verdes(nome, geom.bounds)
        cu = c.to_crs(utm)
        if gv is None:  # espaços verdes ainda não baixados
            out.append({"unidade": nome, "celulas": len(cu), "pop_grade_urbanizada": int(cu["TOTAL"].sum()),
                        "pop_ate_300m": None, "espacos_verdes_osm": None, "area_verde_osm_ha": None, "Ac": None})
            continue
        gv = gv.to_crs(utm)
        if len(gv):
            d = gpd.sjoin_nearest(cu, gv, how="left", max_distance=DIST, distance_col="dist")
            perto = d[~d.index.duplicated()]["dist"].notna()
        else:
            perto = pd.Series(False, index=cu.index)
        pop = cu["TOTAL"].sum()
        out.append({"unidade": nome, "celulas": len(cu), "pop_grade_urbanizada": int(pop),
                    "pop_ate_300m": int(cu.loc[perto.values, "TOTAL"].sum()),
                    "espacos_verdes_osm": len(gv), "area_verde_osm_ha": round(gv.area.sum() / 1e4, 1)})
        out[-1]["Ac"] = out[-1]["pop_ate_300m"] / pop if pop else float("nan")
        print(nome, out[-1], flush=True)
    nome_saida = "ac_2022_overpass.csv" if "--overpass" in sys.argv else "ac_2022.csv"
    pd.DataFrame(out).to_csv(PASTA / nome_saida, index=False, float_format="%.4f")


if __name__ == "__main__":
    main()
