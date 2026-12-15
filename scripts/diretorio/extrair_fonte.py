"""Extrai os valores da planilha de análises do AINU para data/diretorio/fonte/ (insumo do exportar_diretorio.py).

Grava um único arquivo comprimido com os valores de todas as abas (o exportador varre todas elas atrás de IDs de
evidência) e o registro da origem (nome, tamanho, SHA-256 do .xlsx). Só valores, sem fórmulas, sem formatação.
Uso:
    python scripts/diretorio/extrair_fonte.py "<caminho do .xlsx>"
Depois disso, exportar_diretorio.py roda sem a planilha.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import sys
from datetime import date, datetime
from pathlib import Path

import openpyxl

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / "data" / "diretorio" / "fonte"


def _v(x):
    if isinstance(x, (datetime, date)):
        return {"__data__": x.isoformat()}
    return x


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    caminho = Path(sys.argv[1])
    wb = openpyxl.load_workbook(caminho, read_only=True, data_only=True)
    abas = {ws.title: [[_v(c) for c in row] for row in ws.iter_rows(values_only=True)] for ws in wb.worksheets}
    PASTA.mkdir(parents=True, exist_ok=True)
    pacote = {
        "origem": {"arquivo": caminho.name, "bytes": caminho.stat().st_size, "sha256": hashlib.sha256(caminho.read_bytes()).hexdigest(),
                   "extraido_em": datetime.now().isoformat(timespec="seconds")},
        "ordem_das_abas": list(abas), "abas": abas,
    }
    destino = PASTA / "planilha_valores.json.gz"
    with gzip.open(destino, "wt", encoding="utf-8", compresslevel=9) as fh:
        json.dump(pacote, fh, ensure_ascii=False, separators=(",", ":"))
    print(len(abas), "abas;", destino, destino.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
