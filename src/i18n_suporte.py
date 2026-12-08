"""
Textos da seção "Razão de suporte econômica" da página Condição média (2026-12-08).

PT é o texto-fonte; as demais línguas são tradução por IA, sem revisão nativa. Cálculo em src/condicao_media.razao_suporte.
"""

SUPORTE: dict[str, dict[str, str]] = {
    "cm_sr_titulo": {
        "pt": "Razão de suporte econômica (perfis NTA)",
        "en": "Economic support ratio (NTA profiles)",
        "es": "Razón de apoyo económico (perfiles NTA)",
        "fr": "Ratio de soutien économique (profils NTA)",
        "it": "Rapporto di sostegno economico (profili NTA)",
        "ko": "경제적 지지비(support ratio, NTA 연령 프로파일)",
        "ja": "経済的サポート比率（NTAの年齢プロファイル）",
        "zh": "经济支持比（NTA年龄剖面）",
        "fi": "Taloudellinen tukisuhde (NTA-profiilit)",
    },
    "cm_sr_texto": {
        "pt": "Renda do trabalho total dividida pelo consumo total, com cada idade pesada pela população do ano: Σ YL(a)·P(a) ÷ Σ C(a)·P(a) (Lee e Mason, 2010). O perfil por idade fica constante; só a estrutura etária muda. Um valor mais alto significa mais renda do trabalho para cada unidade consumida. O nível depende do perfil de cada país: compare cada país com ele mesmo, entre anos e cenários.",
        "en": "Total labour income divided by total consumption, with each age weighted by that year's population: Σ YL(a)·P(a) ÷ Σ C(a)·P(a) (Lee and Mason, 2010). The age profile is held constant; only the age structure changes. A higher value means more labour income for each unit consumed. The level depends on each country's profile: compare each country with itself, across years and scenarios.",
        "es": "Ingreso laboral total dividido por el consumo total, con cada edad ponderada por la población del año: Σ YL(a)·P(a) ÷ Σ C(a)·P(a) (Lee y Mason, 2010). El perfil por edad se mantiene constante; solo cambia la estructura etaria. Un valor más alto significa más ingreso laboral por cada unidad consumida. El nivel depende del perfil de cada país: compare cada país consigo mismo, entre años y escenarios.",
        "fr": "Revenu du travail total divisé par la consommation totale, chaque âge étant pondéré par la population de l'année : Σ YL(a)·P(a) ÷ Σ C(a)·P(a) (Lee et Mason, 2010). Le profil par âge reste constant ; seule la structure par âge change. Une valeur plus élevée signifie plus de revenu du travail pour chaque unité consommée. Le niveau dépend du profil de chaque pays : comparez chaque pays avec lui-même, entre années et scénarios.",
        "it": "Reddito da lavoro totale diviso per il consumo totale, con ogni età pesata per la popolazione dell'anno: Σ YL(a)·P(a) ÷ Σ C(a)·P(a) (Lee e Mason, 2010). Il profilo per età resta costante; cambia solo la struttura per età. Un valore più alto significa più reddito da lavoro per ogni unità consumata. Il livello dipende dal profilo di ciascun paese: si confronti ogni paese con se stesso, tra anni e scenari.",
        "ko": "총노동소득을 총소비로 나눈 값으로, 각 연령을 해당 연도의 인구로 가중합니다: Σ YL(a)·P(a) ÷ Σ C(a)·P(a) (Lee와 Mason, 2010). 연령 프로파일은 고정하고 연령 구조만 변합니다. 값이 높을수록 소비 1단위당 노동소득이 많다는 뜻입니다. 수준은 각국의 프로파일에 따라 다르므로, 같은 나라 안에서 연도와 시나리오를 비교하세요.",
        "ja": "総労働所得を総消費で割った値で、各年齢はその年の人口で重み付けします：Σ YL(a)·P(a) ÷ Σ C(a)·P(a)（Lee and Mason, 2010）。年齢プロファイルは固定し、変わるのは年齢構造だけです。値が高いほど、消費1単位あたりの労働所得が多いことを意味します。水準は各国のプロファイルに左右されるため、同じ国の中で年やシナリオを比べてください。",
        "zh": "劳动收入总额除以消费总额，各年龄按当年人口加权：Σ YL(a)·P(a) ÷ Σ C(a)·P(a)（Lee 和 Mason，2010）。年龄剖面保持不变，只有年龄结构变化。数值越高，表示每单位消费对应的劳动收入越多。水平取决于各国自身的剖面：请将每个国家与其自身在不同年份和情景之间比较。",
        "fi": "Työtulot yhteensä jaettuna kulutuksella yhteensä, kun kutakin ikää painotetaan vuoden väestöllä: Σ YL(a)·P(a) ÷ Σ C(a)·P(a) (Lee ja Mason, 2010). Ikäprofiili pidetään vakiona; vain ikärakenne muuttuu. Suurempi arvo tarkoittaa enemmän työtuloa jokaista kulutettua yksikköä kohti. Taso riippuu kunkin maan profiilista: vertaa maata itseensä eri vuosien ja skenaarioiden välillä.",
    },
    "cm_sr_contagem": {
        "pt": "Dos **{total}** países com perfil NTA: em 2050 a Meta fica abaixo da Tendência em **{antes}**; em 2099 fica acima em **{depois}**; e, mesmo na Meta, o valor de 2099 fica abaixo do de 2024 em **{hoje}**.",
        "en": "Of the **{total}** countries with an NTA profile: in 2050 the Target is below the Trend in **{antes}**; in 2099 it is above in **{depois}**; and, even under the Target, the 2099 value is below the 2024 one in **{hoje}**.",
        "es": "De los **{total}** países con perfil NTA: en 2050 la Meta queda por debajo de la Tendencia en **{antes}**; en 2099 queda por encima en **{depois}**; y, aun con la Meta, el valor de 2099 queda por debajo del de 2024 en **{hoje}**.",
        "fr": "Sur les **{total}** pays disposant d'un profil NTA : en 2050, la Cible est sous la Tendance dans **{antes}** ; en 2099, elle est au-dessus dans **{depois}** ; et, même avec la Cible, la valeur de 2099 reste inférieure à celle de 2024 dans **{hoje}**.",
        "it": "Dei **{total}** paesi con profilo NTA: nel 2050 l'Obiettivo è sotto la Tendenza in **{antes}**; nel 2099 è sopra in **{depois}**; e, anche con l'Obiettivo, il valore del 2099 resta sotto quello del 2024 in **{hoje}**.",
        "ko": "NTA 프로파일이 있는 **{total}**개국 중: 2050년에 목표 시나리오가 추세보다 낮은 나라는 **{antes}**개국, 2099년에 높은 나라는 **{depois}**개국이며, 목표 시나리오에서도 2099년 값이 2024년보다 낮은 나라는 **{hoje}**개국입니다.",
        "ja": "NTAプロファイルのある**{total}**か国のうち、2050年に目標がトレンドを下回るのは**{antes}**か国、2099年に上回るのは**{depois}**か国で、目標の場合でも2099年の値が2024年を下回るのは**{hoje}**か国です。",
        "zh": "在有NTA剖面的**{total}**个国家中：2050年目标情景低于趋势情景的有**{antes}**个；2099年高于趋势情景的有**{depois}**个；即使在目标情景下，2099年数值仍低于2024年的有**{hoje}**个。",
        "fi": "**{total}** maasta, joilla on NTA-profiili: vuonna 2050 Tavoite jää Trendin alle **{antes}** maassa; vuonna 2099 se on Trendin yläpuolella **{depois}** maassa; ja Tavoitteenkin mukaan vuoden 2099 arvo jää vuoden 2024 arvon alle **{hoje}** maassa.",
    },
    "cm_sr_ler": {
        "pt": "Na Meta, primeiro entram mais crianças, que consomem e ainda não têm renda do trabalho; o ganho só aparece quando elas chegam às idades de trabalho. Onde a TFT de hoje já está no alvo ou acima dele, a Meta significa menos nascimentos e os sinais se invertem.",
        "en": "Under the Target, more children arrive first: they consume and do not yet earn labour income; the gain appears only when they reach working ages. Where today's fertility is already at or above the target, the Target means fewer births and the signs are reversed.",
        "es": "Con la Meta, primero llegan más niños, que consumen y todavía no tienen ingreso laboral; la ganancia solo aparece cuando llegan a las edades de trabajo. Donde la TGF de hoy ya está en el objetivo o por encima, la Meta significa menos nacimientos y los signos se invierten.",
        "fr": "Avec la Cible, il y a d'abord plus d'enfants, qui consomment et n'ont pas encore de revenu du travail ; le gain n'apparaît que lorsqu'ils atteignent les âges actifs. Là où la fécondité d'aujourd'hui est déjà à la cible ou au-dessus, la Cible signifie moins de naissances et les signes s'inversent.",
        "it": "Con l'Obiettivo arrivano prima più bambini, che consumano e non hanno ancora reddito da lavoro; il guadagno compare solo quando raggiungono le età lavorative. Dove la fecondità di oggi è già pari o superiore al valore-obiettivo, l'Obiettivo significa meno nascite e i segni si invertono.",
        "ko": "목표 시나리오에서는 먼저 아이가 늘어납니다. 이들은 소비하지만 아직 노동소득이 없으며, 이득은 이들이 일하는 연령에 도달해야 나타납니다. 현재 합계출산율이 이미 목표 이상인 나라에서는 목표가 출생 감소를 뜻하므로 부호가 반대가 됩니다.",
        "ja": "目標の場合、まず子どもが増えます。子どもは消費しますが、まだ労働所得はありません。利益が現れるのは、その子どもたちが働く年齢になってからです。現在の出生率がすでに目標以上の国では、目標は出生の減少を意味するため、符号が逆になります。",
        "zh": "在目标情景下，首先增加的是儿童：他们消费，但尚无劳动收入；收益要到他们进入劳动年龄时才出现。在当前总和生育率已达到或高于目标的国家，目标意味着出生减少，符号相反。",
        "fi": "Tavoitteen mukaan ensin tulee lisää lapsia, jotka kuluttavat eivätkä vielä saa työtuloa; hyöty näkyy vasta, kun he tulevat työikään. Maissa, joissa nykyinen hedelmällisyys on jo tavoitteen tasolla tai sen yli, Tavoite merkitsee vähemmän syntymiä ja merkit kääntyvät.",
    },
    "cm_sr_fonte": {
        "pt": "Fontes: perfis NTA de consumo (C) e renda do trabalho (YL) do portal ntaccounts.org (Japão: IPSS; Coreia do Sul: KOSIS), de anos diferentes entre os países; população: UN WPP 2024, pelo motor `src/projecao.py`. Com este método, a mudança 2010–2050 fica próxima da publicada por Lee e Mason para Japão, EUA e Índia; na China a queda é maior que a do artigo, porque a WPP 2024 envelhece mais rápido. Não inclui mudanças de produtividade, de participação no trabalho nem dos próprios perfis. Cenário condicional, não previsão.",
        "en": "Sources: NTA consumption (C) and labour income (YL) profiles from ntaccounts.org (Japan: IPSS; South Korea: KOSIS), from different years across countries; population: UN WPP 2024, through the engine `src/projecao.py`. With this method, the 2010–2050 change is close to the one published by Lee and Mason for Japan, the USA and India; for China the fall is larger than in the article, because WPP 2024 ages faster. Changes in productivity, labour participation or the profiles themselves are not included. A conditional scenario, not a forecast.",
        "es": "Fuentes: perfiles NTA de consumo (C) e ingreso laboral (YL) del portal ntaccounts.org (Japón: IPSS; Corea del Sur: KOSIS), de años distintos según el país; población: UN WPP 2024, con el motor `src/projecao.py`. Con este método, el cambio 2010–2050 queda cerca del publicado por Lee y Mason para Japón, EE. UU. e India; en China la caída es mayor que en el artículo, porque la WPP 2024 envejece más rápido. No incluye cambios en la productividad, en la participación laboral ni en los propios perfiles. Escenario condicional, no pronóstico.",
        "fr": "Sources : profils NTA de consommation (C) et de revenu du travail (YL) du portail ntaccounts.org (Japon : IPSS ; Corée du Sud : KOSIS), d'années différentes selon les pays ; population : UN WPP 2024, via le moteur `src/projecao.py`. Avec cette méthode, l'évolution 2010–2050 est proche de celle publiée par Lee et Mason pour le Japon, les États-Unis et l'Inde ; pour la Chine, la baisse est plus forte que dans l'article, car la WPP 2024 vieillit plus vite. Les changements de productivité, de participation au travail ou des profils eux-mêmes ne sont pas inclus. Scénario conditionnel, pas une prévision.",
        "it": "Fonti: profili NTA di consumo (C) e reddito da lavoro (YL) dal portale ntaccounts.org (Giappone: IPSS; Corea del Sud: KOSIS), di anni diversi tra i paesi; popolazione: UN WPP 2024, tramite il motore `src/projecao.py`. Con questo metodo, la variazione 2010–2050 è vicina a quella pubblicata da Lee e Mason per Giappone, USA e India; per la Cina il calo è maggiore che nell'articolo, perché la WPP 2024 invecchia più rapidamente. Non include cambiamenti di produttività, di partecipazione al lavoro né dei profili stessi. Scenario condizionale, non una previsione.",
        "ko": "출처: ntaccounts.org의 NTA 소비(C) 및 노동소득(YL) 프로파일(일본: IPSS, 한국: KOSIS)이며 나라마다 기준 연도가 다릅니다. 인구: UN WPP 2024(엔진 `src/projecao.py`). 이 방법으로 계산한 2010–2050년 변화는 일본, 미국, 인도의 경우 Lee와 Mason의 발표치에 가깝고, 중국은 WPP 2024의 고령화가 더 빨라 논문보다 하락폭이 큽니다. 생산성, 노동참여, 프로파일 자체의 변화는 포함하지 않습니다. 예측이 아닌 조건부 시나리오입니다.",
        "ja": "出典：ntaccounts.orgのNTA消費（C）と労働所得（YL）のプロファイル（日本：IPSS、韓国：KOSIS）。基準年は国により異なります。人口：UN WPP 2024（エンジン `src/projecao.py`）。この方法による2010–2050年の変化は、日本・米国・インドではLee and Masonの公表値に近く、中国ではWPP 2024の高齢化がより速いため、論文より低下幅が大きくなります。生産性、労働参加、プロファイル自体の変化は含みません。予測ではなく条件付きシナリオです。",
        "zh": "来源：ntaccounts.org的NTA消费（C）和劳动收入（YL）剖面（日本：IPSS；韩国：KOSIS），各国基准年份不同；人口：UN WPP 2024，经引擎 `src/projecao.py` 计算。按此方法，日本、美国和印度2010–2050年的变化与Lee和Mason发表的数值接近；中国的降幅大于原文，因为WPP 2024的老龄化更快。未包含生产率、劳动参与或剖面本身的变化。这是条件情景，不是预测。",
        "fi": "Lähteet: NTA:n kulutus- (C) ja työtuloprofiilit (YL) sivustolta ntaccounts.org (Japani: IPSS; Etelä-Korea: KOSIS), eri maissa eri vuosilta; väestö: UN WPP 2024, moottori `src/projecao.py`. Tällä menetelmällä vuosien 2010–2050 muutos on Japanissa, Yhdysvalloissa ja Intiassa lähellä Leen ja Masonin julkaisemaa; Kiinassa lasku on artikkelia suurempi, koska WPP 2024:ssä väestö ikääntyy nopeammin. Tuottavuuden, työhön osallistumisen tai itse profiilien muutoksia ei ole mukana. Ehdollinen skenaario, ei ennuste.",
    },
    "cm_sr_col_perfil": {
        "pt": "Ano do perfil", "en": "Profile year", "es": "Año del perfil", "fr": "Année du profil", "it": "Anno del profilo",
        "ko": "프로파일 연도", "ja": "プロファイル年", "zh": "剖面年份", "fi": "Profiilin vuosi",
    },
}
