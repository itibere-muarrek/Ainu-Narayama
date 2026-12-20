"""Textos novos da home e dos desenhos, nos 9 idiomas do site. PT = autor. Termos conforme o i18n da home publicada."""
L = ['pt', 'en', 'es', 'fr', 'ko', 'it', 'zh', 'ja', 'fi']
_T = {
'n_sub': ['Índice de Narayama', 'Narayama Index', 'Índice de Narayama', 'Indice de Narayama', '나라야마 지수', 'Indice di Narayama', 'Narayama指数', 'ナラヤマ指数', 'Narayama-indeksi'],
'u_sub': ['Unidade de Reprodução Social Sustentável', 'Sustainable Social Reproduction Unit', 'Unidad de Reproducción Social Sostenible', 'Unité de Reproduction Sociale Durable', '지속가능한 사회적 재생산 단위', 'Unità di Riproduzione Sociale Sostenibile', '可持续社会再生产单元', '持続可能な社会的再生産単位', 'Kestävän sosiaalisen uusintamisen yksikkö'],
'c_nome': ['Circularidade', 'Circularity', 'Circularidad', 'Circularité', '순환성', 'Circolarità', '循环性', '循環性', 'Kiertokulku'],
'c_sub': ['Economia e ecologia são um mesmo ciclo', 'Economy and ecology are one and the same cycle', 'Economía y ecología son un mismo ciclo', 'Économie et écologie sont un même cycle', '경제와 생태는 하나의 같은 순환입니다', 'Economia ed ecologia sono uno stesso ciclo', '经济与生态是同一个循环', '経済と生態は同じひとつの循環です', 'Talous ja ekologia ovat yksi ja sama kierto'],
'n_q': ['Um país que não oferece condições de reprodução no nível mínimo de reposição sobreviverá por quanto tempo?', 'How long will a country survive if it does not offer the conditions for reproduction at the minimum replacement level?', '¿Cuánto tiempo sobrevivirá un país que no ofrece condiciones de reproducción en el nivel mínimo de reemplazo?', 'Combien de temps survivra un pays qui n’offre pas les conditions de reproduction au niveau minimal de remplacement ?', '최소한의 대체 수준에서 재생산할 수 있는 조건을 제공하지 않는 나라는 얼마나 오래 존속할 수 있을까요?', 'Per quanto tempo sopravviverà un paese che non offre condizioni di riproduzione al livello minimo di sostituzione?', '一个不能在最低更替水平上提供生育条件的国家，还能存续多久？', '最低限の人口置換水準で子を産み育てる条件を提供しない国は、どれだけ存続できるのでしょうか。', 'Kuinka kauan selviää maa, joka ei tarjoa edellytyksiä uusiutumiselle edes vähimmäistasolla?'],
'n_p': ['De 0,90 a 1,40 há equilíbrio. Abaixo, a base geracional encolhe; acima, cresce além do que a sociedade consegue absorver.', 'From 0.90 to 1.40 there is equilibrium. Below it, the generational base shrinks; above it, it grows beyond what society can absorb.', 'De 0,90 a 1,40 hay equilibrio. Por debajo, la base generacional se reduce; por encima, crece más allá de lo que la sociedad puede absorber.', 'De 0,90 à 1,40, il y a équilibre. En dessous, la base générationnelle se réduit ; au-dessus, elle croît au-delà de ce que la société peut absorber.', '0.90~1.40은 균형입니다. 그보다 낮으면 세대의 기반이 줄어들고, 높으면 사회가 감당할 수 있는 범위를 넘어 늘어납니다.', 'Da 0,90 a 1,40 c’è equilibrio. Al di sotto, la base generazionale si restringe; al di sopra, cresce oltre ciò che la società riesce ad assorbire.', '0.90至1.40为均衡。低于该区间，世代基础萎缩；高于该区间，增长超出社会的承载能力。', '0.90〜1.40は均衡です。それより低いと世代の基盤が縮み、高いと社会が吸収できる範囲を超えて増えます。', 'Välillä 0,90–1,40 vallitsee tasapaino. Sen alapuolella sukupolvien perusta kapenee, yläpuolella se kasvaa yli sen, mitä yhteiskunta pystyy omaksumaan.'],
'u_q': ['Uma URSS é uma unidade econômica em si, que se autoalimenta perpetuando o ciclo geracional.', 'A URSS is an economic unit in itself, one that feeds itself by perpetuating the generational cycle.', 'Una URSS es una unidad económica en sí, que se autoalimenta perpetuando el ciclo generacional.', 'Une URSS est une unité économique en soi, qui s’autoalimente en perpétuant le cycle générationnel.', 'URSS는 그 자체로 하나의 경제 단위이며, 세대 순환을 이어 가며 스스로를 유지합니다.', 'Una URSS è un’unità economica in sé, che si autoalimenta perpetuando il ciclo generazionale.', 'URSS本身就是一个经济单元，通过延续世代循环而自我维系。', 'URSSはそれ自体がひとつの経済単位であり、世代の循環を続けることで自らを支えます。', 'URSS on itsessään taloudellinen yksikkö, joka ruokkii itseään pitämällä sukupolvien kiertoa yllä.'],
'u_p': ['Filhos não são gastos, são um investimento que garante empregos correntes e o sustento dos futuros idosos e devem dar aos seus estruturadores retorno desse esforço.', 'Children are not an expense; they are an investment that secures current jobs and the support of future older people, and they should give their structurers a return on that effort.', 'Los hijos no son un gasto, son una inversión que garantiza empleos corrientes y el sustento de los futuros mayores, y deben dar a sus estructuradores un retorno de ese esfuerzo.', 'Les enfants ne sont pas une dépense, ils sont un investissement qui garantit des emplois courants et la subsistance des futurs aînés, et ils doivent donner à leurs structurateurs un retour de cet effort.', '자녀는 지출이 아니라 현재의 일자리와 미래 노인의 부양을 보장하는 투자이며, 자녀를 길러 낸 구조 형성 세대에게 그 노력에 대한 환원이 있어야 합니다.', 'I figli non sono una spesa, sono un investimento che garantisce posti di lavoro correnti e il sostentamento dei futuri anziani, e devono dare ai loro strutturatori un ritorno di questo sforzo.', '子女不是开支，而是一种投资，保障当前的就业和未来老年人的生计，并应使养育他们的构建者从这份付出中得到回报。', '子どもは支出ではなく、現在の雇用と将来の高齢者の暮らしを保障する投資であり、育てた世代にはその努力への還元があるべきです。', 'Lapset eivät ole menoerä vaan sijoitus, joka turvaa nykyiset työpaikat ja tulevien vanhusten toimeentulon, ja heidän tulee antaa rakentajilleen vastinetta tästä ponnistuksesta.'],
'c_q': ['As unidades de vida geradas retribuem para manter a fonte de criação fértil e promissora?', 'Do the units of life that are generated give back, so that the source of creation stays fertile and promising?', '¿Las unidades de vida generadas retribuyen para mantener la fuente de creación fértil y prometedora?', 'Les unités de vie engendrées rendent-elles ce qu’elles ont reçu pour que la source de création reste fertile et prometteuse ?', '태어난 생명의 단위들은 창조의 원천이 비옥하고 희망차게 유지되도록 되돌려주고 있을까요?', 'Le unità di vita generate restituiscono, per mantenere fertile e promettente la fonte della creazione?', '所生成的生命单元是否予以回馈，使创造之源保持肥沃而充满希望？', '生み出された生命の単位は、創造の源を肥沃で希望あるものに保つために、還元しているでしょうか。', 'Antavatko syntyneet elämän yksiköt takaisin, jotta luomisen lähde pysyy hedelmällisenä ja lupaavana?'],
'c_p': ['O não-retorno do filho à casa ou do nutriente ao solo são fenômenos de resultados similares.', 'The child who does not return home and the nutrient that does not return to the soil are phenomena with similar results.', 'El no retorno del hijo a la casa o del nutriente al suelo son fenómenos de resultados similares.', 'Le non-retour de l’enfant à la maison ou du nutriment au sol sont des phénomènes aux résultats similaires.', '자녀가 집으로 돌아오지 않는 것과 양분이 흙으로 돌아가지 않는 것은 비슷한 결과를 낳는 현상입니다.', 'Il mancato ritorno del figlio a casa o del nutriente al suolo sono fenomeni dai risultati simili.', '子女不归家与养分不归土，是结果相似的现象。', '子が家に戻らないことと、養分が土に戻らないことは、似た結果をもたらす現象です。', 'Lapsen palaamattomuus kotiin ja ravinteen palaamattomuus maahan ovat ilmiöitä, joiden seuraukset ovat samankaltaiset.'],
'l_ind': ['O índice →', 'The index →', 'El índice →', 'L’indice →', '지수 →', 'L’indice →', '指数 →', '指数 →', 'Indeksi →'],
'l_con': ['O conceito →', 'The concept →', 'El concepto →', 'Le concept →', '개념 →', 'Il concetto →', '概念 →', '概念 →', 'Käsite →'],
# desenhos
'f_enc': ['encolhe', 'shrinks', 'se reduce', 'se réduit', '축소', 'si restringe', '萎缩', '縮小', 'kapenee'],
'f_eq': ['equilíbrio', 'equilibrium', 'equilibrio', 'équilibre', '균형', 'equilibrio', '均衡', '均衡', 'tasapaino'],
'f_cre': ['cresce', 'grows', 'crece', 'croît', '증가', 'cresce', '增长', '増加', 'kasvaa'],
'f_090': ['0,90', '0.90', '0,90', '0,90', '0.90', '0,90', '0.90', '0.90', '0,90'],
'f_140': ['1,40', '1.40', '1,40', '1,40', '1.40', '1,40', '1.40', '1.40', '1,40'],
'f_sus': ['sustento', 'support', 'sustento', 'subsistance', '부양', 'sostentamento', '赡养', '扶養', 'toimeentulo'],
'f_ret': ['retorno', 'return', 'retorno', 'retour', '환원', 'ritorno', '回报', '還元', 'vastine'],
'f_fil': ['filhos crescem', 'children grow', 'hijos crecen', 'enfants grandissent', '자녀는 자라고', 'i figli crescono', '子女成长', '子は育つ', 'lapset kasvavat'],
'f_pai': ['pais educam', 'parents educate', 'padres educan', 'parents éduquent', '부모는 가르치고', 'i genitori educano', '父母教育', '親は教える', 'vanhemmat opettavat'],
'f_ido': ['idosos transmitem', 'elders pass on', 'mayores transmiten', 'aînés transmettent', '노인은 전수하고', 'gli anziani trasmettono', '老人传承', '高齢者は伝える', 'vanhukset välittävät'],
'f_fert': ['Fertilização', 'Fertilization', 'Fertilización', 'Fertilisation', '비옥화', 'Fertilizzazione', '肥沃化', '施肥', 'Lannoitus'],
'f_repo': ['Reposição', 'Replacement', 'Reemplazo', 'Remplacement', '대체', 'Ricambio', '更替', '置換', 'Uusiutuminen'],
'f_casa': ['voltam à casa', 'return home', 'vuelven a casa', 'reviennent à la maison', '집으로 돌아옴', 'tornano a casa', '回到家中', '家に戻る', 'palaavat kotiin'],
'f_form': ['Formação', 'Formation', 'Formación', 'Formation', '형성', 'Formazione', '形成', '形成', 'Muodostus'],
'f_solo': ['volta ao solo', 'returns to the soil', 'vuelve al suelo', 'retourne au sol', '흙으로 돌아감', 'torna al suolo', '回到土壤', '土に戻る', 'palaa maahan'],
'f_repr': ['reprodução', 'reproduction', 'reproducción', 'reproduction', '재생산', 'riproduzione', '生育', '生殖', 'lisääntyminen'],
'f_inst': ['Instrução', 'Instruction', 'Instrucción', 'Instruction', '교육', 'Istruzione', '教导', '教育', 'Opetus'],
'f_real': ['realização', 'fulfilment', 'realización', 'accomplissement', '실현', 'realizzazione', '实现', '実現', 'toteutuminen'],
# quadro de dados da circularidade
'd_eye': ['Glocalização e circularidade', 'Glocalization and circularity', 'Glocalización y circularidad', 'Glocalisation et circularité', '글로컬화와 순환성', 'Glocalizzazione e circolarità', '全球在地化与循环性', 'グローカル化と循環性', 'Glokalisaatio ja kiertokulku'],
'd_tit': ['O retorno: nutrientes, filhos, empregos', 'The return: nutrients, children, jobs', 'El retorno: nutrientes, hijos, empleos', 'Le retour : nutriments, enfants, emplois', '돌아옴: 양분, 자녀, 일자리', 'Il ritorno: nutrienti, figli, lavoro', '回归：养分、子女、就业', '戻ってくるもの：養分、子ども、雇用', 'Paluu: ravinteet, lapset, työpaikat'],
'd_1': ['O nutriente volta ao solo', 'The nutrient returns to the soil', 'El nutriente vuelve al suelo', 'Le nutriment retourne au sol', '양분이 흙으로 돌아갑니다', 'Il nutriente torna al suolo', '养分回到土壤', '養分が土に戻る', 'Ravinne palaa maahan'],
'd_1h': ['hoje', 'today', 'hoy', 'aujourd’hui', '현재', 'oggi', '目前', '現在', 'nyt'],
'd_1p': ['Esterco devolvido, em % do nitrogênio que a colheita retira (2024). Tracejado: 100%.', 'Manure returned, as % of the nitrogen removed by the harvest (2024). Dashed line: 100%.', 'Estiércol devuelto, en % del nitrógeno que retira la cosecha (2024). Línea discontinua: 100 %.', 'Fumier restitué, en % de l’azote prélevé par la récolte (2024). Pointillé : 100 %.', '수확으로 빠져나간 질소 대비 되돌린 분뇨의 비율(%, 2024년). 점선: 100%.', 'Letame restituito, in % dell’azoto asportato dal raccolto (2024). Tratteggio: 100%.', '归还的粪肥占收获所带走氮素的百分比（2024年）。虚线：100%。', '収穫で失われた窒素に対する、還元された家畜ふん尿の割合（%、2024年）。破線：100%。', 'Palautettu lanta, % sadon poistamasta typestä (2024). Katkoviiva: 100 %.'],
'd_2': ['Os filhos voltam a nascer', 'Children are born again', 'Vuelven a nacer hijos', 'Des enfants naissent à nouveau', '자녀가 다시 태어납니다', 'I figli tornano a nascere', '子女重新诞生', '子どもが再び生まれる', 'Lapsia syntyy jälleen'],
'd_2p': ['Filhos por mulher: hoje e na reposição.', 'Children per woman: today and at replacement.', 'Hijos por mujer: hoy y en el reemplazo.', 'Enfants par femme : aujourd’hui et au niveau de remplacement.', '여성 1명당 자녀 수: 현재와 대체 수준.', 'Figli per donna: oggi e al livello di sostituzione.', '每名妇女的子女数：目前与更替水平。', '女性1人当たりの子どもの数：現在と置換水準。', 'Lapsia naista kohti: nyt ja uusiutumistasolla.'],
'd_3': ['Os empregos voltam', 'Jobs return', 'Vuelven los empleos', 'Les emplois reviennent', '일자리가 돌아옵니다', 'Il lavoro torna', '就业回归', '雇用が戻る', 'Työpaikat palaavat'],
'd_3h': ['como hoje', 'as today', 'como hoy', 'comme aujourd’hui', '현재 수준', 'come oggi', '维持现状', '現状のまま', 'kuten nyt'],
'd_3r': ['com 2,1 filhos', 'with 2.1 children', 'con 2,1 hijos', 'avec 2,1 enfants', '자녀 2.1명', 'con 2,1 figli', '2.1个子女', '子ども2.1人', '2,1 lasta'],
'd_3p': ['Pessoas ocupadas em 2099, nos dois cenários.', 'People employed in 2099, in the two scenarios.', 'Personas ocupadas en 2099, en los dos escenarios.', 'Personnes en emploi en 2099, dans les deux scénarios.', '두 시나리오에서 2099년의 취업자 수.', 'Persone occupate nel 2099, nei due scenari.', '两种情景下2099年的就业人数。', '2つのシナリオにおける2099年の就業者数。', 'Työlliset vuonna 2099 kahdessa skenaariossa.'],
'd_nd': ['n/d', 'n/a', 'n/d', 'n/d', '자료 없음', 'n/d', '无数据', 'データなし', 'ei tietoa'],
'd_3n': ['Pessoas ocupadas em 2099: ainda não calculado para este país.', 'People employed in 2099: not yet calculated for this country.', 'Personas ocupadas en 2099: aún no calculado para este país.', 'Personnes en emploi en 2099 : pas encore calculé pour ce pays.', '2099년 취업자 수: 이 나라는 아직 계산되지 않았습니다.', 'Persone occupate nel 2099: non ancora calcolato per questo paese.', '2099年就业人数：该国尚未计算。', '2099年の就業者数：この国はまだ計算されていません。', 'Työlliset vuonna 2099: ei vielä laskettu tälle maalle.'],
'd_src': ['Fontes: FAOSTAT; ONU WPP 2024; OIT. 2099 é cenário simulado (2,1 em 25 anos), não previsão.', 'Sources: FAOSTAT; UN WPP 2024; ILO. 2099 is a simulated scenario (2.1 within 25 years), not a forecast.', 'Fuentes: FAOSTAT; ONU WPP 2024; OIT. 2099 es un escenario simulado (2,1 en 25 años), no una previsión.', 'Sources : FAOSTAT ; ONU WPP 2024 ; OIT. 2099 est un scénario simulé (2,1 en 25 ans), pas une prévision.', '출처: FAOSTAT, 유엔 WPP 2024, ILO. 2099년은 모의 시나리오(25년 안에 2.1)이며 예측이 아닙니다.', 'Fonti: FAOSTAT; ONU WPP 2024; OIL. Il 2099 è uno scenario simulato (2,1 in 25 anni), non una previsione.', '来源：FAOSTAT；联合国WPP 2024；国际劳工组织。2099年为模拟情景（25年内达到2.1），并非预测。', '出典：FAOSTAT、国連WPP 2024、ILO。2099年はシミュレーション（25年で2.1）であり、予測ではありません。', 'Lähteet: FAOSTAT; YK WPP 2024; ILO. Vuosi 2099 on simuloitu skenaario (2,1 25 vuodessa), ei ennuste.'],
'dado': ['Coreia do Sul, com a fecundidade de hoje: de {a} para {b} milhões de contribuintes até 2099 (cenário)', 'South Korea, at today’s fertility: from {a} to {b} million contributors by 2099 (scenario)', 'Corea del Sur, con la fecundidad de hoy: de {a} a {b} millones de contribuyentes hasta 2099 (escenario)', 'Corée du Sud, avec la fécondité d’aujourd’hui : de {a} à {b} millions de cotisants d’ici 2099 (scénario)', '한국, 현재 출산율 기준: 2099년까지 기여자 {A}만 명에서 {B}만 명으로(시나리오)', 'Corea del Sud, con la fecondità di oggi: da {a} a {b} milioni di contribuenti entro il 2099 (scenario)', '韩国，按目前生育率：到2099年缴费者从{A}万降至{B}万（情景）', '韓国、現在の出生率のまま：2099年までに拠出者は{A}万人から{B}万人へ（シナリオ）', 'Etelä-Korea, nykyisellä hedelmällisyydellä: {a} miljoonasta {b} miljoonaan maksajaan vuoteen 2099 mennessä (skenaario)'],
'veja': ['Veja também:', 'See also:', 'Véase también:', 'Voir aussi :', '함께 보기:', 'Vedi anche:', '另请参阅：', '関連ページ：', 'Katso myös:'],
}
for k, v in _T.items(): assert len(v) == 9 and all(v), k
def textos(a, b):
    """Dicionário por idioma, chaves nv_*. a, b = contribuintes da Coreia em milhões, 2024 e 2099."""
    out = {}
    for i, l in enumerate(L):
        sep = '.' if l in ('en', 'ko', 'zh', 'ja') else ','
        d = {'nv_' + k: v[i] for k, v in _T.items()}
        m = lambda x: f'{x:.1f}'.replace('.', sep)
        w = lambda x: f'{round(x * 10) * 10:,}'
        d['nv_dado'] = d['nv_dado'].replace('{a}', m(a)).replace('{b}', m(b)).replace('{A}', w(a)).replace('{B}', w(b))
        out[l] = d
    return out
def svg_em(svg, lang):
    """Desenho com os rótulos fixos num idioma, para as páginas estáticas."""
    import re
    t = textos(0, 0)[lang]
    return re.sub(r'(<text[^>]*?) data-i18n="(\w+)">[^<]*<', lambda m: f'{m.group(1)}>{t[m.group(2)]}<', svg)

# conceitos e Framework existem em pt e en: fora do português, os links levam à versão em inglês
LIGA = r"""function ligaIdioma(lang) {
  document.querySelectorAll('a[href*="indice-narayama/"], a[href*="urss/"], a[href*="circularidade/"], a[href*="framework/"]').forEach(a => {
    const h = a.getAttribute('href');
    if (/^https?:/.test(h)) return;
    a.setAttribute('href', h.replace(/(indice-narayama|urss|circularidade|framework)\/(en\/)?index\.html/, '$1/' + (lang === 'pt' ? '' : 'en/') + 'index.html'));
  });
}
const setLangBase = setLang;
setLang = function (lang) { setLangBase(lang); ligaIdioma(lang); };
"""
