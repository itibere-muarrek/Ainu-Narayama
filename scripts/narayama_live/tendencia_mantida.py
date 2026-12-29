"""Textos da tendência mantida e da volta a 2,1 (regra do autor, 29/12/2026) nas páginas de país e na Tabela Geracional do narayama.live.
Mesma regra e mesmos números da home (home/dados.json). Os textos comuns com o ainu.systems estão em src/i18n_tendencia.py.
Ordem dos idiomas: pt, en, es, fr, it, zh, ja, ko, fi."""
import json
import re
from pathlib import Path

from src.i18n import GLOSSARIO, glossario_descricao, glossario_termo, t

IDIOMAS = ["pt", "en", "es", "fr", "it", "zh", "ja", "ko", "fi"]


def dados() -> dict:
    return json.loads((Path(__file__).resolve().parent / "home" / "dados.json").read_text(encoding="utf-8"))["paises"]


from src.i18n_tendencia import AMBOS, CEN_SUB, COL_TEND, EGITO, PAR, P_21, P_EQ, P_TEND, RESUMO, RITMO, _COMPARA, caption  # noqa: E402,F401


def glossario(l: str) -> str:
    k = IDIOMAS.index(l); novo = {"P_tendência": P_TEND, "P_eq": P_EQ, "P_2.1 / P_conv": P_21}; linhas = []; usados = set()
    for e in GLOSSARIO:
        if e.get("resumido"):
            pt = glossario_termo(e, "pt"); usados |= {pt} & set(novo)
            linhas.append(f"**{glossario_termo(e, l)}** — {novo[pt][k] if pt in novo else glossario_descricao(e, l)}")
    assert usados == set(novo), usados
    return "\n\n".join(linhas)


for _n in ("COL_TEND", "PAR", "CEN_SUB", "RITMO", "EGITO", "RESUMO", "P_TEND", "P_EQ", "P_21", "AMBOS", "_COMPARA"): assert len(globals()[_n]) == 9, _n
