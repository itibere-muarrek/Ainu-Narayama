"""
Ranking do N*_Obs (33 países) e bloco "N* em 30 segundos" no topo da landing ainu.systems.

O desenho (CSS, HTML e o renderizador em JavaScript) fica no próprio landing/ainu-systems/index.html.
Este script só alimenta o que muda com os dados e com os textos:

  1) os valores: lê data/processed/n_index_2024.csv (única fonte; coluna n_estrela = N*_Obs, coluna status = zona
     provisória) e reescreve o JSON entre <!-- RANK-DATA-BEGIN --> e <!-- RANK-DATA-END -->;
  2) os textos em 9 idiomas: reescreve as chaves marcadas com "// RANK" no dicionário i18n da página.

Como usar: depois de regenerar n_index_2024.csv (ou de mudar um texto abaixo), rode  python scripts/gerar_ranking_landing.py .
É idempotente: só reescreve os trechos marcados.

Regra de conteúdo: o texto só afirma o que a página já afirma (zonas provisórias, teste F4, N*_Obs sem ajustes) e
a fórmula do glossário (N* = √(NGII_Obs × Fator_Geracional)). Traduções feitas por IA, sem revisão nativa, como no
resto da landing (aviso ai_translation_note).
"""

import csv
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.config import LIMIARES_5_ZONAS_NORMALIZADOS, PAISES_REINO_UNIDO, PAISES_SITES  # noqa: E402
from src.i18n_reino_unido import marcado, nota  # noqa: E402
from src.registro_n import como_linhas  # noqa: E402

PAGINA = RAIZ / "site_ainu" / "home_base.html"  # fonte; depois rode scripts/site_ainu/montar_site.py
ANO = 2024
EIXO_MAX = 5.0
PAPER3 = {"ITA", "KOR", "CRI"}  # países do Paper 3 (em destaque)
IDIOMAS = ["pt", "en", "es", "fr", "ko", "it", "zh", "ja", "fi"]

ISO2 = {
    "ARG": "AR", "AUS": "AU", "BRA": "BR", "CHL": "CL", "CHN": "CN", "COD": "CD", "CRI": "CR", "DEU": "DE",
    "EGY": "EG", "ETH": "ET", "FRA": "FR", "ENG": "GB-ENG", "SCT": "GB-SCT", "WLS": "GB-WLS", "NIR": "GB-NIR", "IDN": "ID", "IND": "IN", "IRN": "IR", "ITA": "IT",
    "JPN": "JP", "KOR": "KR", "MAR": "MA", "MEX": "MX", "NGA": "NG", "POL": "PL", "PRY": "PY", "RUS": "RU",
    "SAU": "SA", "SWE": "SE", "THA": "TH", "USA": "US", "VNM": "VN", "ZAF": "ZA",
}

# --------------------------------------------------------------------------- textos (9 idiomas)
TEXTOS = {
    "pt": {
        "thirty_title": "N* em 30 segundos",
        "thirty_1": "<strong>O que mede:</strong> se uma sociedade renova suas gerações. Combina a razão entre quem forma o futuro e quem já cumpriu o ciclo, os nascimentos frente às mortes e a variação da fecundidade em 25 anos.",
        "thirty_2": "<strong>Como ler:</strong> não é “quanto maior, melhor”. A faixa de equilíbrio vai de 0,90 a 1,40; abaixo, a base geracional encolhe; acima, cresce além do que a sociedade consegue absorver.",
        "thirty_3": "<strong>Limites:</strong> é o valor observado, sem ajustes, e as zonas são provisórias: em vários países mudam com pequenas escolhas (teste F4). Não é previsão.",
        "rank_title": "N*_Obs 2024 · 33 países",
        "rank_sub": "Cor do ponto = zona provisória. Em destaque: países do Paper 3.",
        "rank_src": "Fonte: UN WPP 2024; cálculo do AINU.Systems (derivado, DER).",
        "rank_csv": "Dados (CSV)",
        "rank_table": "Ver a tabela de dados",
        "rank_col_pais": "País",
        "rank_col_zona": "Zona (provisória)",
        "rank_prov": "provisória",
        "rank_aria": "Ranking do N*_Obs 2024 de 33 países, do maior (acima) ao menor (abaixo).",
    },
    "en": {
        "thirty_title": "N* in 30 seconds",
        "thirty_1": "<strong>What it measures:</strong> whether a society renews its generations. It combines the ratio between those who shape the future and those who have completed the cycle, births relative to deaths, and the change in fertility over 25 years.",
        "thirty_2": "<strong>How to read it:</strong> not “higher is better”. The equilibrium band runs from 0.90 to 1.40; below it, the generational base shrinks; above it, it grows beyond what society can absorb.",
        "thirty_3": "<strong>Limits:</strong> it is the observed value, with no adjustments, and the zones are provisional: for several countries they change with small choices (test F4). It is not a forecast.",
        "rank_title": "N*_Obs 2024 · 33 countries",
        "rank_sub": "Dot colour = provisional zone. Highlighted: Paper 3 countries.",
        "rank_src": "Source: UN WPP 2024; AINU.Systems calculation (derived, DER).",
        "rank_csv": "Data (CSV)",
        "rank_table": "View the data table",
        "rank_col_pais": "Country",
        "rank_col_zona": "Zone (provisional)",
        "rank_prov": "provisional",
        "rank_aria": "Ranking of N*_Obs 2024 for 33 countries, highest at the top.",
    },
    "es": {
        "thirty_title": "N* en 30 segundos",
        "thirty_1": "<strong>Qué mide:</strong> si una sociedad renueva sus generaciones. Combina la razón entre quienes forman el futuro y quienes ya cumplieron el ciclo, los nacimientos frente a las muertes y la variación de la fecundidad en 25 años.",
        "thirty_2": "<strong>Cómo leerlo:</strong> no es «cuanto más alto, mejor». La franja de equilibrio va de 0,90 a 1,40; por debajo, la base generacional se reduce; por encima, crece más allá de lo que la sociedad puede absorber.",
        "thirty_3": "<strong>Límites:</strong> es el valor observado, sin ajustes, y las zonas son provisionales: en varios países cambian con pequeñas decisiones (prueba F4). No es una previsión.",
        "rank_title": "N*_Obs 2024 · 33 países",
        "rank_sub": "Color del punto = zona provisional. Destacados: países del Paper 3.",
        "rank_src": "Fuente: UN WPP 2024; cálculo de AINU.Systems (derivado, DER).",
        "rank_csv": "Datos (CSV)",
        "rank_table": "Ver la tabla de datos",
        "rank_col_pais": "País",
        "rank_col_zona": "Zona (provisional)",
        "rank_prov": "provisional",
        "rank_aria": "Ranking del N*_Obs 2024 de 33 países, del mayor (arriba) al menor (abajo).",
    },
    "fr": {
        "thirty_title": "N* en 30 secondes",
        "thirty_1": "<strong>Ce qu’il mesure :</strong> si une société renouvelle ses générations. Il combine le rapport entre ceux qui forment l’avenir et ceux qui ont achevé leur cycle, les naissances rapportées aux décès et l’évolution de la fécondité sur 25 ans.",
        "thirty_2": "<strong>Comment le lire :</strong> ce n’est pas « plus c’est haut, mieux c’est ». La zone d’équilibre va de 0,90 à 1,40 ; en dessous, la base générationnelle se réduit ; au-dessus, elle croît au-delà de ce que la société peut absorber.",
        "thirty_3": "<strong>Limites :</strong> c’est la valeur observée, sans ajustement, et les zones sont provisoires : pour plusieurs pays, elles changent selon de petits choix (test F4). Ce n’est pas une prévision.",
        "rank_title": "N*_Obs 2024 · 33 pays",
        "rank_sub": "Couleur du point = zone provisoire. En évidence : pays du Paper 3.",
        "rank_src": "Source : UN WPP 2024 ; calcul d’AINU.Systems (dérivé, DER).",
        "rank_csv": "Données (CSV)",
        "rank_table": "Voir le tableau de données",
        "rank_col_pais": "Pays",
        "rank_col_zona": "Zone (provisoire)",
        "rank_prov": "provisoire",
        "rank_aria": "Classement du N*_Obs 2024 de 33 pays, du plus élevé (en haut) au plus bas (en bas).",
    },
    "ko": {
        "thirty_title": "30초로 보는 N*",
        "thirty_1": "<strong>무엇을 측정하나:</strong> 사회가 세대를 갱신하고 있는지입니다. 미래를 만드는 층과 이미 주기를 마친 층의 비율, 사망 대비 출생, 25년간의 출산율 변화를 결합합니다.",
        "thirty_2": "<strong>읽는 법:</strong> “높을수록 좋다”가 아닙니다. 균형 구간은 0.90~1.40이며, 그보다 낮으면 세대의 기반이 줄어들고 높으면 사회가 감당할 수 있는 범위를 넘어 늘어납니다.",
        "thirty_3": "<strong>한계:</strong> 조정을 가하지 않은 관측값이며 구간은 잠정적입니다. 여러 나라에서 작은 선택에도 구간이 바뀝니다(F4 검정). 예측이 아닙니다.",
        "rank_title": "N*_Obs 2024 · 33개국",
        "rank_sub": "점 색 = 잠정 구간. 강조: Paper 3 대상 국가.",
        "rank_src": "출처: UN WPP 2024; AINU.Systems 계산(파생값, DER).",
        "rank_csv": "데이터(CSV)",
        "rank_table": "데이터 표 보기",
        "rank_col_pais": "국가",
        "rank_col_zona": "구간(잠정)",
        "rank_prov": "잠정",
        "rank_aria": "33개국의 2024년 N*_Obs 순위. 위가 높고 아래가 낮음.",
    },
    "it": {
        "thirty_title": "N* in 30 secondi",
        "thirty_1": "<strong>Cosa misura:</strong> se una società rinnova le proprie generazioni. Combina il rapporto tra chi forma il futuro e chi ha già concluso il ciclo, le nascite rispetto ai decessi e la variazione della fecondità in 25 anni.",
        "thirty_2": "<strong>Come leggerlo:</strong> non è «più alto, meglio è». La fascia di equilibrio va da 0,90 a 1,40; al di sotto, la base generazionale si restringe; al di sopra, cresce oltre ciò che la società riesce ad assorbire.",
        "thirty_3": "<strong>Limiti:</strong> è il valore osservato, senza correzioni, e le zone sono provvisorie: in vari paesi cambiano con piccole scelte (test F4). Non è una previsione.",
        "rank_title": "N*_Obs 2024 · 33 paesi",
        "rank_sub": "Colore del punto = zona provvisoria. In evidenza: paesi del Paper 3.",
        "rank_src": "Fonte: UN WPP 2024; calcolo di AINU.Systems (derivato, DER).",
        "rank_csv": "Dati (CSV)",
        "rank_table": "Vedi la tabella dei dati",
        "rank_col_pais": "Paese",
        "rank_col_zona": "Zona (provvisoria)",
        "rank_prov": "provvisoria",
        "rank_aria": "Classifica del N*_Obs 2024 di 33 paesi, dal più alto (in alto) al più basso (in basso).",
    },
    "zh": {
        "thirty_title": "30秒了解N*",
        "thirty_1": "<strong>衡量什么：</strong>一个社会能否更新自己的世代。它综合了塑造未来的人群与已完成生命周期的人群之比、出生与死亡之比，以及25年间生育率的变化。",
        "thirty_2": "<strong>如何解读：</strong>并非“越高越好”。均衡区间为0.90至1.40；低于该区间，世代基础萎缩；高于该区间，增长超出社会的承载能力。",
        "thirty_3": "<strong>局限：</strong>这是未经调整的观测值，分区仅为暂定：在多个国家，细微的选择就会改变分区（F4检验）。这不是预测。",
        "rank_title": "N*_Obs 2024 · 33个国家",
        "rank_sub": "圆点颜色 = 暂定分区。突出显示：Paper 3 涉及的国家。",
        "rank_src": "来源：UN WPP 2024；AINU.Systems 计算（衍生数据，DER）。",
        "rank_csv": "数据（CSV）",
        "rank_table": "查看数据表",
        "rank_col_pais": "国家",
        "rank_col_zona": "分区（暂定）",
        "rank_prov": "暂定",
        "rank_aria": "33个国家2024年N*_Obs排名，由高（上）到低（下）。",
    },
    "ja": {
        "thirty_title": "30秒でわかるN*",
        "thirty_1": "<strong>何を測るか：</strong>社会が世代を更新できているかどうか。未来を担う層とすでに周期を終えた層の比、死亡に対する出生、25年間の出生力の変化を組み合わせています。",
        "thirty_2": "<strong>読み方：</strong>「高いほど良い」ではありません。均衡の範囲は0.90〜1.40で、それより低いと世代の基盤が縮み、高いと社会が吸収できる範囲を超えて増えます。",
        "thirty_3": "<strong>限界：</strong>調整を加えない観測値で、区分は暫定です。いくつかの国では小さな選択で区分が変わります（F4検定）。予測ではありません。",
        "rank_title": "N*_Obs 2024 · 33か国",
        "rank_sub": "点の色＝暫定区分。強調表示：Paper 3 の対象国。",
        "rank_src": "出典：UN WPP 2024；AINU.Systems による算出（派生値、DER）。",
        "rank_csv": "データ（CSV）",
        "rank_table": "データ表を見る",
        "rank_col_pais": "国",
        "rank_col_zona": "区分（暫定）",
        "rank_prov": "暫定",
        "rank_aria": "33か国の2024年N*_Obsランキング。上が高く、下が低い。",
    },
    "fi": {
        "thirty_title": "N* 30 sekunnissa",
        "thirty_1": "<strong>Mitä se mittaa:</strong> uudistaako yhteiskunta sukupolviaan. Se yhdistää tulevaisuutta rakentavien ja kiertonsa jo päättäneiden suhteen, syntyvyyden suhteessa kuolemiin ja hedelmällisyyden muutoksen 25 vuoden ajalta.",
        "thirty_2": "<strong>Miten lukea:</strong> ei ole kyse siitä, että suurempi on parempi. Tasapainoalue on 0,90–1,40; sen alapuolella sukupolvien perusta kapenee, yläpuolella se kasvaa yli sen, mitä yhteiskunta pystyy omaksumaan.",
        "thirty_3": "<strong>Rajoitukset:</strong> kyseessä on havaittu arvo ilman korjauksia, ja vyöhykkeet ovat alustavia: useassa maassa ne muuttuvat pienillä valinnoilla (F4-testi). Se ei ole ennuste.",
        "rank_title": "N*_Obs 2024 · 33 maata",
        "rank_sub": "Pisteen väri = alustava vyöhyke. Korostettu: Paper 3 -maat.",
        "rank_src": "Lähde: UN WPP 2024; AINU.Systemsin laskenta (johdettu, DER).",
        "rank_csv": "Data (CSV)",
        "rank_table": "Näytä datataulukko",
        "rank_col_pais": "Maa",
        "rank_col_zona": "Vyöhyke (alustava)",
        "rank_prov": "alustava",
        "rank_aria": "33 maan N*_Obs 2024 -järjestys, suurin ylhäällä.",
    },
}


def codigo_zona(status: str) -> str:
    if "(PEC)" in status:
        return "PEC"
    if "(PEEC)" in status:
        return "PEEC"
    if "(PEA)" in status:
        return "PEA"
    if "Acelerada" in status:
        return "TA"
    if "Populacional" in status:
        return "TP"
    raise ValueError(f"zona não reconhecida: {status!r}")


def dados() -> dict:
    linhas = como_linhas()  # registro único do N* (data/publicado/n_estrela.json)
    assert len(linhas) == 33, f"esperados 33 países no registro, encontrados {len(linhas)}"
    paises = []
    for r in linhas:
        iso = r["codigo"]
        assert iso in ISO2, f"sem ISO2 para {iso}"
        assert iso in PAISES_SITES, f"{iso} ausente de src.config.PAISES_SITES"
        n = float(r["n_estrela"])
        assert 0 < n < EIXO_MAX, f"N* fora do eixo para {iso}: {n}"
        item = {"iso": iso, "iso2": ISO2[iso], "nome": marcado(iso, "pt"), "n": round(n, 4), "z": codigo_zona(r["status"])}
        if iso in PAISES_REINO_UNIDO:  # o navegador não traduz os nomes dos quatro
            item["nomes"] = {l: marcado(iso, l) for l in IDIOMAS}
        if iso in PAPER3:
            item["p3"] = 1
        paises.append(item)
    paises.sort(key=lambda p: -p["n"])
    lim = LIMIARES_5_ZONAS_NORMALIZADOS
    limiares = [round(lim[k], 2) for k in ("pec", "tensao_acelerada", "pea", "tensao_populacional")]
    assert limiares == [0.71, 0.9, 1.4, 2.0], f"limiares inesperados: {limiares}"
    return {"ano": ANO, "max": EIXO_MAX, "limiares": limiares, "paises": paises}


for _l in IDIOMAS:
    TEXTOS[_l]["rank_reino_unido"] = nota(_l)


def aplicar(caminho: Path) -> None:
    bruto = caminho.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in bruto else "\n"
    s = bruto.replace("\r\n", "\n")

    # 1) valores: troca o JSON entre os marcadores
    json_txt = json.dumps(dados(), ensure_ascii=False, separators=(",", ":"))
    bloco = (
        "<!-- RANK-DATA-BEGIN -->\n"
        f'        <script type="application/json" id="rank-data">{json_txt}</script>\n'
        "        <!-- RANK-DATA-END -->"
    )
    s, n = re.subn(r"<!-- RANK-DATA-BEGIN -->.*?<!-- RANK-DATA-END -->", lambda _m: bloco, s, flags=re.S)
    assert n == 1, "marcadores RANK-DATA não encontrados (ou duplicados) no index.html"

    # 2) textos: limpa as chaves antigas e reinsere em cada idioma
    s = re.sub(r"^[ \t]*(?:thirty|rank)_\w+: .*// RANK\n", "", s, flags=re.M)
    for lang in IDIOMAS:
        m = re.search(rf"^(\s*){lang}: \{{\n", s, flags=re.M)
        assert m, f"bloco do idioma {lang} não encontrado"
        ident = m.group(1) + "  "
        chaves = "".join(f"{ident}{k}: {json.dumps(v, ensure_ascii=False)}, // RANK\n" for k, v in TEXTOS[lang].items())
        s = s[: m.end()] + chaves + s[m.end():]

    caminho.write_bytes(s.replace("\n", nl).encode("utf-8"))


if __name__ == "__main__":
    aplicar(PAGINA)
    print(f"ok: ranking de {len(dados()['paises'])} países e textos em {len(IDIOMAS)} idiomas aplicados em {PAGINA.relative_to(RAIZ)}")
