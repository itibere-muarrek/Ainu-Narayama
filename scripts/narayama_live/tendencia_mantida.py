"""Textos da tendência mantida e da volta a 2,1 (regra do autor, 29/12/2026) nas páginas de país e na Tabela Geracional do narayama.live.
Mesma regra e mesmos números da home (home/dados.json). Só o narayama.live: src/i18n.py, usado também no ainu.systems, fica como está.
Ordem dos idiomas: pt, en, es, fr, it, zh, ja, ko, fi."""
import json
import re
from pathlib import Path

from src.i18n import GLOSSARIO, glossario_descricao, glossario_termo, t

IDIOMAS = ["pt", "en", "es", "fr", "it", "zh", "ja", "ko", "fi"]


def dados() -> dict:
    return json.loads((Path(__file__).resolve().parent / "home" / "dados.json").read_text(encoding="utf-8"))["paises"]


COL_TEND = ["Tendência mantida", "Sustained trend", "Tendencia mantenida", "Tendance maintenue", "Tendenza mantenuta", "趋势延续", "趨勢が続いた場合", "추세 지속", "Jatkuva trendi"]
PAR = ["tendência · 2,1", "trend · 2.1", "tendencia · 2,1", "tendance · 2,1", "tendenza · 2,1", "趋势 · 2.1", "趨勢 · 2.1", "추세 · 2.1", "trendi · 2,1"]
# {r}: de onde vem o ritmo (RITMO, ou EGITO na RD Congo); {a}: ano em que o N* cai abaixo de 0,71
CEN_SUB = [
    "O N* a cada 25 anos: com a tendência mantida, em que os filhos por mulher seguem {r}; e com a volta a 2,1 filhos por mulher em 25 anos, a partir de {a}, ano em que o N* cai abaixo de 0,71. Mortalidade de 2024 e sem migração.",
    "N* every 25 years: on the sustained trend, in which children per woman follow {r}; and with a return to 2.1 children per woman within 25 years, starting in {a}, the year N* falls below 0.71. 2024 mortality and no migration.",
    "El N* cada 25 años: con la tendencia mantenida, en la que los hijos por mujer siguen {r}; y con la vuelta a 2,1 hijos por mujer en 25 años, a partir de {a}, año en que el N* cae por debajo de 0,71. Mortalidad de 2024 y sin migración.",
    "Le N* tous les 25 ans : avec la tendance maintenue, où les enfants par femme suivent {r} ; et avec le retour à 2,1 enfants par femme en 25 ans, à partir de {a}, année où le N* passe sous 0,71. Mortalité de 2024 et sans migration.",
    "Il N* ogni 25 anni: con la tendenza mantenuta, in cui i figli per donna seguono {r}; e con il ritorno a 2,1 figli per donna in 25 anni, a partire dal {a}, anno in cui l'N* scende sotto 0,71. Mortalità del 2024 e senza migrazione.",
    "每25年的N*：其一为趋势延续，即每名妇女子女数沿{r}变化；其二为自{a}年（N*降至0.71以下之年）起，在25年内恢复到每名妇女2.1个孩子。采用2024年死亡率，不计迁移。",
    "25年ごとのN*：趨勢が続いた場合は、女性1人あたりの子ども数が{r}に従います。もう一方は、N*が0.71を下回る{a}年から25年で女性1人あたり2.1人に戻る場合です。2024年の死亡率を用い、移動は含みません。",
    "25년마다의 N*: 추세가 이어질 경우 여성 1인당 자녀 수는 {r}을 따릅니다. 다른 하나는 N*가 0.71 아래로 떨어지는 {a}년부터 25년 안에 여성 1인당 2.1명으로 돌아가는 경우입니다. 2024년 사망률을 적용하고 이주는 제외합니다.",
    "N* 25 vuoden välein: jatkuvalla trendillä, jossa lasten määrä naista kohden seuraa {r}; ja paluulla 2,1 lapseen naista kohden 25 vuodessa alkaen vuodesta {a}, jona N* laskee alle 0,71:n. Vuoden 2024 kuolleisuus, ilman muuttoliikettä.",
]
RITMO = ["o movimento medido nos últimos 25 anos (a queda desde o ponto mais alto entre 1999 e 2024, no mesmo ritmo)", "the movement measured over the last 25 years (the fall from the highest point between 1999 and 2024, at the same pace)",
         "el movimiento medido en los últimos 25 años (la caída desde el punto más alto entre 1999 y 2024, al mismo ritmo)", "le mouvement mesuré au cours des 25 dernières années (la baisse depuis le point le plus haut entre 1999 et 2024, au même rythme)",
         "il movimento misurato negli ultimi 25 anni (il calo dal punto più alto tra il 1999 e il 2024, allo stesso ritmo)", "过去25年实测的走势（自1999至2024年间最高点以来的下降，速度不变）", "過去25年間に測定された動き（1999年から2024年の間の最高点からの低下、同じ速さ）",
         "지난 25년 동안 측정된 움직임(1999년에서 2024년 사이의 최고점 이후 하락, 같은 속도)", "viimeisten 25 vuoden mitattua liikettä (laskua korkeimmasta kohdasta vuosina 1999–2024, samaa vauhtia)"]
EGITO = ["a queda medida no Egito desde que ele tinha a mesma fertilidade", "the fall measured in Egypt since Egypt had the same fertility", "la caída medida en Egipto desde que este tenía la misma fertilidad", "la baisse mesurée en Égypte depuis que celle-ci avait la même fécondité",
         "il calo misurato in Egitto da quando questo aveva la stessa fertilità", "埃及自具有相同生育率以来的实测下降", "エジプトが同じ出生率だった時点からの実測の低下", "이집트가 같은 출산율이었던 때부터 측정된 하락", "Egyptissä mitattua laskua siitä lähtien, kun Egyptin hedelmällisyys oli sama"]

RESUMO = [
    "As projeções comparam três valores: população atual, população em 2074 com a tendência mantida e população em 2074 com a volta a 2,1 filhos por mulher. Não constituem previsão.",
    "The projections compare three values: current population, 2074 population on the sustained trend, and 2074 population with the return to 2.1 children per woman. They are not a forecast.",
    "Las proyecciones comparan tres valores: población actual, población en 2074 con la tendencia mantenida y población en 2074 con la vuelta a 2,1 hijos por mujer. No constituyen una previsión.",
    "Les projections comparent trois valeurs : population actuelle, population en 2074 avec la tendance maintenue et population en 2074 avec le retour à 2,1 enfants par femme. Elles ne constituent pas une prévision.",
    "Le proiezioni confrontano tre valori: popolazione attuale, popolazione nel 2074 con la tendenza mantenuta e popolazione nel 2074 con il ritorno a 2,1 figli per donna. Non costituiscono una previsione.",
    "推算比较三个数值：当前人口、趋势延续下2074年的人口，以及恢复到每名妇女2.1个孩子时2074年的人口。这不构成预测。",
    "この推計は3つの値を比較します。現在の人口、趨勢が続いた場合の2074年の人口、女性1人あたり2.1人に戻った場合の2074年の人口です。予測ではありません。",
    "이 추계는 세 값을 비교합니다. 현재 인구, 추세가 이어질 때의 2074년 인구, 여성 1인당 2.1명으로 돌아갈 때의 2074년 인구입니다. 예측이 아닙니다.",
    "Laskelmat vertaavat kolmea arvoa: nykyinen väestö, väestö vuonna 2074 trendin jatkuessa ja väestö vuonna 2074, kun palataan 2,1 lapseen naista kohden. Ne eivät ole ennuste.",
]
# definições de P_tendência, P_eq e P_2.1 (também no glossário da página)
P_TEND = [
    "População em 2074 com a tendência mantida: a taxa de fertilidade segue o movimento medido nos últimos 25 anos, a queda desde o seu ponto mais alto entre 1999 e 2024, no mesmo ritmo. A República Democrática do Congo segue a queda medida no Egito desde que ele tinha a mesma fertilidade.",
    "Population in 2074 on the sustained trend: the fertility rate follows the movement measured over the last 25 years, the fall from its highest point between 1999 and 2024, at the same pace. The Democratic Republic of the Congo follows the fall measured in Egypt since Egypt had the same fertility.",
    "Población en 2074 con la tendencia mantenida: la tasa de fertilidad sigue el movimiento medido en los últimos 25 años, la caída desde su punto más alto entre 1999 y 2024, al mismo ritmo. La República Democrática del Congo sigue la caída medida en Egipto desde que este tenía la misma fertilidad.",
    "Population en 2074 avec la tendance maintenue : le taux de fécondité suit le mouvement mesuré au cours des 25 dernières années, la baisse depuis son point le plus haut entre 1999 et 2024, au même rythme. La République démocratique du Congo suit la baisse mesurée en Égypte depuis que celle-ci avait la même fécondité.",
    "Popolazione nel 2074 con la tendenza mantenuta: il tasso di fertilità segue il movimento misurato negli ultimi 25 anni, il calo dal suo punto più alto tra il 1999 e il 2024, allo stesso ritmo. La Repubblica Democratica del Congo segue il calo misurato in Egitto da quando questo aveva la stessa fertilità.",
    "趋势延续下2074年的人口：生育率沿过去25年实测的走势变化，即按同样的速度延续自1999至2024年间最高点以来的下降。刚果民主共和国沿用埃及自具有相同生育率以来的实测下降。",
    "趨勢が続いた場合の2074年の人口。出生率は過去25年間に測定された動き、すなわち1999年から2024年の間の最高点からの低下を同じ速さで続けます。コンゴ民主共和国は、エジプトが同じ出生率だった時点からの実測の低下に従います。",
    "추세가 이어질 때의 2074년 인구. 출산율은 지난 25년 동안 측정된 움직임, 즉 1999년에서 2024년 사이의 최고점 이후 하락을 같은 속도로 이어 갑니다. 콩고민주공화국은 이집트가 같은 출산율이었던 때부터 측정된 하락을 따릅니다.",
    "Väestö vuonna 2074 trendin jatkuessa: hedelmällisyysluku seuraa viimeisten 25 vuoden mitattua liikettä eli laskua korkeimmasta kohdastaan vuosina 1999–2024 samaa vauhtia. Kongon demokraattinen tasavalta seuraa Egyptissä mitattua laskua siitä lähtien, kun Egyptin hedelmällisyys oli sama.",
]
P_EQ = [
    "População em 2074 com a volta a 2,1 filhos por mulher: a volta começa no ano em que o N* de cada país cai abaixo de 0,71, chega a 2,1 em 25 anos e permanece; até lá, vale a tendência mantida.",
    "Population in 2074 with the return to 2.1 children per woman: the return starts in the year each country's N* falls below 0.71, reaches 2.1 in 25 years and stays there; until then, the sustained trend applies.",
    "Población en 2074 con la vuelta a 2,1 hijos por mujer: la vuelta empieza en el año en que el N* de cada país cae por debajo de 0,71, llega a 2,1 en 25 años y permanece; hasta entonces, vale la tendencia mantenida.",
    "Population en 2074 avec le retour à 2,1 enfants par femme : le retour commence l'année où le N* de chaque pays passe sous 0,71, atteint 2,1 en 25 ans et s'y maintient ; jusque-là, la tendance maintenue s'applique.",
    "Popolazione nel 2074 con il ritorno a 2,1 figli per donna: il ritorno comincia nell'anno in cui l'N* di ogni paese scende sotto 0,71, arriva a 2,1 in 25 anni e vi rimane; fino ad allora vale la tendenza mantenuta.",
    "恢复到每名妇女2.1个孩子时2074年的人口：从各国N*降至0.71以下的那一年开始回升，在25年内达到2.1并保持；在此之前沿用趋势延续。",
    "女性1人あたり2.1人に戻った場合の2074年の人口。各国のN*が0.71を下回る年に回復が始まり、25年で2.1に達して維持されます。それまでは趨勢が続きます。",
    "여성 1인당 2.1명으로 돌아갈 때의 2074년 인구. 각국의 N*가 0.71 아래로 떨어지는 해에 회복이 시작되어 25년 안에 2.1에 이르고 유지됩니다. 그때까지는 추세가 이어집니다.",
    "Väestö vuonna 2074, kun palataan 2,1 lapseen naista kohden: paluu alkaa vuonna, jona maan N* laskee alle 0,71:n, saavuttaa 2,1:n 25 vuodessa ja pysyy siinä; siihen asti jatkuu trendi.",
]
P_21 = [
    "População no ano em que a volta chega a 2,1 filhos por mulher, 25 anos depois de o N* do país cair abaixo de 0,71. Ver também P_eq e P_tendência.",
    "Population in the year the return reaches 2.1 children per woman, 25 years after the country's N* falls below 0.71. See also P_eq and P_tendência.",
    "Población en el año en que la vuelta llega a 2,1 hijos por mujer, 25 años después de que el N* del país caiga por debajo de 0,71. Ver también P_eq y P_tendência.",
    "Population l'année où le retour atteint 2,1 enfants par femme, 25 ans après le passage du N* du pays sous 0,71. Voir aussi P_eq et P_tendência.",
    "Popolazione nell'anno in cui il ritorno arriva a 2,1 figli per donna, 25 anni dopo che l'N* del paese è sceso sotto 0,71. Vedi anche P_eq e P_tendência.",
    "恢复达到每名妇女2.1个孩子之年的人口，即该国N*降至0.71以下的25年之后。另见P_eq和P_tendência。",
    "回復が女性1人あたり2.1人に達する年の人口。その国のN*が0.71を下回ってから25年後です。P_eqおよびP_tendênciaも参照。",
    "회복이 여성 1인당 2.1명에 이르는 해의 인구로, 해당 국가의 N*가 0.71 아래로 떨어진 지 25년 뒤입니다. P_eq와 P_tendência도 참고.",
    "Väestö vuonna, jona paluu saavuttaa 2,1 lasta naista kohden, 25 vuotta sen jälkeen, kun maan N* on laskenut alle 0,71:n. Katso myös P_eq ja P_tendência.",
]
AMBOS = [
    "Nos dois casos: idades e mortalidade de 2024, sem migração, e teto de 36,2 pessoas por hectare de terra arável, o do Egito em 2023. Cálculo: AINU.Systems.",
    "In both cases: 2024 ages and mortality, no migration, and a ceiling of 36.2 people per hectare of arable land, Egypt's figure in 2023. Calculation: AINU.Systems.",
    "En ambos casos: edades y mortalidad de 2024, sin migración, y techo de 36,2 personas por hectárea de tierra cultivable, el de Egipto en 2023. Cálculo: AINU.Systems.",
    "Dans les deux cas : âges et mortalité de 2024, sans migration, et plafond de 36,2 personnes par hectare de terre arable, celui de l'Égypte en 2023. Calcul : AINU.Systems.",
    "In entrambi i casi: età e mortalità del 2024, senza migrazione, e tetto di 36,2 persone per ettaro di terra arabile, quello dell'Egitto nel 2023. Calcolo: AINU.Systems.",
    "两种情形均采用2024年的年龄结构和死亡率，不计迁移，上限为每公顷耕地36.2人（埃及2023年的水平）。计算：AINU.Systems。",
    "いずれも2024年の年齢構成と死亡率を用い、移動は含まず、上限は耕地1ヘクタールあたり36.2人（2023年のエジプトの値）です。計算：AINU.Systems。",
    "두 경우 모두 2024년의 연령 구조와 사망률을 적용하고 이주는 제외하며, 상한은 경작지 1헥타르당 36.2명(2023년 이집트 수준)입니다. 계산: AINU.Systems.",
    "Molemmissa: vuoden 2024 ikärakenne ja kuolleisuus, ilman muuttoliikettä, ja katto 36,2 henkeä peltohehtaaria kohden, Egyptin taso vuonna 2023. Laskelma: AINU.Systems.",
]
_COMPARA = ["Comparar as duas", "Comparing both", "Comparar ambas", "Comparer les deux", "Confrontare i due", "在同一年比较", "同じ年で両者", "같은 해에 두 값", "Kummankin vertaaminen"]

# exemplo de um só país, fora (autor, 29/12/2026: "uma lógica única e funcional a todos os países")
_EXEMPLO = [" — caso do Brasil", " — Brazil's case", " — caso de Brasil", " — cas du Brésil", " — caso del Brasile", "——巴西即是如此", " — ブラジルの例", " — 브라질 사례", " — Brasilian tapaus"]


def caption(l: str) -> str:
    """'Como calculamos': a abertura e a frase sobre comparar no mesmo ano são as já publicadas; mudam as definições e o cálculo."""
    k = IDIOMAS.index(l); o = t("caption_arrow_narayama", l); a = o.index(_COMPARA[k]); d = "：" if l in ("zh", "ja") else ": "
    c = o[a:o.index("**", a)].strip(); assert c.count(_EXEMPLO[k]) == 1, l; c = c.replace(_EXEMPLO[k], "")
    return o[: o.index("**P_tend")] + f"\n\n**P_tendência**{d}{P_TEND[k]}\n\n**P_eq**{d}{P_EQ[k]}\n\n{AMBOS[k]} {c}"


def glossario(l: str) -> str:
    k = IDIOMAS.index(l); novo = {"P_tendência": P_TEND, "P_eq": P_EQ, "P_2.1 / P_conv": P_21}; linhas = []; usados = set()
    for e in GLOSSARIO:
        if e.get("resumido"):
            pt = glossario_termo(e, "pt"); usados |= {pt} & set(novo)
            linhas.append(f"**{glossario_termo(e, l)}** — {novo[pt][k] if pt in novo else glossario_descricao(e, l)}")
    assert usados == set(novo), usados
    return "\n\n".join(linhas)


for _n in ("COL_TEND", "PAR", "CEN_SUB", "RITMO", "EGITO", "RESUMO", "P_TEND", "P_EQ", "P_21", "AMBOS", "_COMPARA"): assert len(globals()[_n]) == 9, _n
