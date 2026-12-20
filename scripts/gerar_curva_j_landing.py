"""
Curva em J (Paper 3) no painel "Contas Nacionais por Nascimentos" da landing ainu.systems.

O desenho (CSS, HTML e o JavaScript que desenha o SVG) fica no próprio landing/ainu-systems/index.html.
Este script só alimenta o que muda com os dados: lê src.emprego_paper3.curva_j para Costa Rica, Itália e
Coreia do Sul (retorno=0 e retorno=teto da demanda) e reescreve o JSON entre <!-- CJ-DATA-BEGIN --> e
<!-- CJ-DATA-END -->, além dos textos marcados com "// CJ" no dicionário i18n da página.

Como usar: depois de mudar algo em src/emprego_paper3.py, rode  python scripts/gerar_curva_j_landing.py .
É idempotente: só reescreve os trechos marcados.

Regra de conteúdo: mesmo aviso do Paper 3 — estudo exploratório, empregos/renda como teto de demanda
(cenário "com retorno"), não é previsão. Traduções feitas por IA, sem revisão nativa, como o resto da landing.
"""

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.emprego_paper3 import PARAMETROS, curva_j  # noqa: E402

PAGINA = RAIZ / "site_ainu" / "home_base.html"  # fonte; depois rode scripts/site_ainu/montar_site.py
PAISES = ["CRI", "ITA", "KOR"]
ISO2 = {"CRI": "CR", "ITA": "IT", "KOR": "KR"}
IDIOMAS = ["pt", "en", "es", "fr", "ko", "it", "zh", "ja", "fi"]

# domínio do eixo Y fixo e compartilhado pelos 3 países: comparar a profundidade do vale entre países é o ponto
# do gráfico, então a escala não pode mudar ao trocar de aba. Verificado contra os 3 países (ver test_curva_j_landing.py).
Y_MIN, Y_MAX = -25.0, 70.0
Y_TICKS = [-20, 0, 20, 40, 60]
ANO_MIN, ANO_MAX = 2024, 2100
X_TICKS = [2024, 2049, 2074, 2099]  # mesmos marcos de 25 anos (um ciclo geracional) usados no resto do projeto


def dados() -> dict:
    paises = []
    for iso in PAISES:
        baixa = curva_j(iso, retorno=0.0)
        alta = curva_j(iso, retorno=PARAMETROS[iso]["retorno_demanda"])
        assert list(baixa.anos) == list(alta.anos) == list(range(ANO_MIN, ANO_MAX + 1))
        assert Y_MIN <= baixa.pct.min() and alta.pct.max() <= Y_MAX, f"{iso}: fora do domínio fixo do eixo Y"
        paises.append(
            {
                "iso": iso,
                "iso2": ISO2[iso],
                "baixa": [round(float(v), 2) for v in baixa.pct],
                "alta": [round(float(v), 2) for v in alta.pct],
                "fundoAnoBaixa": baixa.ano_fundo,
                "fundoPctBaixa": round(baixa.fundo_pct, 2),
                "fundoAnoAlta": alta.ano_fundo,
                "fundoPctAlta": round(alta.fundo_pct, 2),
                "cruzaBaixa": baixa.ano_cruza,
                "cruzaAlta": alta.ano_cruza,
                "retornoPct": round(PARAMETROS[iso]["retorno_demanda"] * 100, 1),
            }
        )
    return {
        "anoMin": ANO_MIN, "anoMax": ANO_MAX, "yMin": Y_MIN, "yMax": Y_MAX,
        "yTicks": Y_TICKS, "xTicks": X_TICKS, "paises": paises,
    }


# --------------------------------------------------------------------------- textos (9 idiomas)
TEXTOS = {
    "pt": {
        "cj_title": "Ter mais filhos custa renda por mais de uma geração, e só depois devolve",
        "cj_sub": "Renda de quem forma o futuro (Estruturadores) na Meta (fecundidade a 2,1) menos na Tendência da ONU, já descontado o custo das crianças adicionais de 0 a 22 anos.",
        "cj_band_low": "sem retorno da demanda",
        "cj_band_high": "com retorno da demanda (teto)",
        "cj_fundo_label": "Fundo",
        "cj_cruza_label": "Volta a ficar positivo em",
        "cj_zero_label": "equilíbrio",
        "cj_note": "Estudo exploratório; não é previsão. O “retorno da demanda” é o teto: parte do custo que volta como renda de terceiros.",
        "cj_method": "Ver o método",
        "cj_stat_low": "Sem retorno: fundo de {fundo}% em {ano}, volta a ficar positivo em {cruza}.",
        "cj_stat_high": "Com retorno ({retorno}% do custo): fundo de {fundo}% em {ano}, volta a ficar positivo em {cruza}.",
    },
    "en": {
        "cj_title": "Having more children costs income for more than a generation, and only then pays back",
        "cj_sub": "Income of those shaping the future (Structurers) under the Target (fertility at 2.1) minus the UN Trend, net of the cost of the additional children aged 0–22.",
        "cj_band_low": "no demand return",
        "cj_band_high": "with demand return (ceiling)",
        "cj_fundo_label": "Trough",
        "cj_cruza_label": "Turns positive again in",
        "cj_zero_label": "break-even",
        "cj_note": "Exploratory study; not a forecast. “Demand return” is the ceiling: the share of the cost that comes back as income for third parties.",
        "cj_method": "See the method",
        "cj_stat_low": "No return: trough of {fundo}% in {ano}, turns positive again in {cruza}.",
        "cj_stat_high": "With return ({retorno}% of the cost): trough of {fundo}% in {ano}, turns positive again in {cruza}.",
    },
    "es": {
        "cj_title": "Tener más hijos cuesta ingresos por más de una generación, y solo después se recupera",
        "cj_sub": "Ingreso de quienes forman el futuro (Estructuradores) en la Meta (fecundidad a 2,1) menos en la Tendencia de la ONU, ya descontado el costo de los hijos adicionales de 0 a 22 años.",
        "cj_band_low": "sin retorno de la demanda",
        "cj_band_high": "con retorno de la demanda (techo)",
        "cj_fundo_label": "Fondo",
        "cj_cruza_label": "Vuelve a ser positivo en",
        "cj_zero_label": "equilibrio",
        "cj_note": "Estudio exploratorio; no es una previsión. El «retorno de la demanda» es el techo: parte del costo que vuelve como ingreso de terceros.",
        "cj_method": "Ver el método",
        "cj_stat_low": "Sin retorno: fondo de {fundo}% en {ano}, vuelve a ser positivo en {cruza}.",
        "cj_stat_high": "Con retorno ({retorno}% del costo): fondo de {fundo}% en {ano}, vuelve a ser positivo en {cruza}.",
    },
    "fr": {
        "cj_title": "Avoir plus d’enfants coûte du revenu pendant plus d’une génération, et ne se rembourse qu’ensuite",
        "cj_sub": "Revenu de ceux qui forment l’avenir (Structurants) dans la Cible (fécondité à 2,1) moins dans la Tendance de l’ONU, net du coût des enfants supplémentaires de 0 à 22 ans.",
        "cj_band_low": "sans retour de la demande",
        "cj_band_high": "avec retour de la demande (plafond)",
        "cj_fundo_label": "Creux",
        "cj_cruza_label": "Redevient positif en",
        "cj_zero_label": "équilibre",
        "cj_note": "Étude exploratoire ; ce n’est pas une prévision. Le « retour de la demande » est le plafond : la part du coût qui revient en revenu pour des tiers.",
        "cj_method": "Voir la méthode",
        "cj_stat_low": "Sans retour : creux de {fundo}% en {ano}, redevient positif en {cruza}.",
        "cj_stat_high": "Avec retour ({retorno}% du coût) : creux de {fundo}% en {ano}, redevient positif en {cruza}.",
    },
    "ko": {
        "cj_title": "자녀가 늘면 소득은 한 세대 넘게 줄고, 그 후에야 회복됩니다",
        "cj_sub": "목표(출산율 2.1) 시나리오에서 미래를 만드는 세대(구조자)의 소득에서 UN 추세 시나리오의 소득을 뺀 값으로, 0~22세 추가 자녀 비용을 이미 뺀 수치입니다.",
        "cj_band_low": "수요 환류 없음",
        "cj_band_high": "수요 환류 포함(상한)",
        "cj_fundo_label": "최저점",
        "cj_cruza_label": "다시 플러스로 전환되는 시점",
        "cj_zero_label": "균형점",
        "cj_note": "탐색적 연구이며 예측이 아닙니다. “수요 환류”는 상한선으로, 비용 중 제3자의 소득으로 돌아오는 부분입니다.",
        "cj_method": "방법 보기",
        "cj_stat_low": "환류 없음: {ano}년에 {fundo}%로 최저점, {cruza}년에 다시 플러스로 전환.",
        "cj_stat_high": "환류 포함(비용의 {retorno}%): {ano}년에 {fundo}%로 최저점, {cruza}년에 다시 플러스로 전환.",
    },
    "it": {
        "cj_title": "Avere più figli costa reddito per più di una generazione, e solo dopo si ripaga",
        "cj_sub": "Reddito di chi forma il futuro (Strutturatori) nell'Obiettivo (fecondità a 2,1) meno nella Tendenza dell'ONU, già al netto del costo dei figli aggiuntivi da 0 a 22 anni.",
        "cj_band_low": "senza ritorno della domanda",
        "cj_band_high": "con ritorno della domanda (tetto)",
        "cj_fundo_label": "Minimo",
        "cj_cruza_label": "Torna positivo nel",
        "cj_zero_label": "equilibrio",
        "cj_note": "Studio esplorativo; non è una previsione. Il «ritorno della domanda» è il tetto: la quota del costo che torna come reddito di terzi.",
        "cj_method": "Vedi il metodo",
        "cj_stat_low": "Senza ritorno: minimo del {fundo}% nel {ano}, torna positivo nel {cruza}.",
        "cj_stat_high": "Con ritorno ({retorno}% del costo): minimo del {fundo}% nel {ano}, torna positivo nel {cruza}.",
    },
    "zh": {
        "cj_title": "多生一个孩子会让收入减少超过一代人，之后才会回报",
        "cj_sub": "在目标情景（生育率2.1）下，塑造未来者（中坚世代）的收入减去联合国趋势情景下的收入，已扣除0至22岁新增子女的成本。",
        "cj_band_low": "无需求回流",
        "cj_band_high": "含需求回流（上限）",
        "cj_fundo_label": "谷底",
        "cj_cruza_label": "转为正值的年份",
        "cj_zero_label": "收支平衡",
        "cj_note": "探索性研究，并非预测。“需求回流”为上限：成本中转化为他人收入的部分。",
        "cj_method": "查看方法",
        "cj_stat_low": "无回流：{ano}年谷底为{fundo}%，{cruza}年转为正值。",
        "cj_stat_high": "含回流（成本的{retorno}%）：{ano}年谷底为{fundo}%，{cruza}年转为正值。",
    },
    "ja": {
        "cj_title": "子どもが増えると所得は1世代以上減り、その後でようやく回収される",
        "cj_sub": "目標シナリオ（出生率2.1）における未来を形づくる世代（ストラクチャラー）の所得から、国連トレンドシナリオの所得を差し引いた値（0〜22歳の追加の子どもの費用を控除済み）。",
        "cj_band_low": "需要還元なし",
        "cj_band_high": "需要還元あり（上限）",
        "cj_fundo_label": "底",
        "cj_cruza_label": "再びプラスに転じる年",
        "cj_zero_label": "収支均衡",
        "cj_note": "探索的研究であり予測ではありません。「需要還元」は上限であり、費用のうち第三者の所得として戻る部分です。",
        "cj_method": "方法を見る",
        "cj_stat_low": "還元なし：{ano}年に{fundo}%で底、{cruza}年に再びプラスへ。",
        "cj_stat_high": "還元あり（費用の{retorno}%）：{ano}年に{fundo}%で底、{cruza}年に再びプラスへ。",
    },
    "fi": {
        "cj_title": "Useampi lapsi maksaa tuloja yli sukupolven ajan, ja vasta sitten se maksaa itsensä takaisin",
        "cj_sub": "Tulevaisuuden rakentajien (Rakentajat) tulo Tavoitteessa (hedelmällisyys 2,1) miinus YK:n Trendissä, josta on jo vähennetty 0–22-vuotiaiden lisälasten kustannus.",
        "cj_band_low": "ilman kysynnän paluuta",
        "cj_band_high": "kysynnän paluun kanssa (katto)",
        "cj_fundo_label": "Pohja",
        "cj_cruza_label": "Muuttuu jälleen positiiviseksi",
        "cj_zero_label": "tasapaino",
        "cj_note": "Kokeellinen tutkimus; ei ennuste. ”Kysynnän paluu” on katto: osuus kustannuksesta, joka palautuu kolmansien osapuolten tulona.",
        "cj_method": "Katso menetelmä",
        "cj_stat_low": "Ilman paluuta: pohja {fundo} % vuonna {ano}, muuttuu positiiviseksi vuonna {cruza}.",
        "cj_stat_high": "Paluun kanssa ({retorno} % kustannuksesta): pohja {fundo} % vuonna {ano}, muuttuu positiiviseksi vuonna {cruza}.",
    },
}


def aplicar(caminho: Path) -> None:
    bruto = caminho.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in bruto else "\n"
    s = bruto.replace("\r\n", "\n")

    json_txt = json.dumps(dados(), ensure_ascii=False, separators=(",", ":"))
    bloco = (
        "<!-- CJ-DATA-BEGIN -->\n"
        f'        <script type="application/json" id="cj-data">{json_txt}</script>\n'
        "        <!-- CJ-DATA-END -->"
    )
    s, n = re.subn(r"<!-- CJ-DATA-BEGIN -->.*?<!-- CJ-DATA-END -->", lambda _m: bloco, s, flags=re.S)
    assert n == 1, "marcadores CJ-DATA não encontrados (ou duplicados) no index.html"

    s = re.sub(r"^[ \t]*cj_\w+: .*// CJ\n", "", s, flags=re.M)
    for lang in IDIOMAS:
        m = re.search(rf"^(\s*){lang}: \{{\n", s, flags=re.M)
        assert m, f"bloco do idioma {lang} não encontrado"
        ident = m.group(1) + "  "
        chaves = "".join(f"{ident}{k}: {json.dumps(v, ensure_ascii=False)}, // CJ\n" for k, v in TEXTOS[lang].items())
        s = s[: m.end()] + chaves + s[m.end():]

    caminho.write_bytes(s.replace("\n", nl).encode("utf-8"))


if __name__ == "__main__":
    aplicar(PAGINA)
    print(f"ok: curva em J de {len(dados()['paises'])} países e textos em {len(IDIOMAS)} idiomas aplicados em {PAGINA.relative_to(RAIZ)}")
