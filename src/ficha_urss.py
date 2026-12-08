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


# ---------------------------------------------------------------------------
# Contas por ano de cada unidade e ficha do idoso avulso (dinheiro: moeda e ano do perfil NTA).
# ---------------------------------------------------------------------------
IDADE_IDOSO = 65
MOEDA = {"ITA": ("€", 1.0), "JPN": ("¥", 1.0), "KOR": ("₩", 1e3), "CRI": ("₡", 1e3)}     # (símbolo, fator do perfil para a moeda)

# A parte do consumo das crianças paga pela família é a medida na base das Contas por Coorte (src/contas_coorte.parte_familia):
# Itália 57,7% (2023), Japão 40,8% (2019, 0 a 24 anos), Coreia do Sul 51,1% (2024) e Costa Rica 61,4% (2013).

# Gasto observado com filhos, por mês, na moeda local. Itália: por filho (2017–2020, preços de 2021).
# Japão: 21.727.154 / 216 meses, primeiro filho, 0 a 18 anos, sem poupança e seguros (2024). Coreia: por domicílio com criança pequena (2024).
OBSERVADO_MES = {"ITA": 640.0, "JPN": 21_727_154 / 216, "KOR": 1_116_000.0}

# Horas por ano sem pagamento (homem, mulher). Itália, Coreia e Japão: a mais com filhos; Costa Rica: cuidado de menores de 12 (imprensa).
HORAS_FILHOS = {"ITA": (213, 584), "KOR": (450, 1180), "JPN": (395, 1460), "CRI": (380, 620)}
HORAS_APROXIMADAS = ("CRI",)
VALOR_HORA = {"ITA": 7.45, "KOR": 12_180.0, "JPN": 1_309.0}      # custo de contratação, na moeda local (Itália 2026, Coreia 2025)

# Quem tem 65 anos ou mais e vive só: pessoas (Japão, Costa Rica) ou domicílios (Coreia). None = não disponível.
VIVEM_SOS = {
    "ITA": None,
    "JPN": {"numero": 8_730_000, "unidade": "pessoas", "parte": 21.7, "mulheres": 64.1, "ano": 2022},
    "KOR": {"numero": 2_456_000, "unidade": "domicilios", "parte": None, "mulheres": None, "ano": 2025},
    "CRI": {"numero": 124_530, "unidade": "pessoas", "parte": 15.6, "mulheres": "2/3", "ano": 2024},
}

FONTES_CONTAS = {
    "gasto_filho_ita": ("Banca d'Italia, Relazione annuale 2021 (AGI, 2022)",
                        "https://www.agi.it/economia/news/2022-05-31/bankitalia-mantenere-un-figlio-costa-640-euro-al-mese-16935297/"),
    "gasto_filho_jpn": ("NCCHD, 子育て費用 (2025)", "https://www.ncchd.go.jp/press/2025/1016.pdf"),
    "gasto_filho_kor": ("2024년 전국보육실태조사 (Etoday, 2025)", "https://www.etoday.co.kr/news/view/2471950"),
    "tempo_ita": FONTES["tempo_ita"],
    "tempo_jpn": FONTES["tempo_jpn"],
    "tempo_kor": FONTES["tempo_kor"],
    "tempo_cri": ("INEC, ENUT 2022 (Delfino, 2023)",
                  "https://delfino.cr/2023/06/inec-mujeres-dedican-mas-del-doble-del-tiempo-que-los-hombres-al-trabajo-domestico-no-remunerado"),
    "sos_jpn": ("MHLW, 2022年国民生活基礎調査", "https://www.mhlw.go.jp/toukei/saikin/hw/k-tyosa/k-tyosa22/dl/05.pdf"),
    "sos_kor": ("2025 인구주택총조사 (YTN, 2026)", "https://www.ytn.co.kr/_ln/0102_202607281324445082"),
    "sos_cri": ("ENAHO 2024 (La Nación)",
                "https://www.nacion.com/el-pais/el-42-de-los-hogares-unipersonales-en-costa-rica/6MHEY46V6NCJZFHJZIWJJOGGGQ/story/"),
}


def contas_unidades(iso: str) -> dict:
    """
    Por ano, na moeda local: o que fatura um adulto avulso e uma dupla sem filhos, e o que a URSS com 1, 2 e 3 filhos
    fatura, põe nos filhos (consumo NTA médio de 0 a 25 anos x parte paga pela família) e conserva. Pares = (menor, maior),
    iguais desde que a parte da família passou a ser medida nos quatro países.
    O que fica inclui o consumo dos próprios adultos, tributos e poupança.
    """
    c, y, pop = _base(iso)
    f = MOEDA[iso][1]
    adulto = _media(y, pop, *IDADE_ADULTO) * f
    consumo_filho = _media(c, pop, 0, IDADE_FILHO) * f
    from src.contas_coorte import parte_familia      # importação aqui: contas_coorte também importa este módulo

    parte = parte_familia(iso)
    baixo = alto = consumo_filho * parte
    dupla = 2 * adulto
    filhos = []
    for n in (1, 2, 3):
        investe, fica = (n * baixo, n * alto), (dupla - n * alto, dupla - n * baixo)
        filhos.append({"n": n, "investe": investe, "fica": fica, "parte": tuple(100 * v / dupla for v in investe),
                       "fica_adulto": tuple(v / 2 for v in fica)})
    horas = HORAS_FILHOS.get(iso)
    taxa = VALOR_HORA.get(iso)
    return {"ano": perfil(iso, "C")[0], "avulso": adulto, "dupla": dupla, "por_filho": (baixo, alto),
            "por_filho_mes": (baixo / 12, alto / 12), "observado_mes": OBSERVADO_MES.get(iso), "filhos": filhos,
            "horas": horas, "horas_valor": sum(horas) * taxa if horas and taxa else None}


def idoso_avulso(iso: str) -> dict:
    """Média de uma pessoa de 65 anos ou mais, por ano, na moeda local (o perfil NTA não separa quem vive só)."""
    c, y, pop = _base(iso)
    f = MOEDA[iso][1]
    fim = len(y) - 1
    renda, consumo = _media(y, pop, IDADE_IDOSO, fim) * f, _media(c, pop, IDADE_IDOSO, fim) * f
    deficit = consumo - renda
    return {"ano": perfil(iso, "C")[0], "renda": renda, "consumo": consumo, "deficit": deficit,
            "coberto": 100 * renda / consumo, "deficit_por_renda_adulto": deficit / contas_unidades(iso)["avulso"],
            "vivem_sos": VIVEM_SOS[iso]}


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
