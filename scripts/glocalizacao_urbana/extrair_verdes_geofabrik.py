"""
Extrai dos extratos regionais do OpenStreetMap (Geofabrik, data/glocalizacao_urbana/fonte/geofabrik/*.osm.pbf) os
espaços verdes públicos usados no Ac: polígonos com leisure=park ou leisure=garden ou landuse=recreation_ground,
sem access=private/no. Mesmo filtro da consulta Overpass de calcular_ac.py.

Saída: data/glocalizacao_urbana/fonte/geofabrik/verdes_<regiao>.gpkg (um por região).
Uso: python scripts/glocalizacao_urbana/extrair_verdes_geofabrik.py
"""

from __future__ import annotations

from pathlib import Path

import pyogrio

RAIZ = Path(__file__).resolve().parents[2]
GEOF = RAIZ / "data" / "glocalizacao_urbana" / "fonte" / "geofabrik"
FILTRO = "leisure IN ('park', 'garden') OR landuse = 'recreation_ground'"


def extrair(pbf: Path) -> Path:
    saida = GEOF / f"verdes_{pbf.name.split('-latest')[0]}.gpkg"
    if saida.exists():
        return saida
    g = pyogrio.read_dataframe(pbf, layer="multipolygons", where=FILTRO,
                               columns=["osm_id", "osm_way_id", "name", "leisure", "landuse", "other_tags"])
    tags = g["other_tags"].fillna("")
    privado = tags.str.contains('"access"=>"private"', regex=False) | tags.str.contains('"access"=>"no"', regex=False)
    g = g[~privado & g.geometry.notna()]
    g.to_file(saida, driver="GPKG")
    print(pbf.name, len(g), "polígonos", flush=True)
    return saida


def main() -> None:
    for pbf in sorted(GEOF.glob("*-latest.osm.pbf")):
        extrair(pbf)


if __name__ == "__main__":
    main()
