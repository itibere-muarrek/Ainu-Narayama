"""
Testes de src/ficha_urss.py contra os valores da ficha aprovada (05/12/2026).
Rodar da raiz do repositório:  python test_ficha_urss.py
"""

from src import ficha_urss as U

# país: (empregos por adulto, empregos por 1, 2 e 3 filhos, anos de trabalho adulto para 1, 2 e 3 filhos)
APROVADO = {
    "ITA": ("0.21", ("0.19", "0.37", "0.56"), ("15.1", "30.3", "45.4")),
    "JPN": ("0.28", ("0.27", "0.53", "0.80"), ("12.7", "25.5", "38.2")),
    "KOR": ("0.25", ("0.31", "0.63", "0.94"), ("20.0", "40.0", "60.0")),
    "CRI": ("0.25", ("0.20", "0.40", "0.61"), ("14.6", "29.2", "43.9")),
}


def test_valores_aprovados():
    for iso, (adulto, filhos, anos) in APROVADO.items():
        f = U.ficha(iso)
        assert f"{f['empregos_adulto']:.2f}" == adulto, (iso, f["empregos_adulto"])
        assert tuple(f"{v:.2f}" for v in f["empregos_filhos"]) == filhos, (iso, f["empregos_filhos"])
        assert tuple(f"{v:.1f}" for v in f["anos_trabalho"]) == anos, (iso, f["anos_trabalho"])


def test_lacunas_ficam_vazias():
    for iso in ("JPN", "KOR", "CRI"):
        assert U.ficha(iso)["gasto"] is None and U.ficha(iso)["tempo_dupla"] is None
    assert U.ficha("CRI")["tempo_filhos"] is None


if __name__ == "__main__":
    for nome, fn in list(globals().items()):
        if nome.startswith("test_") and callable(fn):
            fn()
            print("ok ", nome)
