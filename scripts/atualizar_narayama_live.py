"""
narayama.live: os valores do N* nos cartões da grade de zonas vêm do registro único (data/publicado/n_estrela.json).

Só troca o número de cada cartão (span.country-nstar). Se um país estiver na coluna de outra zona, para com erro:
mudar um país de coluna é decisão a conferir, não troca automática. Idempotente.
Uso: python scripts/atualizar_narayama_live.py
"""

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.registro_n import carregar  # noqa: E402

PAGINA = RAIZ / "landing" / "narayama-live" / "index.html"
COLUNA = {"zone_peec": "PEEC", "zone_tp": "TP", "zone_pea": "PEA", "zone_ta": "TA", "zone_pec": "PEC"}


def cartoes(s: str):
    """(zona da coluna, iso, posição do número) de cada cartão, na ordem da página."""
    grade = re.search(r'<div class="zgrid">.*?</div></div></div>', s, re.S)
    assert grade, "grade de zonas não encontrada"
    zona = None
    for m in re.finditer(r'data-i18n="(zone_\w+)"|data-i18n="country_(\w+)".*?<span class="country-nstar">([^<]*)</span>', grade.group(0)):
        if m.group(1):
            zona = COLUNA[m.group(1)]
        else:
            yield zona, m.group(2).upper(), grade.start() + m.start(3), grade.start() + m.end(3)


def main() -> None:
    reg = {p["iso"]: p for p in carregar()["paises"]}
    bruto = PAGINA.read_bytes().decode("utf-8"); s = bruto
    lista = list(cartoes(s)); assert len(lista) >= 10, f"poucos cartões: {len(lista)}"
    erros = [f"{iso}: coluna {z}, registro {reg[iso]['zona_sigla']}" for z, iso, _, _ in lista if reg[iso]["zona_sigla"] != z]
    assert not erros, "países em coluna de outra zona: " + "; ".join(erros)
    for _, iso, a, b in reversed(lista):
        s = s[:a] + f"{reg[iso]['n_estrela']:.2f}" + s[b:]
    if s != bruto:
        PAGINA.write_bytes(s.encode("utf-8"))
    print(f"narayama.live: {len(lista)} cartões conferidos" + (", valores atualizados" if s != bruto else ", sem mudança"))


if __name__ == "__main__":
    main()
