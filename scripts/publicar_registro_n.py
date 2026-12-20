"""
Publica o registro único do N* (data/publicado/n_estrela.json e .csv) a partir do cálculo e atualiza as páginas que o mostram.

Ordem: cálculo (src.data_pipeline) -> este script -> geradores das páginas (que leem o registro).
Uso: python scripts/publicar_registro_n.py            (registro e narayama.live)
     python scripts/publicar_registro_n.py --paginas  (também ranking da home, páginas de conceito e montagem do site)
"""

import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.registro_n import publicar  # noqa: E402


def main() -> None:
    mudou = publicar()
    print("registro do N*:", "atualizado" if mudou else "sem mudança")
    passos = ["scripts/narayama_live/gerar_paises.py", "scripts/narayama_live/gerar_tabela_geracional.py", "scripts/atualizar_narayama_live.py"]
    if "--paginas" in sys.argv:
        passos += ["scripts/gerar_ranking_landing.py", "scripts/gerar_paginas_conceitos.py", "scripts/site_ainu/montar_site.py"]
    for p in passos:
        subprocess.run([sys.executable, str(RAIZ / p)], check=True, cwd=RAIZ)


if __name__ == "__main__":
    main()
