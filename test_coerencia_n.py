"""Coerência do N*: todo lugar que mostra o N* bate com o registro único (data/publicado/n_estrela.json)."""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "scripts"))

from auditor_coerencia import auditar  # noqa: E402
from src.registro_n import REGISTRO, REGISTRO_CSV, carregar  # noqa: E402


def test_registro_completo():
    r = carregar()
    assert r["versao"] and r["atualizado_em"] and r["ano_do_dado"] == 2024
    assert len(r["paises"]) == 33 and len({p["iso"] for p in r["paises"]}) == 33
    assert all(p["zona_sigla"] in {"PEC", "TA", "PEA", "TP", "PEEC"} for p in r["paises"])
    assert all((p["farol"] is None) == (p["fator_alocativo"] is None) for p in r["paises"])
    assert REGISTRO_CSV.exists() and len(REGISTRO_CSV.read_text(encoding="utf-8").strip().splitlines()) == 34
    assert {"ENG", "SCT", "WLS", "NIR"} <= {p["iso"] for p in r["paises"]} and "GBR" not in {p["iso"] for p in r["paises"]}
    assert abs(sum(p["populacao_milhoes"] for p in r["paises"] if p["iso"] in r["reino_unido"]["paises"]) - r["reino_unido"]["populacao_milhoes"]) < 0.002
    assert json.loads(REGISTRO.read_text(encoding="utf-8")) == r


def test_tudo_coerente():
    d = auditar()
    assert not d, "\n".join(d)


if __name__ == "__main__":
    for fn in (test_registro_completo, test_tudo_coerente):
        fn()
    print("ok: registro do N* coerente com cálculo, ainu.systems e narayama.live")
