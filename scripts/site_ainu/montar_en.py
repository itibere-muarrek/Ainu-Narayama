"""Versões em inglês das páginas de conceito (desenho do autor, 20/12/2026): lê as páginas em português já geradas, troca cada trecho de texto pelo
inglês e acusa qualquer trecho sem tradução. Termos: páginas /en/ do site, i18n da home e glossário em inglês. Vale o texto em português."""
import os, re
from pathlib import Path
from textos_home import _T, L
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]; FONTE = RAIZ / 'site_ainu'; SAIDA = Path(os.environ['SITE_AINU_BUILD'])  # pasta temporária do montar_site.py
def gravar(p, txt, encoding='utf-8'):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding=encoding)
EN = L.index('en')
D = {v[0]: v[EN] for v in _T.values()}
import sys; sys.path.insert(0, str(RAIZ)); from src.config import PAISES_REINO_UNIDO; from src.i18n_reino_unido import marcado, nota
D.update({nota('pt'): nota('en')} | {marcado(i, 'pt'): marcado(i, 'en') for i in PAISES_REINO_UNIDO})
D.update({
# comuns
'AINU.Systems · Conceito': 'AINU.Systems · Concept', 'Índice de Narayama (N*)': 'Narayama Index (N*)', 'Para saber mais': 'Further reading', 'O que é': 'What it is',
'Framework Narayama: os cinco pilares': 'Narayama Framework: the five pillars', 'URSS: Unidade de Reprodução Social Sustentável': 'URSS: Sustainable Social Reproduction Unit',
'Circularidade: economia e ecologia são um mesmo ciclo': 'Circularity: economy and ecology are one and the same cycle', '← Voltar à página inicial': '← Back to the home page',
'Itiberê L. G. C. Muarrek · AINU.Systems Research (pesquisa independente) · 20/12/2026.': 'Itiberê L. G. C. Muarrek · AINU.Systems Research (independent research) · 20 Dec 2026. English text translated from the Portuguese original.',
'Itiberê L. G. C. Muarrek · AINU.Systems Research (pesquisa independente) · 31/12/2026.': 'Itiberê L. G. C. Muarrek · AINU.Systems Research (independent research) · 31 Dec 2026. English text translated from the Portuguese original.',
'Itiberê L. G. C. Muarrek · AINU.Systems Research (pesquisa independente) · 27/12/2026.': 'Itiberê L. G. C. Muarrek · AINU.Systems Research (independent research) · 27 Dec 2026. English text translated from the Portuguese original.',
'País': 'Country', 'Retorno:': 'Return:', 'Read in English': 'Ler em português',
# circularidade
'RASCUNHO · Circularidade: economia e ecologia são um mesmo ciclo | AINU.Systems': 'DRAFT · Circularity: economy and ecology are one and the same cycle | AINU.Systems',
'O retorno natural': 'The natural return',
'No ciclo natural da vida, o meio de vida consome o que é produzido no local. Os dejetos adubam de novo o solo; os corpos, depois da morte, voltam ao solo; os alimentos que caem voltam a alimentar o solo. Esse retorno é natural: é a circularidade.': 'In the natural cycle of life, the living environment consumes what is produced on the spot. Waste fertilizes the soil again; bodies, after death, return to the soil; food that falls feeds the soil once more. This return is natural: it is circularity.',
'Não retornar ao solo em forma de adubo — eliminar em aterros, ou lançar no esgoto, nos rios e nos mares — é anti-natural. Repor artificialmente o que foi retirado é uma artificialidade da mesma natureza da reposição demográfica artificial.': 'Not returning it to the soil as fertilizer — disposing of it in landfills, or discharging it into sewers, rivers and seas — is unnatural. Artificially replacing what was removed is an artificiality of the same nature as artificial demographic replacement.',
'Oikos: a mesma base humana e ambiental': 'Oikos: the same human and environmental base',
'A mesma raiz está na ECOnomia (oikos + nomos) e na ECOlogia (oikos + logos): oikos é a mesma base humana e ambiental das duas. Os ciclos de vida são similares.': 'The same root lies in ECOnomy (oikos + nomos) and in ECOlogy (oikos + logos): oikos is the same human and environmental base of both. The life cycles are similar.',
'No ciclo ambiental': 'In the environmental cycle', 'O que é retirado do solo volta ao solo, no local de origem.': 'What is taken from the soil returns to the soil, at its place of origin.',
'No ciclo civilizacional': 'In the civilizational cycle',
'Cada geração reconhece que recebeu investimento massivo da geração anterior (20-25 anos de cuidado, educação, formação). Logo, tem obrigação ética de retribuir: investindo na próxima geração; cuidando da geração que a precedeu; transmitindo saber e valores acumulados.': 'Each generation recognizes that it received massive investment from the previous one (20-25 years of care, education, formation). It therefore has an ethical obligation to give back: investing in the next generation; caring for the generation that preceded it; passing on accumulated knowledge and values.',
'Os filhos que não retornam à casa: a morte das pequenas cidades': 'The children who do not return home: the death of small towns',
'Não foi a falta de vontade dos jovens de permanecer: foi a eliminação das condições mínimas de permanência. O desafio não é cortar a floresta — é construir as condições para que as pessoas queiram voltar a habitá-la.': 'It was not that young people did not want to stay: it was the elimination of the minimum conditions for staying. The challenge is not to cut down the forest — it is to build the conditions for people to want to live there again.',
'A ausência do cuidador local — seja o filho que não retorna, seja o resíduo que não volta ao solo — quebra a circularidade. A ocupação só se converte em solução quando a presença humana se traduz em cuidado efetivo do local.': 'The absence of the local caretaker — whether the child who does not return or the waste that does not go back to the soil — breaks circularity. Occupation becomes a solution only when human presence translates into effective care of the place.',
'Como é hoje e como é na circularidade': 'How it is today and how it is under circularity', 'Hoje: gasto sem retorno': 'Today: spending without return', 'Circularidade: não é gasto, é investimento': 'Circularity: not spending, but investment',
'solo': 'soil', 'cidades': 'cities', 'esgoto': 'sewage', 'e aterro': 'and landfill', 'rios': 'rivers', 'e mares': 'and seas', 'fertilizante': 'fertilizer', 'de fora': 'from outside', 'não volta': 'does not return',
'produção': 'production', 'consumo': 'consumption', 'alimentos': 'food', 'resíduos voltam como insumo': 'waste returns as an input', 'gerando renda': 'generating income',
'As cidades médias, grandes e mega normalmente eliminam seus resíduos (sobras e excrementos) nos esgotos ou em aterros sanitários. Resultam altos gastos em tratar água e esgoto e riscos sanitários: gastos de recursos públicos sem retorno direto.': 'Medium, large and mega cities normally dispose of their waste (leftovers and excrement) in sewers or landfills. The result is high spending on water and sewage treatment and health risks: public spending without direct return.',
'O consumo retorna os resíduos dos alimentos em forma de insumos — adubos etc. — para o local de origem ou para ponto com capacidade de reuso, gerando renda.': 'Consumption returns food waste as inputs — fertilizers and so on — to the place of origin or to a point able to reuse it, generating income.',
'Glocalização: o cuidado local que beneficia o global': 'Glocalization: local care that benefits the global',
'Onde houver ser humano deverá haver um ser cuidando do local e se beneficiando disso. Cada cidade recebe uma de três respostas:': 'Wherever there is a human being, there should be someone caring for the place and benefiting from it. Each city receives one of three answers:',
'Integrada': 'Integrated', 'Devolve ao local de origem ou a outro solo com capacidade de reuso.': 'Returns it to the place of origin or to another soil able to reuse it.',
'Desconectada não agressiva': 'Disconnected, not aggressive', 'Não devolve, mas elimina sem prejudicar o meio ambiente.': 'Does not return it, but disposes of it without harming the environment.',
'Desconectada prejudicial': 'Disconnected, harmful', 'Não devolve e prejudica o meio ambiente e o ser humano.': 'Does not return it, and harms the environment and human beings.',
'O grau de circularidade de cada país': 'Each country’s degree of circularity',
'Nenhum país coleta, trata e transforma em recursos energéticos 100% dos seus resíduos. O que importa é o grau de cada país, medido em três partes:': 'No country collects, treats and turns into energy resources 100% of its waste. What matters is each country’s degree, measured in three parts:',
'quanto do nutriente retirado pela colheita volta ao solo como esterco, lodo ou composto.': 'how much of the nutrient removed by the harvest returns to the soil as manure, sludge or compost.',
'Reposição artificial:': 'Artificial replacement:', 'quanto da entrada de nutrientes é fertilizante mineral, e quanto desse fertilizante é importado.': 'how much of the nutrient input is mineral fertilizer, and how much of that fertilizer is imported.',
'Transformação:': 'Transformation:', 'quanto do lixo orgânico e do lodo vira insumo ou energia, e quanto vai para aterro, lixão, rio ou mar.': 'how much of the organic waste and sludge becomes an input or energy, and how much goes to landfill, dump, river or sea.',
'Quanto volta ao solo como esterco, para cada 100 retirados pela colheita (2024)': 'How much returns to the soil as manure, for every 100 removed by the harvest (2024)',
'Nitrogênio': 'Nitrogen', 'Fósforo': 'Phosphorus', 'Potássio': 'Potassium', 'Fonte: FAOSTAT, Cropland Nutrient Budget (valores estimados pela FAO).': 'Source: FAOSTAT, Cropland Nutrient Budget (values estimated by FAO).',
'Paper 1: a floresta como lápide demográfica nas cidades pequenas e médias da Itália': 'Paper 1: the forest as a demographic tombstone in Italy’s small and medium-sized cities',
# URSS
'RASCUNHO · URSS: Unidade de Reprodução Social Sustentável | AINU.Systems': 'DRAFT · URSS: Sustainable Social Reproduction Unit | AINU.Systems',
'Aliança funcional responsável pela formação de capital humano ao longo de aproximadamente cinquenta anos, por meio da reprodução biológica ou adotiva, educação, cuidado, transmissão cultural e preparação da próxima geração.': 'A functional alliance (URSS, from the Portuguese acronym) responsible for forming human capital over approximately fifty years, through biological or adoptive reproduction, education, care, cultural transmission and preparation of the next generation.',
'Não é instituição pública, não é delegável ao Estado e não é reproduzível por mercado — é a célula básica de formação humana que precede e sustenta todas as demais estruturas econômicas e políticas. Unidade econômica e ativo civilizacional primário — não beneficiária de política social.': 'It is not a public institution, it cannot be delegated to the State and it cannot be reproduced by the market — it is the basic cell of human formation that precedes and sustains all other economic and political structures. An economic unit and a primary civilizational asset — not a welfare beneficiary.',
'As três gerações do ciclo': 'The three generations of the cycle', 'Descendentes': 'Descendants', 'Estruturadores': 'Structurers', 'Ascendentes': 'Ascendants', '0 a 25 anos': 'ages 0 to 25', '25 a 65 anos': 'ages 25 to 65', '65 anos ou mais': 'ages 65 and over',
'As futuras gerações, que recebem os investimentos educacionais, culturais e relacionais necessários à manutenção da civilização.': 'The future generations, who receive the educational, cultural and relational investments needed to maintain civilization.',
'“Motor duplo”: produzem o presente (trabalho) e produzem o futuro (filhos).': 'A “dual engine”: they produce the present (work) and they produce the future (children).',
'A renda, a assistência e o cuidado do ascendente dependem do trabalho e da produção das gerações em atividade.': 'The income, assistance and care of the ascendant depend on the work and output of the generations in activity.',
'As idades são a referência da tese; os cortes exatos variam com o perfil de cada país.': 'The ages are the thesis reference; exact cut-offs vary with each country’s profile.',
'O que a URSS forma': 'What the URSS forms', 'Na família: Capital Humano Relacional': 'In the family: Relational Human Capital',
'Conjunto de competências sociais, emocionais, éticas, educacionais e culturais transmitidas ao longo das gerações. Essa formação só ocorre através do vínculo contínuo e próximo entre pai/mãe e filho. Remuneração zero.': 'The set of social, emotional, ethical, educational and cultural competencies passed on across generations. This formation takes place only through the continuous and close bond between parent and child. Zero pay.',
'Na escola: Capital Humano Formal': 'At school: Formal Human Capital',
'Capital humano produzido por instituições de ensino formal (escolas, universidades, cursos técnicos). Transmissão de conteúdo e habilidades técnicas por profissionais remunerados.': 'Human capital produced by formal educational institutions (schools, universities, technical courses). Transmission of content and technical skills by paid professionals.',
'As três configurações': 'The three configurations', 'Padrão': 'Standard', 'Adaptada': 'Adapted', 'Recombinada': 'Recombined',
'O casal que participa do ciclo reprodutivo e forma seus descendentes; há continuidade quando a geração formada ingressa no ciclo reprodutivo.': 'The couple that takes part in the reproductive cycle and forms its descendants; continuity exists when the generation formed enters the reproductive cycle.',
'Desde a origem não reproduz integralmente o padrão biológico; acolhe, cuida, forma e transmite. Somente o ingresso dos descendentes formados no ciclo padrão retoma a continuidade.': 'From the outset it does not fully reproduce the biological pattern; it receives, cares for, forms and transmits. Only the entry of the descendants it formed into the standard cycle resumes continuity.',
'Originalmente padrão, sofre ruptura e rearranja-se; recompõe cuidado, renda, formação e vínculos, mas a recomposição não restaura a reprodução.': 'Originally standard, it suffers a rupture and rearranges itself; it recomposes care, income, formation and bonds, but recomposition does not restore reproduction.',
'Quem cria filhos entrega mais. Quanto volta?': 'Those who raise children give more. How much comes back?',
'Os Estruturadores que criam filhos suportam diretamente os custos de renda, tempo, cuidado e oportunidades; os descendentes formados integram a base produtiva e contributiva de toda a sociedade.': 'Structurers who raise children bear directly the costs in income, time, care and opportunities; the descendants they form join the productive and contributory base of the whole society.',
'País (ano)': 'Country (year)', 'A URSS com filhos é, ganha e fica com': 'The URSS with children is, earns and ends up with', 'De cada 100 que ganha, vai a filhos, jovens e idosos': 'Of every 100 earned, goes to children, young and older people',
'das pessoas': 'of people', 'da renda do trabalho': 'of labour income', 'do consumo': 'of consumption', 'URSS com filhos': 'URSS with children', 'adulto sem filhos': 'adult without children',
'Dinheiro da família e impostos. Divisão com e sem filhos simulada.': 'Family money and taxes. Split with and without children simulated.',
'O retorno devido a quem forma': 'The return owed to those who form',
'Sem compensação durante a vida produtiva, a sustentação de quem não formou descendentes recai sobre os descendentes formados por outras URSS: é transferência de encargo, que sobrecarrega e penaliza quem já pagou o custo de formar a geração seguinte.': 'Without compensation during working life, the support of those who formed no descendants falls on the descendants formed by other URSS: it is a transfer of the burden, which overloads and penalizes those who have already paid the cost of forming the next generation.',
'O casal põe nos filhos, por ano': 'The couple puts into children, per year', 'Parte da renda do casal': 'Share of the couple’s income', 'Hoje recebe em dinheiro para a família': 'Receives today in cash for the family', 'Retorno de simetria': 'Symmetry return',
'Casal de Estruturadores com a fecundidade do país, por ano. Retorno de simetria: 0,75 do que o casal põe, a devolver pelo Estado. mi = milhões; n/d = não disponível. * Sem o cuidado a idosos, não disponível.': 'Couple of Structurers with the country’s fertility, per year. Symmetry return: 0.75 of what the couple puts in, to be returned by the State. m = million; n/a = not available. * Excluding care of older people, not available.',
'Ver a conta completa e as fontes': 'See the full account and sources', 'Pacto Ético-Geracional': 'Ethical-Generational Pact',
'Cada geração reconhece que recebeu investimento massivo da geração anterior e tem obrigação ética de:': 'Each generation recognizes that it received massive investment from the previous one and has an ethical obligation to:',
'investir na próxima geração;': 'invest in the next generation;', 'cuidar da geração que a precedeu;': 'care for the generation that preceded it;', 'transmitir saber e valores acumulados.': 'pass on accumulated knowledge and values.',
'O ciclo se completa com o nascimento, a formação e o ingresso dos descendentes no ciclo reprodutivo. É o critério de sustentabilidade geracional; a TFT de 2,1 é o parâmetro de reposição do conjunto das URSS.': 'The cycle is completed with the birth, formation and entry of descendants into the reproductive cycle. It is the criterion of generational sustainability; a TFR of 2.1 is the replacement parameter for the whole set of URSS.',
'Paper 3: O emprego que nascerá (URSS e retorno do investimento parental)': 'Paper 3: The job that will be born (URSS and return on parental investment)',
# N*
'RASCUNHO · Índice de Narayama (N*): 33 países | AINU.Systems': 'DRAFT · Narayama Index (N*): 33 countries | AINU.Systems',
'O N* mede se uma sociedade renova suas gerações. Combina a razão entre quem forma o futuro e quem já cumpriu o ciclo, os nascimentos frente às mortes e a variação da fecundidade em 25 anos.': 'N* measures whether a society renews its generations. It combines the ratio between those who shape the future and those who have completed the cycle, births relative to deaths, and the change in fertility over 25 years.',
'O nome vem do Dilema de Narayama: processo civilizacional pelo qual uma sociedade passa a consumir recursos, atenção política e capacidade produtiva em ritmo superior à sua capacidade de formar as gerações responsáveis por sustentar seu futuro.': 'The name comes from the Narayama Dilemma: the civilizational process by which a society comes to consume resources, political attention and productive capacity faster than its capacity to form the generations responsible for sustaining its future.',
'Por quanto tempo?': 'For how long?', 'Com a tendência mantida, quantas pessoas em idade de contribuir restam em cada ciclo de 25 anos, em milhões:': 'On the sustained trend, how many people of contributing age remain in each 25-year cycle, in millions:',
'Filhos por mulher, 2024': 'Children per woman, 2024', 'Contribuintes por aposentado, 2024 → 2099': 'Contributors per retiree, 2024 → 2099',
'Reposição: 2,1 filhos por mulher. Tendência mantida: os filhos por mulher seguem a queda medida desde o ponto mais alto entre 1999 e 2024, no mesmo ritmo; idades e mortalidade de 2024, sem migração. Cenário simulado, não é previsão.': 'Replacement: 2.1 children per woman. Sustained trend: children per woman follow the fall measured from the highest point between 1999 and 2024, at the same pace; 2024 ages and mortality, no migration. A simulated scenario, not a forecast.',
'Ver a conta completa: pressão entre gerações': 'See the full account: pressure between generations',
'As três perguntas do N*': 'The three questions of N*', 'Quem forma o futuro?': 'Who shapes the future?', 'Quantos jovens (coorte formadora) existem para cada idoso (coorte do topo).': 'How many young people (formative cohort) there are for each older person (top cohort).',
'Nasce mais do que morre?': 'Are there more births than deaths?', 'Quantos nascimentos ocorrem para cada morte.': 'How many births occur for each death.',
'Melhora ou piora?': 'Better or worse?', 'Se a fecundidade de hoje está melhor ou pior do que a de uma geração atrás.': 'Whether today’s fertility is better or worse than a generation ago.',
'N* = √(NGII_Obs × Fator_Geracional)': 'N* = √(NGII_Obs × Generational_Factor)', 'NGII_Obs = (Pop_Base / Pop_Topo) × (Nascimentos / Óbitos)': 'NGII_Obs = (Pop_Base / Pop_Top) × (Births / Deaths)', 'Fator_Geracional = TFT(t) / TFT(t − 25)': 'Generational_Factor = TFR(t) / TFR(t − 25)',
'Exemplo, Brasil 2024:': 'Example, Brazil 2024:', 
'As cinco zonas e os 33 países': 'The five zones and the 33 countries', 'Colapso de Narayama (PEC)': 'Narayama Collapse (PEC)', 'Tensão Acelerada': 'Accelerated Tension', 'Ponto de Equilíbrio Autossustentável (PEA)': 'Self-Sustaining Equilibrium Point (PEA)', 'Tensão Populacional': 'Population Tension', 'Saturação por Excesso de Contingente (PEEC)': 'Population Excess Saturation (PEEC)',
'menos de 0,71': 'below 0.71', '0,71 a 0,90': '0.71 to 0.90', '0,90 a 1,40': '0.90 to 1.40', '1,40 a 2,00': '1.40 to 2.00', '2,00 ou mais': '2.00 or more',
'Limite crítico a partir do qual o declínio demográfico, a pressão fiscal e a deterioração institucional passam a reforçar-se mutuamente.': 'Critical threshold beyond which demographic decline, fiscal pressure and institutional deterioration begin to reinforce one another.',
'Envelhecimento acelerado, com a janela de reversibilidade ainda aberta, mas com urgência crescente de intervenção.': 'Accelerated ageing, with the window of reversibility still open but with growing urgency for intervention.',
'Faixa de estabilidade na qual a sociedade ainda mantém condições de adaptação e recuperação demográfica.': 'Band of stability in which society still retains the conditions for demographic adaptation and recovery.',
'Estrutura etária ainda jovem e crescimento populacional acelerado, mas dentro da capacidade de absorção do sistema.': 'Age structure still young and population growth accelerated, but within the system’s capacity to absorb it.',
'Contingente juvenil crescendo mais rápido do que a capacidade do sistema de educá-lo e integrá-lo economicamente.': 'Youth population growing faster than the system’s capacity to educate it and integrate it economically.',
'Valor observado em 2024 (N*_Obs), sem ajustes. As zonas são provisórias: a ordenação dos países é estável, mas a zona de vários deles muda com pequenas escolhas de especificação (teste F4).': 'Observed value in 2024 (N*_Obs), with no adjustments. The zones are provisional: the ranking of countries is stable, but the zone of several of them changes with small specification choices (test F4).',
'Farol: para onde vão os recursos': 'Signal: where the resources go', 'O Farol informa se o presente institucional está reforçando (+) ou revertendo (−) o destino projetado pela demografia. Não altera o valor do N*.': 'The Signal shows whether the institutional present is reinforcing (+) or reversing (−) the destiny projected by demography. It does not change the value of N*.',
'A sociedade prioriza o investimento na coorte formadora.': 'Society prioritizes investment in the formative cohort.', 'Equilíbrio entre a coorte formadora e a idosa.': 'Balance between the formative and the elderly cohort.', 'Pressão gerontocrática predominante.': 'Predominant gerontocratic pressure.',
'Ver a tabela completa dos 33 países': 'See the full table of the 33 countries', 'Fator_Geracional': 'Generational_Factor', 'Farol': 'Signal',
'Fontes: UN World Population Prospects 2024, variante média; National Transfer Accounts.': 'Sources: UN World Population Prospects 2024, medium variant; National Transfer Accounts.', 'Dados (CSV)': 'Data (CSV)', 'Testes do protocolo PQDF-N*': 'PQDF-N* protocol tests',
'Paper 2: Por que o Índice Narayama?': 'Paper 2: Why the Narayama Index?',
})
P = {'República Democrática do Congo': 'Democratic Republic of the Congo', 'Arábia Saudita': 'Saudi Arabia', 'Etiópia': 'Ethiopia', 'Nigéria': 'Nigeria', 'Egito': 'Egypt', 'Paraguai': 'Paraguay', 'México': 'Mexico', 'África do Sul': 'South Africa', 'Irã': 'Iran', 'Marrocos': 'Morocco', 'Vietnã': 'Vietnam', 'Indonésia': 'Indonesia', 'Índia': 'India', 'Brasil': 'Brazil', 'Austrália': 'Australia', 'Costa Rica': 'Costa Rica', 'Argentina': 'Argentina', 'Estados Unidos': 'United States', 'Rússia': 'Russia', 'Chile': 'Chile', 'Reino Unido': 'United Kingdom', 'Suécia': 'Sweden', 'França': 'France', 'Alemanha': 'Germany', 'China': 'China', 'Polônia': 'Poland', 'Tailândia': 'Thailand', 'Itália': 'Italy', 'Japão': 'Japan', 'Coreia do Sul': 'South Korea'}
IGUAL = {'AINU.SYSTEMS', 'N*', 'URSS', 'Framework', 'oikos', '+', '−', 'n', '·', 'N*_Obs', 'NGII_Obs', '2024', '2049', '2074', '2099'}
META = {'Circularidade no Framework Narayama: o retorno do nutriente ao solo e dos filhos à casa, dois ciclos com o mesmo centro, o oikos.': 'Circularity in the Narayama Framework: the return of nutrients to the soil and of children to the home, two cycles with the same centre, the oikos.',
 'URSS, Unidade de Reprodução Social Sustentável: unidade econômica em si, que se autoalimenta perpetuando o ciclo geracional. Conceito, coortes, configurações e dados de quatro países.': 'URSS, Sustainable Social Reproduction Unit: an economic unit in itself that feeds itself by perpetuating the generational cycle. Concept, cohorts, configurations and data for four countries.',
 'Índice de Narayama (N*): o que mede, como se lê, as cinco zonas e os valores de 33 países.': 'Narayama Index (N*): what it measures, how to read it, the five zones and the values for 33 countries.'}


def troca_sep(x):
    return x.translate(str.maketrans(',.', '.,'))


def traduz(t, falta):
    x = t.strip()
    if not x or x in IGUAL: return t
    if x in D: y = D[x]
    elif x in P: y = P[x]
    elif x in ('n/d', 's/d'): y = 'n/a'
    elif (m := re.fullmatch(r'(.+) \((\d{4})\)', x)) and m.group(1) in P: y = f'{P[m.group(1)]} ({m.group(2)})'
    elif re.fullmatch(r'[\d.,%\s→*]+', x): y = troca_sep(x)
    # frases com números que mudam a cada atualização de dados
    elif m := re.fullmatch(r'NGII_Obs ([\d,]+) × Fator_Geracional ([\d,]+); a raiz quadrada do produto dá N\* = ([\d,]+)\. N\* = 1 é o ponto fixo da reposição\.', x):
        y = 'NGII_Obs {} × Generational_Factor {}; the square root of the product gives N* = {}. N* = 1 is the replacement fixed point.'.format(*map(troca_sep, m.groups()))
    elif m := re.fullmatch(r's/d: sem perfil NTA para o cálculo \((\d+) países\)\.', x): y = f'n/a: no NTA profile for the calculation ({m.group(1)} countries).'
    elif m := re.fullmatch(r'([€₩¥₡]) ([\d.,]+)( mi)?(\*?)', x): y = m.group(1) + troca_sep(m.group(2)) + (' m' if m.group(3) else '') + m.group(4)
    else: falta.append(x); y = x
    return t.replace(x, y)


def links(h):
    h = re.sub(r'href="\.\./(indice-narayama|urss|circularidade|framework)/index\.html"', r'href="../../\1/en/index.html"', h)
    h = re.sub(r'href="\.\./(contribuicao|pressao)/index\.html"', r'href="../../\1/index.html?lang=en"', h)
    h = h.replace('href="../index.html"', 'href="../../index.html?lang=en"').replace('href="en/index.html" hreflang="en" lang="en"', 'href="../index.html" hreflang="pt" lang="pt"')
    return re.sub(r'(href="https://ainu\.systems/papers/[\w-]+/)"', r'\1en/"', h)


if __name__ == '__main__':
    for n in ('circularidade', 'urss', 'indice-narayama'):
        h = (SAIDA / n / 'index.html').read_text(encoding='utf-8'); falta = []
        estilo = re.search(r'<style>.*?</style>', h, re.S).group(0); h = h.replace(estilo, '@@ESTILO@@')
        for a, b in META.items(): h = h.replace(f'content="{a}"', f'content="{b}"')
        h = ''.join(p if p.startswith('<') or p == '@@ESTILO@@' else traduz(p, falta) for p in re.split(r'(<[^>]+>|@@ESTILO@@)', h))
        h = re.sub(r' (aria-label|role)="[^"]*"', '', h).replace('<html lang="pt">', '<html lang="en">').replace('@@ESTILO@@', estilo)
        (SAIDA / n / 'en').mkdir(exist_ok=True); gravar(SAIDA / n / 'en' / 'index.html', links(h), encoding='utf-8')
        print(n, 'sem tradução:', falta)
