"""
Ficha econômica da URSS: unidades sem filhos e com filhos, para Itália, Japão, Coreia do Sul e Costa Rica.

Leitura complementar (não integra o working paper). Os empregos são brutos, por ano, diretos e indiretos (cadeia nacional), sem induzidos:
teto de demanda. Itália, Coreia do Sul e Costa Rica usam o método e as constantes de src/emprego_paper3.py. O Japão aplica o mesmo método com
constantes próprias (não está no paper).

Gasto e tempo são valores observados, copiados das publicações oficiais listadas em FONTES. None = não disponível. As definições de tempo
mudam de país para país e não são comparáveis entre si.
"""

from __future__ import annotations

from src import emprego_paper3 as E
from src.nta_derivados import perfil
from src.projecao import projetar

PAISES = ["ITA", "JPN", "KOR", "CRI"]
IDADE_FILHO = 25                      # o filho é acompanhado de 0 a 25 anos
IDADE_TRABALHO = (26, 64)             # adulto de referência do "ano de trabalho adulto"
IDADE_ADULTO = (35, 64)               # adulto sem filhos (mesma faixa do gasto italiano)

# Japão: ICIO 2019 (OCDE) + ILOSTAT, calculado fora do repositório; razao_desc = consumo de uma criança (0 a 22) / média, NTA 2019 x população da ONU em 2019.
JPN = {"pc_medio_usd": 26921.0, "inten": 11.345, "razao_desc": 0.8660}

# Gasto mensal do domicílio em euros (ISTAT, 2025). Sem filhos: pessoa de referência de 35 a 64 anos.
GASTO = {"ITA": {"moeda": "€", "avulso": 2223, "dupla": 3187, "filhos": (3431, 3618, 3633)}}

# Trabalho sem remuneração, horas:minutos por dia (homem, mulher).
TEMPO_DUPLA = {"ITA": ("1:24", "2:54")}
TEMPO_FILHOS = {"ITA": ("1:59", "4:30"), "JPN": ("1:54", "7:28"), "KOR": ("2:15", "6:25")}

FONTES = {
    "gasto_ita": ("ISTAT, Spese per consumi 2025",
                  "https://www.istat.it/wp-content/uploads/2026/10/REPORT_Spese-per-consumi-2025.docx.pdf"),
    "tempo_ita": ("ISTAT, I tempi della vita quotidiana, fig. 2.18 (2013–2014)",
                  "https://www.istat.it/wp-content/uploads/2024/02/ebook-I-tempi-della-vita-quotidiana.pdf"),
    "tempo_jpn": ("Statistics Bureau of Japan, 令和３年社会生活基本調査, p. 4 (2021)", "https://www.stat.go.jp/data/shakai/2021/pdf/gaiyoua.pdf"),
    "tempo_kor": ("KOSTAT, 2024년 생활시간조사 결과, p. 41 (2024)", "https://mods.go.kr/boardDownload.es?bid=220&list_no=437764&seq=9"),
}


def _media(valores, pop, de: int, ate: int) -> float:
    """Média por pessoa, ponderada pela população, nas idades de..ate."""
    return float((valores[de : ate + 1] * pop[de : ate + 1]).sum() / pop[de : ate + 1].sum())


def _base(iso: str):
    c, y = perfil(iso, "C")[1], perfil(iso, "YL")[1]
    pop = projetar(iso).pop.sum(axis=0)[:, 0]
    return c, y, pop


def empregos_por_filho(iso: str) -> float:
    """Empregos brutos sustentados em um ano pelo consumo de um filho."""
    if iso == "JPN":
        return JPN["razao_desc"] * JPN["pc_medio_usd"] * JPN["inten"] / 1e6
    return E.emprego_por_crianca(iso)["j0"]


def empregos_por_adulto(iso: str) -> float:
    """Empregos brutos sustentados em um ano pelo consumo de um adulto de 35 a 64 anos (consumo NTA relativo à média)."""
    c, _, pop = _base(iso)
    p = JPN if iso == "JPN" else E.PARAMETROS[iso]
    razao = _media(c, pop, *IDADE_ADULTO) / float((c * pop).sum() / pop.sum())
    return razao * p["pc_medio_usd"] * p["inten"] / 1e6


def anos_de_trabalho_adulto(iso: str) -> float:
    """Anos de renda do trabalho de um adulto médio (26 a 64) que cobrem o que um filho consome e não ganha de 0 a 25 anos."""
    c, y, pop = _base(iso)
    return float((c - y)[: IDADE_FILHO + 1].sum() / _media(y, pop, *IDADE_TRABALHO))


def ficha(iso: str) -> dict:
    j, a = empregos_por_filho(iso), anos_de_trabalho_adulto(iso)
    return {
        "empregos_adulto": empregos_por_adulto(iso),
        "empregos_filhos": tuple(n * j for n in (1, 2, 3)),
        "anos_trabalho": tuple(n * a for n in (1, 2, 3)),      # o perfil NTA é a média por criança: 2 e 3 são múltiplos
        "gasto": GASTO.get(iso),
        "tempo_dupla": TEMPO_DUPLA.get(iso),
        "tempo_filhos": TEMPO_FILHOS.get(iso),
    }
