"""Textos da tendência mantida e da volta a 2,1 (regra do autor, 29/12/2026) nos 9 idiomas, comuns ao narayama.live e ao ainu.systems."""
IDIOMAS = ["pt", "en", "es", "fr", "it", "zh", "ja", "ko", "fi"]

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
    from src.i18n import t  # src.i18n importa este módulo

    k = IDIOMAS.index(l); o = t("caption_arrow_narayama", l); a = o.index(_COMPARA[k]); d = "：" if l in ("zh", "ja") else ": "
    c = o[a:o.index("**", a)].strip(); assert c.count(_EXEMPLO[k]) == 1, l; c = c.replace(_EXEMPLO[k], "")
    return o[: o.index("**P_tend")] + f"\n\n**P_tendência**{d}{P_TEND[k]}\n\n**P_eq**{d}{P_EQ[k]}\n\n{AMBOS[k]} {c}"


# --- páginas do aplicativo ainu.systems (por chave e idioma); {r} e {e} são preenchidos abaixo com RITMO e EGITO
CONGO = [
    "A República Democrática do Congo segue {e}.",
    "The Democratic Republic of the Congo follows {e}.",
    "La República Democrática del Congo sigue {e}.",
    "La République démocratique du Congo suit {e}.",
    "La Repubblica Democratica del Congo segue {e}.",
    "刚果民主共和国沿用{e}。",
    "コンゴ民主共和国は{e}に従います。",
    "콩고민주공화국은 {e}을 따릅니다.",
    "Kongon demokraattinen tasavalta seuraa {e}.",
]
CONDICAO: dict[str, dict[str, str]] = {
    "intro_fim": {
        "pt": "A única alavanca é a TFT; idades e mortalidade de 2024, sem migração. A página compara, nos ciclos de 25 anos (2024, 2049, 2074, 2099), a Tendência mantida, em que a TFT segue {r}, com a Meta, a volta a 2,1 em 25 anos a partir do ano em que o N\\* do país cai abaixo de 0,71.",
        "en": "The only lever is fertility; 2024 ages and mortality, no migration. At 25-year cycles (2024, 2049, 2074, 2099), the page compares the sustained Trend, in which fertility follows {r}, with the Target, the return to 2.1 within 25 years starting in the year the country's N\\* falls below 0.71.",
        "es": "La única palanca es la TFR; edades y mortalidad de 2024, sin migración. En ciclos de 25 años (2024, 2049, 2074, 2099), la página compara la Tendencia mantenida, en la que la TFR sigue {r}, con la Meta, la vuelta a 2,1 en 25 años a partir del año en que el N\\* del país cae por debajo de 0,71.",
        "fr": "Le seul levier est la TFR ; âges et mortalité de 2024, sans migration. Sur des cycles de 25 ans (2024, 2049, 2074, 2099), la page compare la Tendance maintenue, où la TFR suit {r}, à la Cible, le retour à 2,1 en 25 ans à partir de l'année où le N\\* du pays passe sous 0,71.",
        "it": "L'unica leva è la TFR; età e mortalità del 2024, senza migrazione. Su cicli di 25 anni (2024, 2049, 2074, 2099), la pagina confronta la Tendenza mantenuta, in cui la TFR segue {r}, con l'Obiettivo, il ritorno a 2,1 in 25 anni a partire dall'anno in cui l'N\\* del paese scende sotto 0,71.",
        "zh": "唯一的变量是 TFR；采用2024年的年龄结构和死亡率，不计迁移。本页以25年为一个周期（2024、2049、2074、2099），比较趋势延续（TFR沿{r}变化）与目标情景（自该国 N\\* 降至0.71以下之年起，在25年内恢复到2.1）。",
        "ja": "唯一の変数は TFR で、2024年の年齢構成と死亡率を用い、移動は含みません。このページでは、25年周期（2024、2049、2074、2099）で、趨勢が続いた場合（TFR が{r}に従う）と、目標シナリオ（その国の N\\* が0.71を下回る年から25年で2.1に戻る）を比較します。",
        "ko": "유일한 변수는 TFR이며, 2024년의 연령 구조와 사망률을 적용하고 이주는 제외합니다. 이 페이지는 25년 주기(2024, 2049, 2074, 2099)로 추세 지속(TFR이 {r}을 따름)과 목표 시나리오(해당 국가의 N\\*가 0.71 아래로 떨어지는 해부터 25년 안에 2.1로 복귀)를 비교합니다.",
        "fi": "Ainoa vipu on TFR; vuoden 2024 ikärakenne ja kuolleisuus, ilman muuttoliikettä. Sivu vertaa 25 vuoden sykleissä (2024, 2049, 2074, 2099) jatkuvaa Trendiä, jossa TFR seuraa {r}, Tavoitteeseen eli paluuseen 2,1:een 25 vuodessa alkaen vuodesta, jona maan N\\* laskee alle 0,71:n.",
    },
    "cm_mig_nota": {
        "pt": "Tendência mantida e volta à meta, sem migração nos dois casos. Cenário condicional, não previsão.",
        "en": "Sustained trend and return to the target, with no migration in either case. A conditional scenario, not a forecast.",
        "es": "Tendencia mantenida y vuelta a la meta, sin migración en ambos casos. Escenario condicional, no previsión.",
        "fr": "Tendance maintenue et retour à la cible, sans migration dans les deux cas. Scénario conditionnel, non une prévision.",
        "it": "Tendenza mantenuta e ritorno all'obiettivo, senza migrazione in entrambi i casi. Scenario condizionale, non una previsione.",
        "zh": "趋势延续与恢复到目标，两种情形均不计迁移。属条件情景，并非预测。",
        "ja": "趨勢が続いた場合と目標への回復で、いずれも移動は含みません。条件付きのシナリオであり、予測ではありません。",
        "ko": "추세 지속과 목표로의 회복이며, 두 경우 모두 이주는 제외합니다. 조건부 시나리오이며 예측이 아닙니다.",
        "fi": "Jatkuva trendi ja paluu tavoitteeseen, kummassakaan ei muuttoliikettä. Ehdollinen skenaario, ei ennuste.",
    },
    "cm_mig_contagem": {
        "pt": "Com a tendência mantida, o N\\* cai entre 2024 e 2074 em {cai} de {total} países. Abaixo de 0,90: {a24} países em 2024 e {a74} em 2074.",
        "en": "On the sustained trend, N\\* falls between 2024 and 2074 in {cai} of {total} countries. Below 0.90: {a24} countries in 2024 and {a74} in 2074.",
        "es": "Con la tendencia mantenida, el N\\* cae entre 2024 y 2074 en {cai} de {total} países. Por debajo de 0,90: {a24} países en 2024 y {a74} en 2074.",
        "fr": "Avec la tendance maintenue, le N\\* baisse entre 2024 et 2074 dans {cai} pays sur {total}. Sous 0,90 : {a24} pays en 2024 et {a74} en 2074.",
        "it": "Con la tendenza mantenuta, l'N\\* cala tra il 2024 e il 2074 in {cai} paesi su {total}. Sotto 0,90: {a24} paesi nel 2024 e {a74} nel 2074.",
        "zh": "在趋势延续下，2024至2074年间N\\*在{total}个国家中的{cai}个下降。低于0.90：2024年{a24}个国家，2074年{a74}个。",
        "ja": "趨勢が続いた場合、2024年から2074年にかけてN\\*は{total}か国中{cai}か国で低下します。0.90未満：2024年は{a24}か国、2074年は{a74}か国。",
        "ko": "추세가 이어지면 2024~2074년 사이에 N\\*는 {total}개국 중 {cai}개국에서 하락합니다. 0.90 미만: 2024년 {a24}개국, 2074년 {a74}개국.",
        "fi": "Jatkuvalla trendillä N\\* laskee vuosina 2024–2074 {cai} maassa {total} maasta. Alle 0,90: {a24} maata vuonna 2024 ja {a74} vuonna 2074.",
    },
    "cm_fonte": {
        "pt": "Fontes: população, mortalidade e TFT até 2024, UN World Population Prospects 2024; motor `src/tendencia.py`; hipótese H8 do plano do Paper 3.",
        "en": "Sources: population, mortality and fertility up to 2024, UN World Population Prospects 2024; engine `src/tendencia.py`; hypothesis H8 of the Paper 3 plan.",
        "es": "Fuentes: población, mortalidad y TFR hasta 2024, UN World Population Prospects 2024; motor `src/tendencia.py`; hipótesis H8 del plan del Paper 3.",
        "fr": "Sources : population, mortalité et TFR jusqu'en 2024, UN World Population Prospects 2024 ; moteur `src/tendencia.py` ; hypothèse H8 du plan du Paper 3.",
        "it": "Fonti: popolazione, mortalità e TFR fino al 2024, UN World Population Prospects 2024; motore `src/tendencia.py`; ipotesi H8 del piano del Paper 3.",
        "zh": "来源：截至2024年的人口、死亡率和TFR，UN World Population Prospects 2024；引擎 `src/tendencia.py`；Paper 3 计划中的假设 H8。",
        "ja": "出典：2024年までの人口・死亡率・TFR、UN World Population Prospects 2024。エンジン `src/tendencia.py`。Paper 3 計画の仮説 H8。",
        "ko": "출처: 2024년까지의 인구·사망률·TFR, UN World Population Prospects 2024; 엔진 `src/tendencia.py`; Paper 3 계획의 가설 H8.",
        "fi": "Lähteet: väestö, kuolleisuus ja TFR vuoteen 2024, UN World Population Prospects 2024; moottori `src/tendencia.py`; Paper 3 -suunnitelman hypoteesi H8.",
    },
}
SIMULACAO: dict[str, dict[str, str]] = {
    "sim_intro": {
        "pt": "Escolha um país e uma meta de fecundidade (TFR). O modelo projeta a população por idade e sexo em **dois ciclos geracionais** (2024 → 2049 → 2074) e compara a tendência mantida, em que a TFR segue {r}, com o cenário: a partir do ano em que o N\\* do país cai abaixo de 0,71, a TFR converge linearmente à meta em 25 anos e permanece. **Só a TFR muda.** Idades e mortalidade de 2024, sem migração.",
        "en": "Pick a country and a fertility (TFR) target. The model projects population by age and sex over **two generational cycles** (2024 → 2049 → 2074) and compares the sustained trend, in which TFR follows {r}, with the scenario: starting in the year the country's N\\* falls below 0.71, TFR converges linearly to the target in 25 years and stays there. **Only TFR changes.** 2024 ages and mortality, no migration.",
        "es": "Elija un país y una meta de fecundidad (TFR). El modelo proyecta la población por edad y sexo en **dos ciclos generacionales** (2024 → 2049 → 2074) y compara la tendencia mantenida, en la que la TFR sigue {r}, con el escenario: a partir del año en que el N\\* del país cae por debajo de 0,71, la TFR converge linealmente a la meta en 25 años y permanece. **Solo cambia la TFR.** Edades y mortalidad de 2024, sin migración.",
        "fr": "Choisissez un pays et un objectif de fécondité (TFR). Le modèle projette la population par âge et par sexe sur **deux cycles générationnels** (2024 → 2049 → 2074) et compare la tendance maintenue, où la TFR suit {r}, au scénario : à partir de l'année où le N\\* du pays passe sous 0,71, la TFR converge linéairement vers l'objectif en 25 ans et s'y maintient. **Seule la TFR change.** Âges et mortalité de 2024, sans migration.",
        "it": "Scegli un paese e un obiettivo di fecondità (TFR). Il modello proietta la popolazione per età e sesso su **due cicli generazionali** (2024 → 2049 → 2074) e confronta la tendenza mantenuta, in cui la TFR segue {r}, con lo scenario: a partire dall'anno in cui l'N\\* del paese scende sotto 0,71, la TFR converge linearmente verso l'obiettivo in 25 anni e vi rimane. **Cambia solo la TFR.** Età e mortalità del 2024, senza migrazione.",
        "zh": "选择国家和生育率（TFR）目标。模型按年龄和性别推算**两个世代周期**（2024 → 2049 → 2074）的人口，并比较趋势延续（TFR沿{r}变化）与情景：自该国N\\*降至0.71以下之年起，TFR在25年内线性收敛到目标并保持。**只有TFR发生变化。**采用2024年的年龄结构和死亡率，不计迁移。",
        "ja": "国と出生率（TFR）の目標を選んでください。モデルは年齢・性別の人口を**2つの世代サイクル**（2024 → 2049 → 2074）にわたって推計し、趨勢が続いた場合（TFRが{r}に従う）とシナリオを比較します。シナリオでは、その国のN\\*が0.71を下回る年から、TFRが25年かけて目標値へ直線的に収束し、維持されます。**変わるのはTFRだけです。**2024年の年齢構成と死亡率を用い、移動は含みません。",
        "ko": "국가와 출산율(TFR) 목표를 선택하세요. 모델은 연령·성별 인구를 **두 세대 주기**(2024 → 2049 → 2074)에 걸쳐 추정하고, 추세 지속(TFR이 {r}을 따름)과 시나리오를 비교합니다. 시나리오에서는 해당 국가의 N\\*가 0.71 아래로 떨어지는 해부터 TFR이 25년 동안 목표치로 선형 수렴한 뒤 유지됩니다. **바뀌는 것은 TFR뿐입니다.** 2024년의 연령 구조와 사망률을 적용하고 이주는 제외합니다.",
        "fi": "Valitse maa ja hedelmällisyyden (TFR) tavoite. Malli laskee väestön iän ja sukupuolen mukaan **kahden sukupolvisyklin** ajan (2024 → 2049 → 2074) ja vertaa jatkuvaa trendiä, jossa TFR seuraa {r}, skenaarioon: alkaen vuodesta, jona maan N\\* laskee alle 0,71:n, TFR lähestyy tavoitetta lineaarisesti 25 vuodessa ja pysyy siinä. **Vain TFR muuttuu.** Vuoden 2024 ikärakenne ja kuolleisuus, ilman muuttoliikettä.",
    },
    "sim_metodo": {
        "pt": "**Método.** Projeção por componentes de coorte (idade simples × sexo), passo anual, a partir da população de 2024. A sobrevivência usa a mortalidade de 2024 e não há migração. Os nascimentos vêm da fecundidade por idade de 2024, escalada para a TFR de cada ano e calibrada ao total oficial de 2024. A população tem teto de 36,2 pessoas por hectare de terra arável, o do Egito em 2023. O N\\* usa a mesma cadeia do projeto (NGII_Obs → N_Base → N\\* = √N_Base), com os cortes etários da composição de perfis.\n\n**Validação** (`docs/validacao_projecao.md`): o N\\* de 2024 recalculado pelo motor difere do índice de produção em no máximo {v3}; a calibração dos nascimentos fica em até {v1} do total oficial nos 30 países. A tendência e a volta são as mesmas da home do narayama.live (`test_tendencia.py`).\n\n**Limites.** (1) Só a TFR varia: sem choque de mortalidade, sem migração. (2) O N\\* é o valor observado (N\\*_Obs), sem ajustes de falseabilidade. (3) Os perfis (A–E) são definidos por faixas de TFR; aqui a composição fica fixa mesmo quando a TFR muda muito. (4) É um cenário condicional, não uma previsão. (5) A TFR é medida de período; não modelamos efeito de calendário (adiamento/recuperação de nascimentos).",
        "en": "**Method.** Cohort-component projection (single age × sex), annual step, from the 2024 population. Survival uses 2024 mortality and there is no migration. Births use 2024 age-specific fertility, scaled to each year's TFR and calibrated to the official 2024 total. Population has a ceiling of 36.2 people per hectare of arable land, Egypt's figure in 2023. N\\* uses the project's own chain (NGII_Obs → N_Base → N\\* = √N_Base), with age cuts from the profile mix.\n\n**Validation** (`docs/validacao_projecao.md`): the model's 2024 N\\* differs from the production index by at most {v3}; birth calibration stays within {v1} of the official total across 30 countries. The trend and the return are the same as on the narayama.live home page (`test_tendencia.py`).\n\n**Limits.** (1) Only TFR varies: no mortality shock, no migration. (2) N\\* is the observed value (N\\*_Obs), with no falsifiability adjustments. (3) Profiles (A–E) are defined by TFR ranges; here the mix stays fixed even when TFR changes a lot. (4) A conditional scenario, not a forecast. (5) TFR is a period measure; tempo effects (birth postponement/recuperation) are not modeled.",
        "es": "**Método.** Proyección por componentes de cohorte (edad simple × sexo), paso anual, desde la población de 2024. La supervivencia usa la mortalidad de 2024 y no hay migración. Los nacimientos usan la fecundidad por edad de 2024, escalada a la TFR de cada año y calibrada al total oficial de 2024. La población tiene un techo de 36,2 personas por hectárea de tierra cultivable, el de Egipto en 2023. N\\* usa la misma cadena del proyecto (NGII_Obs → N_Base → N\\* = √N_Base), con los cortes de edad de la mezcla de perfiles.\n\n**Validación** (`docs/validacao_projecao.md`): el N\\* de 2024 recalculado por el motor difiere del índice de producción en como máximo {v3}; la calibración de nacimientos queda dentro de {v1} del total oficial en 30 países. La tendencia y la vuelta son las mismas de la portada de narayama.live (`test_tendencia.py`).\n\n**Límites.** (1) Solo varía la TFR: sin choque de mortalidad ni migración. (2) El N\\* es el valor observado (N\\*_Obs), sin ajustes de falsabilidad. (3) Los perfiles (A–E) se definen por rangos de TFR; aquí la mezcla queda fija aunque la TFR cambie mucho. (4) Es un escenario condicional, no un pronóstico. (5) La TFR es una medida de período; no se modelan efectos de calendario.",
        "fr": "**Méthode.** Projection par composantes de cohorte (âge simple × sexe), pas annuel, à partir de la population de 2024. La survie utilise la mortalité de 2024 et il n'y a pas de migration. Les naissances utilisent la fécondité par âge de 2024, mise à l'échelle de la TFR de chaque année et calibrée sur le total officiel de 2024. La population a un plafond de 36,2 personnes par hectare de terre arable, celui de l'Égypte en 2023. N\\* suit la chaîne du projet (NGII_Obs → N_Base → N\\* = √N_Base), avec les seuils d'âge du mélange de profils.\n\n**Validation** (`docs/validacao_projecao.md`) : le N\\* de 2024 recalculé par le moteur diffère de l'indice de production de {v3} au plus ; la calibration des naissances reste à moins de {v1} du total officiel dans 30 pays. La tendance et le retour sont ceux de la page d'accueil de narayama.live (`test_tendencia.py`).\n\n**Limites.** (1) Seule la TFR varie : pas de choc de mortalité ni de migration. (2) Le N\\* est la valeur observée (N\\*_Obs), sans ajustements de falsifiabilité. (3) Les profils (A–E) sont définis par des plages de TFR ; ici le mélange reste fixe même quand la TFR change beaucoup. (4) Scénario conditionnel, pas une prévision. (5) La TFR est une mesure de période ; les effets de calendrier ne sont pas modélisés.",
        "it": "**Metodo.** Proiezione per componenti di coorte (età singola × sesso), passo annuale, dalla popolazione del 2024. La sopravvivenza usa la mortalità del 2024 e non c'è migrazione. Le nascite usano la fecondità per età del 2024, scalata alla TFR di ogni anno e calibrata sul totale ufficiale del 2024. La popolazione ha un tetto di 36,2 persone per ettaro di terra arabile, quello dell'Egitto nel 2023. N\\* usa la catena del progetto (NGII_Obs → N_Base → N\\* = √N_Base), con i limiti d'età del mix di profili.\n\n**Validazione** (`docs/validacao_projecao.md`): l'N\\* del 2024 ricalcolato dal motore differisce dall'indice di produzione al massimo di {v3}; la calibrazione delle nascite resta entro {v1} del totale ufficiale in 30 paesi. La tendenza e il ritorno sono gli stessi della home di narayama.live (`test_tendencia.py`).\n\n**Limiti.** (1) Varia solo la TFR: nessuno shock di mortalità né migrazione. (2) L'N\\* è il valore osservato (N\\*_Obs), senza aggiustamenti di falsificabilità. (3) I profili (A–E) sono definiti da fasce di TFR; qui il mix resta fisso anche quando la TFR cambia molto. (4) Scenario condizionale, non una previsione. (5) La TFR è una misura di periodo; gli effetti di calendario non sono modellati.",
        "zh": "**方法。**自2024年人口起，按年龄（单岁）×性别的队列要素法逐年推算。生存采用2024年死亡率，不计迁移。出生数采用2024年的分年龄生育率，按各年TFR缩放并校准到2024年官方总数。人口上限为每公顷耕地36.2人（埃及2023年的水平）。N\\*沿用项目的同一计算链（NGII_Obs → N_Base → N\\* = √N_Base），年龄分界来自类型构成。\n\n**验证**（`docs/validacao_projecao.md`）：模型重算的2024年N\\*与生产指数最多相差{v3}；出生数校准在30个国家中不超过官方总数的{v1}。趋势与恢复情景与narayama.live首页相同（`test_tendencia.py`）。\n\n**局限。**(1)只有TFR变化：没有死亡率冲击，也不计迁移。(2)N\\*为观测值（N\\*_Obs），未应用可证伪性调整。(3)类型（A–E）由TFR区间定义；此处即使TFR大幅变化，构成也保持固定。(4)这是条件情景，不是预测。(5)TFR是时期指标，未模拟时序效应。",
        "ja": "**方法。** 2024年の人口を起点とする、年齢（1歳階級）×性別のコーホート要因法による年次推計です。生存には2024年の死亡率を用い、移動は含みません。出生は2024年の年齢別出生率を各年のTFRに合わせて拡縮し、2024年の公式総数に較正します。人口の上限は耕地1ヘクタールあたり36.2人（2023年のエジプトの値）です。N\\*はプロジェクトと同じ計算連鎖（NGII_Obs → N_Base → N\\* = √N_Base）を使い、年齢区分はプロファイル構成から決まります。\n\n**検証**（`docs/validacao_projecao.md`）：モデルで再計算した2024年のN\\*は本番指数と最大でも{v3}の差、出生の較正は30か国で公式総数の{v1}以内です。趨勢と回復はnarayama.liveのホームと同じものです（`test_tendencia.py`）。\n\n**限界。** (1) 変わるのはTFRだけで、死亡率ショックも移動もありません。(2) N\\*は観測値（N\\*_Obs）で、反証可能性の調整は適用していません。(3) プロファイル（A–E）はTFRの範囲で定義されますが、ここではTFRが大きく変わっても構成は固定です。(4) 条件付きシナリオであり、予測ではありません。(5) TFRは期間指標で、タイミング効果はモデル化していません。",
        "ko": "**방법.** 2024년 인구에서 출발하는 연령(단일 연령) × 성별 코호트 요인법, 연 단위 추계입니다. 생존은 2024년 사망률을 사용하며 이주는 없습니다. 출생은 2024년 연령별 출산율을 각 연도의 TFR에 맞게 조정하고 2024년 공식 총계에 보정해 계산합니다. 인구 상한은 경작지 1헥타르당 36.2명(2023년 이집트 수준)입니다. N\\*는 프로젝트의 동일한 계산 사슬(NGII_Obs → N_Base → N\\* = √N_Base)을 사용하며, 연령 구분은 프로필 구성에서 나옵니다.\n\n**검증**(`docs/validacao_projecao.md`): 모델로 다시 계산한 2024년 N\\*는 운영 지수와 최대 {v3} 차이이고, 출생 보정은 30개국에서 공식 총계의 {v1} 이내입니다. 추세와 회복은 narayama.live 홈과 같습니다(`test_tendencia.py`).\n\n**한계.** (1) TFR만 변합니다: 사망률 충격도 이주도 없습니다. (2) N\\*은 관측값(N\\*_Obs)이며 반증가능성 조정을 적용하지 않습니다. (3) 프로필(A–E)은 TFR 구간으로 정의되지만 여기서는 TFR이 크게 변해도 구성이 고정됩니다. (4) 조건부 시나리오이며 예측이 아닙니다. (5) TFR은 기간 지표이며 시기(타이밍) 효과는 모델링하지 않습니다.",
        "fi": "**Menetelmä.** Kohortti-komponenttilaskelma (yksittäinen ikä × sukupuoli), vuosittainen askel, lähtökohtana vuoden 2024 väestö. Eloonjääminen käyttää vuoden 2024 kuolleisuutta, eikä muuttoliikettä ole. Syntyneet lasketaan vuoden 2024 ikäkohtaisesta hedelmällisyydestä, skaalattuna kunkin vuoden TFR:ään ja kalibroituna vuoden 2024 viralliseen kokonaislukuun. Väestön katto on 36,2 henkeä peltohehtaaria kohden, Egyptin taso vuonna 2023. N\\* käyttää projektin omaa laskentaketjua (NGII_Obs → N_Base → N\\* = √N_Base), ikärajat tulevat profiiliyhdistelmästä.\n\n**Validointi** (`docs/validacao_projecao.md`): mallilla uudelleenlaskettu vuoden 2024 N\\* eroaa tuotantoindeksistä enintään {v3}; syntyneiden kalibrointi pysyy {v1} sisällä viralliseen kokonaislukuun nähden 30 maassa. Trendi ja paluu ovat samat kuin narayama.liven etusivulla (`test_tendencia.py`).\n\n**Rajoitukset.** (1) Vain TFR vaihtelee: ei kuolleisuusshokkia eikä muuttoliikettä. (2) N\\* on havaittu arvo (N\\*_Obs), ilman falsifioitavuusoikaisuja. (3) Profiilit (A–E) määritellään TFR-rajoilla; tässä yhdistelmä pysyy kiinteänä, vaikka TFR muuttuisi paljon. (4) Ehdollinen skenaario, ei ennuste. (5) TFR on jaksomitta; ajoitusvaikutuksia ei mallinneta.",
    },
}
for _k, _l in enumerate(IDIOMAS):
    CONDICAO["cm_tendencia"] = {**CONDICAO.get("cm_tendencia", {}), _l: COL_TEND[_k]}
    SIMULACAO["sim_base"] = {**SIMULACAO.get("sim_base", {}), _l: COL_TEND[_k]}
    CONDICAO["intro_fim"][_l] = CONDICAO["intro_fim"][_l].replace("{r}", RITMO[_k]) + ("" if _l in ("zh", "ja") else " ") + CONGO[_k].replace("{e}", EGITO[_k])
    SIMULACAO["sim_intro"][_l] = SIMULACAO["sim_intro"][_l].replace("{r}", RITMO[_k])
