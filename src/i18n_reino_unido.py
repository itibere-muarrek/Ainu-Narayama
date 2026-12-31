"""Nota (*) dos quatro países do Reino Unido nos dois sites, em 9 idiomas (ordem do autor, 31/12/2026). Números do registro único do N*."""
from src.config import PAISES_REINO_UNIDO
from src.i18n import nome_pais
from src.registro_n import carregar

NOTA = {
    "pt": "* O Reino Unido é formado por Inglaterra, Escócia, País de Gales e Irlanda do Norte. No conjunto, o N* de 2024 é {n}, com {p} milhões de habitantes. Fontes dos quatro países e do conjunto: ONS, NRS e NISRA. Farol do conjunto: {f} (NTA, {a}); a NTA não separa os quatro países.",
    "en": "* The United Kingdom is made up of England, Scotland, Wales and Northern Ireland. Taken together, N* in 2024 is {n}, with {p} million inhabitants. Sources for the four countries and for the whole: ONS, NRS and NISRA. Beacon for the whole: {f} (NTA, {a}); NTA does not separate the four countries.",
    "es": "* El Reino Unido está formado por Inglaterra, Escocia, Gales e Irlanda del Norte. En conjunto, el N* de 2024 es {n}, con {p} millones de habitantes. Fuentes de los cuatro países y del conjunto: ONS, NRS y NISRA. Faro del conjunto: {f} (NTA, {a}); la NTA no separa los cuatro países.",
    "fr": "* Le Royaume-Uni est formé de l'Angleterre, de l'Écosse, du Pays de Galles et de l'Irlande du Nord. Pour l'ensemble, le N* de 2024 est de {n}, avec {p} millions d'habitants. Sources pour les quatre pays et pour l'ensemble : ONS, NRS et NISRA. Phare de l'ensemble : {f} (NTA, {a}) ; la NTA ne sépare pas les quatre pays.",
    "it": "* Il Regno Unito è formato da Inghilterra, Scozia, Galles e Irlanda del Nord. Nell'insieme, l'N* del 2024 è {n}, con {p} milioni di abitanti. Fonti dei quattro paesi e dell'insieme: ONS, NRS e NISRA. Faro dell'insieme: {f} (NTA, {a}); la NTA non separa i quattro paesi.",
    "zh": "* 英国由英格兰、苏格兰、威尔士和北爱尔兰组成。整体而言，2024年的N*为{n}，人口{p}万。四国及整体的数据来源：ONS、NRS和NISRA。整体的灯塔：{f}（NTA，{a}年）；NTA不单列这四个国家。",
    "ja": "* 英国はイングランド、スコットランド、ウェールズ、北アイルランドで構成されます。全体では2024年のN*は{n}、人口は{p}万人です。4か国と全体の出典：ONS、NRS、NISRA。全体の灯台：{f}（NTA、{a}年）。NTAは4か国を分けていません。",
    "ko": "* 영국은 잉글랜드, 스코틀랜드, 웨일스, 북아일랜드로 이루어져 있습니다. 전체로 보면 2024년 N*는 {n}, 인구는 {p}만 명입니다. 네 나라와 전체의 출처: ONS, NRS, NISRA. 전체의 등대: {f}(NTA, {a}년). NTA는 네 나라를 구분하지 않습니다.",
    "fi": "* Yhdistynyt kuningaskunta koostuu Englannista, Skotlannista, Walesista ja Pohjois-Irlannista. Kokonaisuutena vuoden 2024 N* on {n} ja väkiluku {p} miljoonaa. Neljän maan ja kokonaisuuden lähteet: ONS, NRS ja NISRA. Kokonaisuuden majakka: {f} (NTA, {a}); NTA ei erottele näitä neljää maata.",
}
# fontes nas páginas dos quatro países, no lugar da ONU e da NTA
FONTES = {"ENG": "ONS; Defra", "SCT": "ONS; NRS; Defra", "WLS": "ONS; Defra", "NIR": "ONS; NISRA; Defra"}


def nota(lang: str) -> str:
    c = carregar()["reino_unido"]; v = lambda x, k: f"{x:.{k}f}".replace(".", "," if lang in ("pt", "es", "fr", "it", "fi") else ".")
    return NOTA[lang].format(n=v(c["n_estrela"] + 1e-9, 2), p=f'{round(c["populacao_milhoes"], 1) * 100:.0f}' if lang in ("zh", "ja", "ko") else v(c["populacao_milhoes"], 1), f=c["farol"], a=c["farol_ano"])


def marcado(iso: str, lang: str) -> str:
    """Nome do país no idioma, com * nos quatro do Reino Unido."""
    return nome_pais(iso, lang) + ("*" if iso in PAISES_REINO_UNIDO else "")
