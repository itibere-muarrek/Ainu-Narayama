"""
narayama.live: a home nos 9 idiomas, montada a partir do registro único do N* (data/publicado/n_estrela.json).
Desde 29/12/2026 a home inteira é gerada por scripts/narayama_live/home/montar_home.py; este passo só a refaz. Idempotente.
Se o N* de algum país mudar no registro, para com aviso: antes é preciso recalcular dados.py e planeta.py.
Uso: python scripts/atualizar_narayama_live.py
"""

import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    subprocess.run([sys.executable, str(Path(__file__).resolve().parent / "narayama_live" / "home" / "montar_home.py")], check=True)
