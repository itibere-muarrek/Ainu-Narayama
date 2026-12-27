"""
Seção "Contribuição entre gerações" da página inicial do ainu.systems: três posições do ciclo (com os Estruturadores divididos em
URSS com filhos e adultos sem filhos), setas com o que cada uma entrega aos Descendentes e aos Ascendentes, a conta por adulto e o
casal com a fecundidade de cada país. Inclui o quadro "Quem paga o consumo dos Descendentes", com os quatro países juntos.

O desenho (CSS, HTML e o renderizador em JavaScript) fica no próprio landing/ainu-systems/index.html. Este script só alimenta:

  1) os valores: calculados por src/contas_coorte.py, gravados no JSON entre <!-- CG-DATA-BEGIN --> e <!-- CG-DATA-END -->;
  2) os textos em 9 idiomas: reescreve as chaves marcadas com "// CG" no dicionário i18n da página.

Como usar: depois de regenerar data/contas_coorte/base.json (ou de mudar um texto abaixo), rode  python scripts/gerar_coortes_landing.py .
É idempotente. Texto da pergunta: do autor (só correções de digitação). Traduções feitas por IA, sem revisão nativa, como no resto
da landing (aviso ai_translation_note).
"""

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src import contas_coorte as C  # noqa: E402

PAGINA = RAIZ / "site_ainu" / "home_base.html"  # fonte; depois rode scripts/site_ainu/montar_site.py
IDIOMAS = ["pt", "en", "es", "fr", "ko", "it", "zh", "ja", "fi"]
ORDEM = ["ITA", "KOR", "JPN", "CRI"]
ISO2 = {"ITA": "IT", "KOR": "KR", "JPN": "JP", "CRI": "CR"}


def dados() -> dict:
    paises = []
    for iso in ORDEM:
        f = C.ficha_publica(iso)
        c = C.casal(iso)
        un = C.UNIDADE[iso]
        tem_cuidado = iso in C.COM_HORAS
        horas = C.casal_salario_proprio(iso)["horas"] if tem_cuidado else None
        casal = dict(
            tft=C.TFT[iso], renda=c["renda"] * un, total=c["base"] * un, dinheiro=c["din"] * un,
            cuidado=((c["horas"] or 0) + (c["idosos"] or 0)) * un if tem_cuidado else None, horas=horas,
            pct=100 * c["base"] / c["renda"], hoje=None if c["hoje"] is None else c["hoje"] * un,
            retorno=c["simetria"] * un, retorno_mes=c["simetria_mes"] * un,
        )
        d, a = C.cortes(iso)
        paises.append(dict(iso=iso, iso2=ISO2[iso], ano=f["ano"], moeda=f["moeda"], corte_d=d, corte_a=a,
                           com_filhos=f["parcela_com_filhos"], posicoes=f["posicoes"], fluxos=f["fluxos"], adulto=f["adulto"], casal=casal,
                           quem_paga=C.quem_paga(iso)))
    return {"rho": C.RHO, "paises": paises}


def arredondar(x):
    if isinstance(x, dict):
        return {k: arredondar(v) for k, v in x.items()}
    if isinstance(x, list):
        return [arredondar(v) for v in x]
    if isinstance(x, float):
        return float(f"{x:.6g}")
    return x


# --------------------------------------------------------------------------- textos (9 idiomas)
CHAVES = (
    "eyebrow title urss tabs ano d e u s a idade_d idade_e idade_a pop renda do_total consumo do_consumo recebe paga saldo saldo_nota "
    "emp emp_pp nd fluxos fluxos_nota familia impostos cuidado horas cuidado_nd total adulto_t adulto adulto_h adulto_hnd casal_t "
    "casal_sub casal_poe casal_din casal_cuid casal_cuid_nd casal_pct casal_hoje casal_ret casal_ret_sub casal_mes mais m1 m2 m3 "
    "notas n_idades n_sim n_imp n_cuid n_emp n_casal n_nd fontes"
).split()

TEXTOS = {
"pt": [
 "Contribuição entre gerações",
 "Quanto é a contribuição dos adultos que criam filhos, dos adultos avulsos (sem filhos) e dos ascendentes (idosos) no agregado da economia em relação a compartilhar seu trabalho com toda a sociedade, em especial com as futuras gerações? Quanto uma URSS contribui para o desenvolvimento social e econômico de sua sociedade e quanto recebe de retorno desse investimento?",
 "URSS: Unidade de Reprodução Social Sustentável. Em “URSS com filhos” estão os adultos que têm ou tiveram filhos.",
 "País", "Totais por ano · contas de {ano}",
 "Descendentes", "Estruturadores", "URSS com filhos", "Adultos sem filhos", "Ascendentes",
 "0 a {x} anos", "{x} a {y} anos", "{x} anos ou mais",
 "{p} da população", "Ganham com trabalho", "{p} do total", "Consomem", "{p} do consumo",
 "Recebem do Estado (dinheiro e serviços)", "Pagam ao Estado", "Saldo com o Estado", "+ recebe mais do que paga; − paga mais do que recebe",
 "Empregos que o consumo sustenta*", "{v} por pessoa", "n/d",
 "Quem entrega a quem, por ano", "Quanto mais grossa a seta, maior o total.",
 "família", "impostos", "cuidado sem pagamento", "{h} horas", "cuidado sem pagamento: n/d", "total",
 "Por adulto e por ano",
 "De cada 100 que ganha com o trabalho, vão para Descendentes e Ascendentes, em dinheiro da família e impostos: <strong>{u}</strong> na URSS com filhos e <strong>{s}</strong> no adulto sem filhos.",
 "Além disso, em cuidado sem pagamento: <strong>{hu} horas</strong> (≈ {vu}) por adulto da URSS com filhos e <strong>{hs} horas</strong> (≈ {vs}) por adulto sem filhos.",
 "Cuidado sem pagamento: n/d neste país.",
 "O casal e o retorno do investimento",
 "Dois Estruturadores com a fecundidade do país ({tft} filho por mulher), por ano",
 "O casal põe", "{v} em dinheiro nos filhos", "{v} em cuidado sem pagamento ({h} horas)", "cuidado sem pagamento: n/d (só o dinheiro)",
 "{p} da renda do casal", "Hoje recebe em dinheiro para a família", "Retorno de simetria",
 "{r} do que o casal põe, a devolver pelo Estado", "{v} por mês",
 "Nas páginas internas (colaboradores), por país",
 "URSS com 1, 2 e 3 filhos: renda, gasto, horas e empregos", "Adulto avulso e dupla sem filhos", "Idoso avulso, contas por coorte e qualidade de vida",
 "Como ler: fontes, simulações e limites",
 "Faixas de idade: Itália, Coreia do Sul e Costa Rica, 0 a 22, 23 a 60 e 61 ou mais; Japão, 0 a 24, 25 a 62 e 63 ou mais. Contas: Itália 2023, Coreia do Sul 2024, Japão 2019, Costa Rica 2013.",
 "Simulado: a divisão dos Estruturadores em com e sem filhos usa a parcela que teve filho (Itália 77%, Coreia do Sul 87%, Japão 72%, Costa Rica 86%), com a mesma renda, tributos e recebimentos por pessoa; o dinheiro da família para os Descendentes sai da URSS com filhos.",
 "Impostos nas setas: o que Descendentes e Ascendentes recebem do Estado, financiado na proporção dos tributos de cada grupo. Não aparecem o que um grupo financia para si mesmo nem o que os tributos dos Descendentes financiam para os Ascendentes. Na Coreia do Sul as transferências são publicadas em saldo, e “recebem” e “pagam” ficam n/d.",
 "Cuidado sem pagamento: Itália, horas de 2014 (ISTAT) a € 7,45 por hora; a parte dos Ascendentes é o cuidado a adultos e dependentes que moram juntos. Coreia do Sul, contas de transferências de tempo de 2024, com horas derivadas do valor em won; o cuidado dado pelos Estruturadores é atribuído à URSS com filhos. Japão (conta oficial de 2021) e Costa Rica (Banco Central e pesquisa de uso do tempo de 2022): só o cuidado dos filhos, levado ao ano das contas pelo número de crianças e pelos preços e atribuído à URSS com filhos; cuidado a idosos: n/d.",
 "* Empregos: estimativa do que o consumo de cada grupo sustenta em um ano (OCDE, ICIO 2019, e ILOSTAT), sem separar diretos e indiretos (NR). Não são vagas novas.",
 "Retorno de simetria: 0,75 (faixa de 0,65 a 0,85) do que o casal põe em dinheiro e em cuidado. “Hoje recebe” é só a transferência em dinheiro para a família registrada nas contas (no Japão, o abono infantil); educação e saúde vão à criança e não entram.",
 "n/d: a fonte não publica o valor. 0: zero em saldo ou por suposição.",
 "Fontes: ",
],
"en": [
 "Contribution between generations",
 "How much do adults who raise children, single adults (without children) and ascendants (older people) contribute to the economy as a whole by sharing their work with all of society, especially with future generations? How much does a URSS contribute to the social and economic development of its society, and how much does it get back from that investment?",
 "URSS: Sustainable Social Reproduction Unit. “URSS with children” covers adults who have or have had children.",
 "Country", "Totals per year · {ano} accounts",
 "Descendants", "Structurers", "URSS with children", "Adults without children", "Ascendants",
 "ages 0 to {x}", "ages {x} to {y}", "{x} and over",
 "{p} of the population", "Earn from work", "{p} of the total", "Consume", "{p} of consumption",
 "Receive from the State (cash and services)", "Pay to the State", "Balance with the State", "+ receives more than it pays; − pays more than it receives",
 "Jobs sustained by consumption*", "{v} per person", "n/a",
 "Who gives to whom, per year", "The thicker the arrow, the larger the total.",
 "family", "taxes", "unpaid care", "{h} hours", "unpaid care: n/a", "total",
 "Per adult per year",
 "Of every 100 earned from work, what goes to Descendants and Ascendants as family money and taxes: <strong>{u}</strong> in the URSS with children and <strong>{s}</strong> for the adult without children.",
 "On top of that, in unpaid care: <strong>{hu} hours</strong> (≈ {vu}) per adult in the URSS with children and <strong>{hs} hours</strong> (≈ {vs}) per adult without children.",
 "Unpaid care: n/a for this country.",
 "The couple and the return on the investment",
 "Two Structurers at the country's fertility rate ({tft} children per woman), per year",
 "The couple puts in", "{v} in money for the children", "{v} in unpaid care ({h} hours)", "unpaid care: n/a (money only)",
 "{p} of the couple's income", "Receives today as family cash", "Symmetry return",
 "{r} of what the couple puts in, to be returned by the State", "{v} per month",
 "In the internal pages (collaborators), by country",
 "URSS with 1, 2 and 3 children: income, spending, hours and jobs", "Single adult and couple without children", "Older person living alone, accounts by cohort and quality of life",
 "How to read: sources, simulations and limits",
 "Age groups: Italy, South Korea and Costa Rica, 0–22, 23–60 and 61 and over; Japan, 0–24, 25–62 and 63 and over. Accounts: Italy 2023, South Korea 2024, Japan 2019, Costa Rica 2013.",
 "Simulated: Structurers are split into with and without children using the share that had a child (Italy 77%, South Korea 87%, Japan 72%, Costa Rica 86%), with the same income, taxes and receipts per person; family money for Descendants comes from the URSS with children.",
 "Taxes in the arrows: what Descendants and Ascendants receive from the State, financed in proportion to each group's taxes. Not shown: what a group finances for itself and what the Descendants' taxes finance for the Ascendants. South Korea publishes transfers as balances, so “receive” and “pay” are n/a.",
 "Unpaid care: Italy, 2014 hours (ISTAT) at €7.45 per hour; the Ascendants' part is care for adults and dependants living in the same home. South Korea, 2024 time transfer accounts, with hours derived from the value in won; care given by Structurers is assigned to the URSS with children. Japan (official account, 2021) and Costa Rica (Central Bank and time-use survey, 2022): childcare only, brought to the account year by the number of children and by prices, and assigned to the URSS with children; care of older people: n/a.",
 "* Jobs: estimate of what each group's consumption sustains in a year (OECD ICIO 2019 and ILOSTAT), direct and indirect not separated (NR). These are not new vacancies.",
 "Symmetry return: 0.75 (range 0.65 to 0.85) of what the couple puts in as money and care. “Receives today” is only the family cash transfer recorded in the accounts (in Japan, the child allowance); education and health go to the child and are not counted.",
 "n/a: the source does not publish the figure. 0: zero as a balance or by assumption.",
 "Sources: ",
],
"es": [
 "Contribución entre generaciones",
 "¿Cuál es la contribución de los adultos que crían hijos, de los adultos solos (sin hijos) y de los ascendientes (mayores) al conjunto de la economía al compartir su trabajo con toda la sociedad, en especial con las generaciones futuras? ¿Cuánto contribuye una URSS al desarrollo social y económico de su sociedad y cuánto recibe de retorno por esa inversión?",
 "URSS: Unidad de Reproducción Social Sostenible. En “URSS con hijos” están los adultos que tienen o han tenido hijos.",
 "País", "Totales por año · cuentas de {ano}",
 "Descendientes", "Estructuradores", "URSS con hijos", "Adultos sin hijos", "Ascendientes",
 "0 a {x} años", "{x} a {y} años", "{x} años o más",
 "{p} de la población", "Ganan con su trabajo", "{p} del total", "Consumen", "{p} del consumo",
 "Reciben del Estado (dinero y servicios)", "Pagan al Estado", "Saldo con el Estado", "+ recibe más de lo que paga; − paga más de lo que recibe",
 "Empleos que sostiene el consumo*", "{v} por persona", "n/d",
 "Quién entrega a quién, por año", "Cuanto más gruesa la flecha, mayor el total.",
 "familia", "impuestos", "cuidado no remunerado", "{h} horas", "cuidado no remunerado: n/d", "total",
 "Por adulto y por año",
 "De cada 100 que gana con su trabajo, van a Descendientes y Ascendientes, en dinero de la familia e impuestos: <strong>{u}</strong> en la URSS con hijos y <strong>{s}</strong> en el adulto sin hijos.",
 "Además, en cuidado no remunerado: <strong>{hu} horas</strong> (≈ {vu}) por adulto de la URSS con hijos y <strong>{hs} horas</strong> (≈ {vs}) por adulto sin hijos.",
 "Cuidado no remunerado: n/d en este país.",
 "La pareja y el retorno de la inversión",
 "Dos Estructuradores con la fecundidad del país ({tft} hijos por mujer), por año",
 "La pareja pone", "{v} en dinero para los hijos", "{v} en cuidado no remunerado ({h} horas)", "cuidado no remunerado: n/d (solo el dinero)",
 "{p} de los ingresos de la pareja", "Hoy recibe en dinero para la familia", "Retorno de simetría",
 "{r} de lo que pone la pareja, a devolver por el Estado", "{v} por mes",
 "En las páginas internas (colaboradores), por país",
 "URSS con 1, 2 y 3 hijos: ingresos, gasto, horas y empleos", "Adulto solo y pareja sin hijos", "Mayor que vive solo, cuentas por cohorte y calidad de vida",
 "Cómo leer: fuentes, simulaciones y límites",
 "Edades: Italia, Corea del Sur y Costa Rica, 0 a 22, 23 a 60 y 61 o más; Japón, 0 a 24, 25 a 62 y 63 o más. Cuentas: Italia 2023, Corea del Sur 2024, Japón 2019, Costa Rica 2013.",
 "Simulado: la división de los Estructuradores entre con y sin hijos usa la parte que tuvo un hijo (Italia 77%, Corea del Sur 87%, Japón 72%, Costa Rica 86%), con los mismos ingresos, impuestos y percepciones por persona; el dinero familiar para los Descendientes sale de la URSS con hijos.",
 "Impuestos en las flechas: lo que Descendientes y Ascendientes reciben del Estado, financiado en proporción a los impuestos de cada grupo. No aparecen lo que un grupo financia para sí mismo ni lo que los impuestos de los Descendientes financian para los Ascendientes. Corea del Sur publica las transferencias en saldo, y “reciben” y “pagan” quedan n/d.",
 "Cuidado no remunerado: Italia, horas de 2014 (ISTAT) a € 7,45 por hora; la parte de los Ascendientes es el cuidado a adultos y dependientes del mismo hogar. Corea del Sur, cuentas de transferencias de tiempo de 2024, con horas derivadas del valor en wones; el cuidado que dan los Estructuradores se atribuye a la URSS con hijos. Japón (cuenta oficial de 2021) y Costa Rica (Banco Central y encuesta de uso del tiempo de 2022): solo el cuidado de los hijos, llevado al año de las cuentas por el número de niños y los precios y atribuido a la URSS con hijos; cuidado a mayores: n/d.",
 "* Empleos: estimación de lo que el consumo de cada grupo sostiene en un año (OCDE, ICIO 2019, e ILOSTAT), sin separar directos e indirectos (NR). No son vacantes nuevas.",
 "Retorno de simetría: 0,75 (rango 0,65 a 0,85) de lo que la pareja pone en dinero y cuidado. “Hoy recibe” es solo la transferencia en dinero a la familia registrada en las cuentas (en Japón, la asignación infantil); educación y salud van al niño y no se cuentan.",
 "n/d: la fuente no publica el valor. 0: cero en saldo o por supuesto.",
 "Fuentes: ",
],
"fr": [
 "Contribution entre générations",
 "Quelle est la contribution des adultes qui élèvent des enfants, des adultes seuls (sans enfants) et des ascendants (personnes âgées) à l’ensemble de l’économie lorsqu’ils partagent leur travail avec toute la société, en particulier avec les générations futures ? Combien une URSS contribue-t-elle au développement social et économique de sa société, et combien reçoit-elle en retour de cet investissement ?",
 "URSS : Unité de Reproduction Sociale Durable. « URSS avec enfants » désigne les adultes qui ont ou ont eu des enfants.",
 "Pays", "Totaux par an · comptes {ano}",
 "Descendants", "Structurateurs", "URSS avec enfants", "Adultes sans enfants", "Ascendants",
 "de 0 à {x} ans", "de {x} à {y} ans", "{x} ans ou plus",
 "{p} de la population", "Gagnent par leur travail", "{p} du total", "Consomment", "{p} de la consommation",
 "Reçoivent de l’État (argent et services)", "Paient à l’État", "Solde avec l’État", "+ reçoit plus qu’il ne paie ; − paie plus qu’il ne reçoit",
 "Emplois soutenus par la consommation*", "{v} par personne", "n/d",
 "Qui donne à qui, par an", "Plus la flèche est épaisse, plus le total est élevé.",
 "famille", "impôts", "soins non rémunérés", "{h} heures", "soins non rémunérés : n/d", "total",
 "Par adulte et par an",
 "Sur 100 gagnés par le travail, vont aux Descendants et aux Ascendants, en argent familial et en impôts : <strong>{u}</strong> dans l’URSS avec enfants et <strong>{s}</strong> chez l’adulte sans enfants.",
 "En plus, en soins non rémunérés : <strong>{hu} heures</strong> (≈ {vu}) par adulte de l’URSS avec enfants et <strong>{hs} heures</strong> (≈ {vs}) par adulte sans enfants.",
 "Soins non rémunérés : n/d pour ce pays.",
 "Le couple et le retour sur l’investissement",
 "Deux Structurateurs avec la fécondité du pays ({tft} enfant par femme), par an",
 "Le couple apporte", "{v} en argent pour les enfants", "{v} en soins non rémunérés ({h} heures)", "soins non rémunérés : n/d (argent seul)",
 "{p} du revenu du couple", "Reçoit aujourd’hui en argent pour la famille", "Retour de symétrie",
 "{r} de ce qu’apporte le couple, à restituer par l’État", "{v} par mois",
 "Dans les pages internes (collaborateurs), par pays",
 "URSS avec 1, 2 et 3 enfants : revenu, dépense, heures et emplois", "Adulte seul et couple sans enfants", "Personne âgée vivant seule, comptes par cohorte et qualité de vie",
 "Comment lire : sources, simulations et limites",
 "Âges : Italie, Corée du Sud et Costa Rica, 0 à 22, 23 à 60 et 61 ans ou plus ; Japon, 0 à 24, 25 à 62 et 63 ans ou plus. Comptes : Italie 2023, Corée du Sud 2024, Japon 2019, Costa Rica 2013.",
 "Simulé : la division des Structurateurs entre avec et sans enfants utilise la part ayant eu un enfant (Italie 77 %, Corée du Sud 87 %, Japon 72 %, Costa Rica 86 %), avec le même revenu, les mêmes impôts et les mêmes prestations par personne ; l’argent familial destiné aux Descendants vient de l’URSS avec enfants.",
 "Impôts dans les flèches : ce que Descendants et Ascendants reçoivent de l’État, financé au prorata des impôts de chaque groupe. N’apparaissent ni ce qu’un groupe finance pour lui-même ni ce que les impôts des Descendants financent pour les Ascendants. La Corée du Sud publie les transferts en solde ; « reçoivent » et « paient » restent n/d.",
 "Soins non rémunérés : Italie, heures de 2014 (ISTAT) à 7,45 € l’heure ; la part des Ascendants correspond aux soins aux adultes et dépendants du même foyer. Corée du Sud, comptes de transferts de temps 2024, heures dérivées de la valeur en wons ; les soins donnés par les Structurateurs sont attribués à l’URSS avec enfants. Japon (compte officiel de 2021) et Costa Rica (Banque centrale et enquête emploi du temps de 2022) : seulement les soins aux enfants, ramenés à l’année des comptes par le nombre d’enfants et les prix et attribués à l’URSS avec enfants ; soins aux personnes âgées : n/d.",
 "* Emplois : estimation de ce que la consommation de chaque groupe soutient en un an (OCDE, ICIO 2019, et ILOSTAT), sans séparer directs et indirects (NR). Ce ne sont pas des postes nouveaux.",
 "Retour de symétrie : 0,75 (intervalle 0,65 à 0,85) de ce que le couple apporte en argent et en soins. « Reçoit aujourd’hui » ne couvre que le transfert en argent à la famille inscrit dans les comptes (au Japon, l’allocation pour enfant) ; éducation et santé vont à l’enfant et ne sont pas comptées.",
 "n/d : la source ne publie pas la valeur. 0 : zéro en solde ou par hypothèse.",
 "Sources : ",
],
"ko": [
 "세대 간 기여",
 "자녀를 키우는 성인, 자녀가 없는 성인, 그리고 선세대(노인)는 자신의 노동을 사회 전체, 특히 미래 세대와 나눔으로써 경제 전체에 얼마나 기여하는가? URSS는 사회의 사회·경제 발전에 얼마나 기여하며, 그 투자에서 얼마를 돌려받는가?",
 "URSS: 지속가능한 사회적 재생산 단위. ‘자녀 있는 URSS’는 자녀가 있거나 있었던 성인입니다.",
 "국가", "연간 합계 · {ano}년 계정",
 "후속 세대", "구조 형성 세대", "자녀 있는 URSS", "자녀 없는 성인", "선세대",
 "0~{x}세", "{x}~{y}세", "{x}세 이상",
 "인구의 {p}", "노동으로 버는 소득", "전체의 {p}", "소비", "소비의 {p}",
 "국가에서 받음 (현금과 서비스)", "국가에 냄", "국가와의 수지", "+ 낸 것보다 많이 받음, − 받은 것보다 많이 냄",
 "소비가 지탱하는 일자리*", "1인당 {v}", "자료 없음",
 "누가 누구에게 주는가 (연간)", "화살표가 굵을수록 합계가 큽니다.",
 "가족", "세금", "무급 돌봄", "{h}시간", "무급 돌봄: 자료 없음", "합계",
 "성인 1인당 연간",
 "노동으로 번 100 가운데 가족의 돈과 세금으로 후속 세대와 선세대에게 가는 몫: 자녀 있는 URSS <strong>{u}</strong>, 자녀 없는 성인 <strong>{s}</strong>.",
 "여기에 무급 돌봄이 더해집니다: 자녀 있는 URSS 성인 1인당 <strong>{hu}시간</strong> (≈ {vu}), 자녀 없는 성인 1인당 <strong>{hs}시간</strong> (≈ {vs}).",
 "무급 돌봄: 이 나라는 자료 없음.",
 "부부와 투자에 대한 환원",
 "국가의 출산율(여성 1명당 {tft}명)을 적용한 구조 형성 세대 두 사람, 연간",
 "부부가 투입하는 것", "자녀에게 돈 {v}", "무급 돌봄 {v} ({h}시간)", "무급 돌봄: 자료 없음 (돈만)",
 "부부 소득의 {p}", "현재 가족 현금으로 받는 것", "대칭 환원",
 "부부 투입분의 {r}, 국가가 돌려주어야 할 몫", "월 {v}",
 "내부 페이지(협력 연구자), 국가별",
 "자녀 1·2·3명의 URSS: 소득, 지출, 시간, 일자리", "1인 성인과 자녀 없는 부부", "혼자 사는 노인, 코호트별 계정, 삶의 질",
 "읽는 법: 출처, 모의 추정, 한계",
 "연령 구분: 이탈리아·한국·코스타리카는 0~22세, 23~60세, 61세 이상; 일본은 0~24세, 25~62세, 63세 이상. 계정: 이탈리아 2023, 한국 2024, 일본 2019, 코스타리카 2013.",
 "모의 추정: 구조 형성 세대를 자녀 유무로 나눌 때 자녀를 가진 비율(이탈리아 77%, 한국 87%, 일본 72%, 코스타리카 86%)을 쓰며, 1인당 소득·세금·수령액은 같다고 가정합니다. 후속 세대에게 가는 가족의 돈은 자녀 있는 URSS에서 나옵니다.",
 "화살표의 세금: 후속 세대와 선세대가 국가에서 받는 것을 각 집단의 납세 비율대로 부담한 것으로 계산합니다. 한 집단이 자기 자신을 위해 부담하는 몫과 후속 세대의 세금이 선세대를 위해 부담하는 몫은 표시하지 않습니다. 한국은 이전을 순액으로 발표하므로 ‘받음’과 ‘냄’은 자료 없음입니다.",
 "무급 돌봄: 이탈리아는 2014년 시간(ISTAT)을 시간당 €7.45로 평가하며, 선세대 몫은 함께 사는 성인·피부양자 돌봄입니다. 한국은 2024년 시간이전계정이며 시간은 원화 가치에서 도출했으며, 구조 형성 세대가 제공한 돌봄은 자녀 있는 URSS에 귀속합니다. 일본(2021년 공식 계정)과 코스타리카(2022년 중앙은행 및 생활시간조사): 자녀 돌봄만 포함하며, 아동 수와 물가로 계정 연도에 맞추고 자녀 있는 URSS에 귀속합니다. 노인 돌봄: 자료 없음.",
 "* 일자리: 각 집단의 소비가 1년 동안 지탱하는 일자리 추정치(OECD ICIO 2019, ILOSTAT). 직접·간접을 구분하지 않습니다(NR). 새 일자리가 아닙니다.",
 "대칭 환원: 부부가 돈과 돌봄으로 투입한 것의 0.75(범위 0.65~0.85). ‘현재 받는 것’은 계정에 기록된 가족 현금 이전(일본은 아동수당)만이며, 아이에게 가는 교육·보건은 제외합니다.",
 "자료 없음: 출처가 값을 발표하지 않음. 0: 순액 또는 가정에 따른 0.",
 "출처: ",
],
"it": [
 "Contributo tra generazioni",
 "Qual è il contributo degli adulti che crescono figli, degli adulti singoli (senza figli) e degli ascendenti (anziani) all’insieme dell’economia nel condividere il proprio lavoro con tutta la società, in particolare con le generazioni future? Quanto contribuisce una URSS allo sviluppo sociale ed economico della sua società e quanto riceve in ritorno da questo investimento?",
 "URSS: Unità di Riproduzione Sociale Sostenibile. In “URSS con figli” rientrano gli adulti che hanno o hanno avuto figli.",
 "Paese", "Totali annui · conti {ano}",
 "Discendenti", "Strutturatori", "URSS con figli", "Adulti senza figli", "Ascendenti",
 "da 0 a {x} anni", "da {x} a {y} anni", "{x} anni e più",
 "{p} della popolazione", "Guadagnano con il lavoro", "{p} del totale", "Consumano", "{p} dei consumi",
 "Ricevono dallo Stato (denaro e servizi)", "Pagano allo Stato", "Saldo con lo Stato", "+ riceve più di quanto paga; − paga più di quanto riceve",
 "Posti di lavoro sostenuti dai consumi*", "{v} per persona", "n/d",
 "Chi dà a chi, ogni anno", "Più la freccia è spessa, maggiore è il totale.",
 "famiglia", "imposte", "cura non retribuita", "{h} ore", "cura non retribuita: n/d", "totale",
 "Per adulto e per anno",
 "Su 100 guadagnati con il lavoro, vanno a Discendenti e Ascendenti, come denaro familiare e imposte: <strong>{u}</strong> nella URSS con figli e <strong>{s}</strong> per l’adulto senza figli.",
 "Inoltre, in cura non retribuita: <strong>{hu} ore</strong> (≈ {vu}) per adulto della URSS con figli e <strong>{hs} ore</strong> (≈ {vs}) per adulto senza figli.",
 "Cura non retribuita: n/d per questo paese.",
 "La coppia e il ritorno dell’investimento",
 "Due Strutturatori con la fecondità del paese ({tft} figli per donna), all’anno",
 "La coppia mette", "{v} in denaro per i figli", "{v} in cura non retribuita ({h} ore)", "cura non retribuita: n/d (solo denaro)",
 "{p} del reddito della coppia", "Oggi riceve in denaro per la famiglia", "Ritorno di simmetria",
 "{r} di ciò che la coppia mette, da restituire da parte dello Stato", "{v} al mese",
 "Nelle pagine interne (collaboratori), per paese",
 "URSS con 1, 2 e 3 figli: reddito, spesa, ore e posti di lavoro", "Adulto singolo e coppia senza figli", "Anziano solo, conti per coorte e qualità della vita",
 "Come leggere: fonti, simulazioni e limiti",
 "Età: Italia, Corea del Sud e Costa Rica, 0–22, 23–60 e 61 e più; Giappone, 0–24, 25–62 e 63 e più. Conti: Italia 2023, Corea del Sud 2024, Giappone 2019, Costa Rica 2013.",
 "Simulato: la divisione degli Strutturatori tra con e senza figli usa la quota che ha avuto un figlio (Italia 77%, Corea del Sud 87%, Giappone 72%, Costa Rica 86%), con gli stessi redditi, imposte e prestazioni per persona; il denaro familiare ai Discendenti esce dalla URSS con figli.",
 "Imposte nelle frecce: ciò che Discendenti e Ascendenti ricevono dallo Stato, finanziato in proporzione alle imposte di ogni gruppo. Non compaiono ciò che un gruppo finanzia per sé né ciò che le imposte dei Discendenti finanziano per gli Ascendenti. La Corea del Sud pubblica i trasferimenti in saldo, quindi “ricevono” e “pagano” restano n/d.",
 "Cura non retribuita: Italia, ore del 2014 (ISTAT) a € 7,45 l’ora; la parte degli Ascendenti è la cura di adulti e non autosufficienti conviventi. Corea del Sud, conti dei trasferimenti di tempo 2024, con ore derivate dal valore in won; la cura prestata dagli Strutturatori è attribuita alla URSS con figli. Giappone (conto ufficiale del 2021) e Costa Rica (Banca centrale e indagine sull’uso del tempo del 2022): solo la cura dei figli, riportata all’anno dei conti con il numero di bambini e i prezzi e attribuita alla URSS con figli; cura degli anziani: n/d.",
 "* Posti di lavoro: stima di quanto i consumi di ogni gruppo sostengono in un anno (OCSE, ICIO 2019, e ILOSTAT), senza separare diretti e indiretti (NR). Non sono posti nuovi.",
 "Ritorno di simmetria: 0,75 (intervallo 0,65–0,85) di ciò che la coppia mette in denaro e cura. “Oggi riceve” è solo il trasferimento in denaro alla famiglia registrato nei conti (in Giappone, l’assegno per i figli); istruzione e sanità vanno al bambino e non sono contate.",
 "n/d: la fonte non pubblica il valore. 0: zero in saldo o per ipotesi.",
 "Fonti: ",
],
"zh": [
 "代际贡献",
 "养育子女的成年人、无子女的单身成年人和长辈（老年人），在把自己的劳动分享给全社会、尤其是分享给后代时，对整个经济的贡献有多大？一个URSS对所在社会的社会与经济发展贡献多少，又从这项投资中得到多少回报？",
 "URSS：可持续社会再生产单元。“有子女的URSS”指现在有或曾经有子女的成年人。",
 "国家", "年度总额 · {ano}年账户",
 "后代", "结构建设者", "有子女的URSS", "无子女成年人", "长辈",
 "0–{x}岁", "{x}–{y}岁", "{x}岁及以上",
 "占人口{p}", "劳动收入", "占总额{p}", "消费", "占消费{p}",
 "从国家获得（现金和服务）", "向国家缴纳", "与国家的收支差额", "+ 获得多于缴纳；− 缴纳多于获得",
 "消费支撑的就业*", "人均{v}", "无数据",
 "谁给了谁（每年）", "箭头越粗，总额越大。",
 "家庭", "税收", "无偿照料", "{h}小时", "无偿照料：无数据", "合计",
 "每个成年人每年",
 "劳动收入每100中，以家庭资金和税收形式流向后代与长辈的部分：有子女的URSS为<strong>{u}</strong>，无子女成年人为<strong>{s}</strong>。",
 "此外还有无偿照料：有子女的URSS成年人人均<strong>{hu}小时</strong>（≈ {vu}），无子女成年人人均<strong>{hs}小时</strong>（≈ {vs}）。",
 "无偿照料：该国无数据。",
 "夫妇与投资回报",
 "两名结构建设者，按该国生育率（每名妇女{tft}个子女），每年",
 "夫妇投入", "用于子女的资金{v}", "无偿照料{v}（{h}小时）", "无偿照料：无数据（仅资金）",
 "占夫妇收入{p}", "目前以家庭现金形式获得", "对称回报",
 "夫妇投入的{r}，应由国家返还", "每月{v}",
 "内部页面（协作者），按国家",
 "有1、2、3个子女的URSS：收入、支出、时间和就业", "单身成年人与无子女夫妇", "独居老人、队列账户与生活质量",
 "阅读说明：来源、模拟与局限",
 "年龄分组：意大利、韩国和哥斯达黎加为0–22岁、23–60岁、61岁及以上；日本为0–24岁、25–62岁、63岁及以上。账户年份：意大利2023，韩国2024，日本2019，哥斯达黎加2013。",
 "模拟：结构建设者按生育过子女的比例划分为有子女和无子女（意大利77%、韩国87%、日本72%、哥斯达黎加86%），假设人均收入、税收和所得相同；流向后代的家庭资金来自有子女的URSS。",
 "箭头中的税收：后代和长辈从国家获得的部分，按各群体纳税比例分担。不显示一个群体为自身出资的部分，以及后代纳税为长辈出资的部分。韩国以差额公布转移数据，因此“获得”和“缴纳”为无数据。",
 "无偿照料：意大利采用2014年时间数据（ISTAT），按每小时€7.45估值；长辈部分为对同住成年人和需照护者的照料。韩国采用2024年时间转移账户，小时数由韩元价值推算；结构建设者提供的照料归于有子女的URSS。日本（2021年官方账户）和哥斯达黎加（2022年中央银行及时间利用调查）：仅含子女照料，按儿童人数和物价调整至账户年份，并归于有子女的URSS；老年人照料：无数据。",
 "* 就业：各群体消费一年内支撑的就业估计（经合组织ICIO 2019与ILOSTAT），不区分直接与间接（NR）。并非新增岗位。",
 "对称回报：夫妇以资金和照料投入部分的0.75（区间0.65–0.85）。“目前获得”仅指账户中记录的家庭现金转移（日本为儿童津贴）；流向儿童的教育和卫生不计入。",
 "无数据：来源未公布该值。0：差额为零或按假设为零。",
 "来源：",
],
"ja": [
 "世代間の貢献",
 "子を育てる大人、子のいない単身の大人、そして上の世代（高齢者）は、自らの労働を社会全体、とりわけ将来世代と分かち合うことで、経済全体にどれだけ貢献しているのか。URSSは社会の社会的・経済的発展にどれだけ貢献し、その投資からどれだけの見返りを受けているのか。",
 "URSS：持続可能な社会的再生産単位。「子のいるURSS」は子がいる、またはいた大人を指します。",
 "国", "年間総額 · {ano}年の勘定",
 "次世代", "構築世代", "子のいるURSS", "子のいない大人", "上の世代",
 "0～{x}歳", "{x}～{y}歳", "{x}歳以上",
 "人口の{p}", "労働で稼ぐ所得", "全体の{p}", "消費", "消費の{p}",
 "国から受け取る（現金とサービス）", "国に支払う", "国との収支", "+ 支払うより多く受け取る、− 受け取るより多く支払う",
 "消費が支える雇用*", "1人当たり{v}", "データなし",
 "誰が誰に渡すか（年間）", "矢印が太いほど合計が大きいことを示します。",
 "家族", "税", "無償ケア", "{h}時間", "無償ケア：データなし", "合計",
 "大人1人当たり年間",
 "労働で稼ぐ100のうち、家族のお金と税として次世代と上の世代に向かう分：子のいるURSSは<strong>{u}</strong>、子のいない大人は<strong>{s}</strong>。",
 "さらに無償ケア：子のいるURSSの大人1人当たり<strong>{hu}時間</strong>（≈ {vu}）、子のいない大人1人当たり<strong>{hs}時間</strong>（≈ {vs}）。",
 "無償ケア：この国はデータなし。",
 "夫婦と投資への見返り",
 "その国の出生率（女性1人当たり{tft}人）を当てはめた構築世代2人、年間",
 "夫婦が投じるもの", "子へのお金 {v}", "無償ケア {v}（{h}時間）", "無償ケア：データなし（お金のみ）",
 "夫婦の所得の{p}", "現在、家族向け現金として受け取る額", "対称の還元",
 "夫婦が投じる分の{r}、国が返すべき額", "月 {v}",
 "内部ページ（協力者向け）、国別",
 "子1・2・3人のURSS：所得、支出、時間、雇用", "単身の大人と子のいない夫婦", "一人暮らしの高齢者、コホート別勘定、生活の質",
 "読み方：出典、シミュレーション、限界",
 "年齢区分：イタリア・韓国・コスタリカは0～22歳、23～60歳、61歳以上、日本は0～24歳、25～62歳、63歳以上。勘定：イタリア2023、韓国2024、日本2019、コスタリカ2013。",
 "シミュレーション：構築世代の子の有無の区分には子をもった割合（イタリア77%、韓国87%、日本72%、コスタリカ86%）を用い、1人当たりの所得・税・受取は同じと仮定します。次世代への家族のお金は子のいるURSSから出ます。",
 "矢印の税：次世代と上の世代が国から受け取る分を、各グループの納税割合で負担したものとして計算します。自グループのために負担する分と、次世代の税が上の世代のために負担する分は表示しません。韓国は移転を差額で公表するため、「受け取る」「支払う」はデータなしです。",
 "無償ケア：イタリアは2014年の時間（ISTAT）を1時間€7.45で評価。上の世代の分は同居する成人・要介護者へのケアです。韓国は2024年の時間移転勘定で、時間はウォン換算額から算出し、構築世代が担うケアは子のいるURSSに帰属させます。日本（2021年の公式推計）とコスタリカ（2022年の中央銀行推計と生活時間調査）は子のケアのみで、子どもの数と物価で勘定の年に合わせ、子のいるURSSに帰属させます。高齢者へのケアはデータなし。",
 "* 雇用：各グループの消費が1年間に支える雇用の推計（OECD ICIO 2019とILOSTAT）。直接・間接は区分しません（NR）。新規の求人ではありません。",
 "対称の還元：夫婦がお金とケアで投じる分の0.75（幅0.65～0.85）。「現在受け取る額」は勘定に記録された家族向け現金移転（日本は児童手当）のみで、子に向かう教育・保健は含みません。",
 "データなし：出典が値を公表していない。0：差額がゼロ、または仮定上のゼロ。",
 "出典：",
],
"fi": [
 "Sukupolvien välinen panos",
 "Kuinka suuri on lapsia kasvattavien aikuisten, yksin elävien (lapsettomien) aikuisten ja edeltävien sukupolvien (iäkkäiden) panos koko talouteen, kun he jakavat työnsä koko yhteiskunnan, erityisesti tulevien sukupolvien, kanssa? Kuinka paljon URSS edistää yhteiskuntansa sosiaalista ja taloudellista kehitystä, ja kuinka paljon se saa tuosta sijoituksesta takaisin?",
 "URSS: kestävän sosiaalisen uusintamisen yksikkö. ”URSS, jossa on lapsia” kattaa aikuiset, joilla on tai on ollut lapsia.",
 "Maa", "Vuosisummat · vuoden {ano} tilit",
 "Jälkeläiset", "Rakentajat", "URSS, jossa on lapsia", "Lapsettomat aikuiset", "Edeltäjät",
 "0–{x}-vuotiaat", "{x}–{y}-vuotiaat", "{x} vuotta täyttäneet",
 "{p} väestöstä", "Ansaitsevat työllä", "{p} kokonaismäärästä", "Kuluttavat", "{p} kulutuksesta",
 "Saavat valtiolta (raha ja palvelut)", "Maksavat valtiolle", "Saldo valtion kanssa", "+ saa enemmän kuin maksaa; − maksaa enemmän kuin saa",
 "Kulutuksen ylläpitämät työpaikat*", "{v} henkeä kohti", "ei tietoa",
 "Kuka antaa kenelle, vuodessa", "Mitä paksumpi nuoli, sitä suurempi summa.",
 "perhe", "verot", "palkaton hoiva", "{h} tuntia", "palkaton hoiva: ei tietoa", "yhteensä",
 "Aikuista kohti vuodessa",
 "Jokaisesta työllä ansaitusta 100:sta jälkeläisille ja edeltäjille menee perheen rahana ja veroina: <strong>{u}</strong> URSS:ssa, jossa on lapsia, ja <strong>{s}</strong> lapsettomalla aikuisella.",
 "Lisäksi palkatonta hoivaa: <strong>{hu} tuntia</strong> (≈ {vu}) aikuista kohti URSS:ssa, jossa on lapsia, ja <strong>{hs} tuntia</strong> (≈ {vs}) lapsetonta aikuista kohti.",
 "Palkaton hoiva: tästä maasta ei tietoa.",
 "Pariskunta ja sijoituksen tuotto takaisin",
 "Kaksi rakentajaa maan hedelmällisyydellä ({tft} lasta naista kohti), vuodessa",
 "Pariskunta panostaa", "{v} rahaa lapsiin", "{v} palkattomana hoivana ({h} tuntia)", "palkaton hoiva: ei tietoa (vain raha)",
 "{p} pariskunnan tuloista", "Saa nykyisin perheen rahana", "Symmetriapalautus",
 "{r} pariskunnan panoksesta, valtion palautettava", "{v} kuukaudessa",
 "Sisäisillä sivuilla (yhteistyökumppanit), maittain",
 "URSS, jossa on 1, 2 tai 3 lasta: tulot, menot, tunnit ja työpaikat", "Yksin elävä aikuinen ja lapseton pari", "Yksin asuva iäkäs, kohorttitilit ja elämänlaatu",
 "Lukuohje: lähteet, simuloinnit ja rajoitukset",
 "Ikäryhmät: Italia, Etelä-Korea ja Costa Rica 0–22, 23–60 ja 61+; Japani 0–24, 25–62 ja 63+. Tilit: Italia 2023, Etelä-Korea 2024, Japani 2019, Costa Rica 2013.",
 "Simuloitu: rakentajat jaetaan lapsellisiin ja lapsettomiin lapsen saaneiden osuudella (Italia 77 %, Etelä-Korea 87 %, Japani 72 %, Costa Rica 86 %), samat tulot, verot ja saannot henkeä kohti; jälkeläisille menevä perheen raha tulee URSS:sta, jossa on lapsia.",
 "Verot nuolissa: se, mitä jälkeläiset ja edeltäjät saavat valtiolta, rahoitettuna kunkin ryhmän verojen suhteessa. Ryhmän itselleen rahoittamaa osaa eikä jälkeläisten veroilla edeltäjille rahoitettua osaa näytetä. Etelä-Korea julkaisee siirrot saldoina, joten ”saavat” ja ”maksavat” ovat ei tietoa.",
 "Palkaton hoiva: Italia, vuoden 2014 tunnit (ISTAT) hintaan 7,45 € tunnilta; edeltäjien osuus on samassa taloudessa asuvien aikuisten ja hoidettavien hoivaa. Etelä-Korea, vuoden 2024 aikasiirtotilit, tunnit johdettu won-arvosta; rakentajien antama hoiva kohdistetaan URSS:ään, jossa on lapsia. Japani (virallinen tili 2021) ja Costa Rica (keskuspankki ja ajankäyttötutkimus 2022): vain lasten hoiva, muunnettu tilivuoteen lasten määrällä ja hinnoilla ja kohdistettu URSS:ään, jossa on lapsia; ikääntyneiden hoiva: ei tietoa.",
 "* Työpaikat: arvio siitä, mitä kunkin ryhmän kulutus ylläpitää vuodessa (OECD ICIO 2019 ja ILOSTAT), suoria ja välillisiä ei eritellä (NR). Eivät ole uusia avoimia paikkoja.",
 "Symmetriapalautus: 0,75 (vaihteluväli 0,65–0,85) pariskunnan rahana ja hoivana antamasta panoksesta. ”Saa nykyisin” on vain tileihin kirjattu perheelle maksettu rahasiirto (Japanissa lapsilisä); lapselle menevät koulutus ja terveys eivät ole mukana.",
 "ei tietoa: lähde ei julkaise arvoa. 0: saldona tai oletuksena nolla.",
 "Lähteet: ",
],
}


# frase usada quando o adulto sem filhos fica com 0 hora por atribuição (Coreia do Sul)
SEM_HORAS = {
    "pt": "Além disso, em cuidado sem pagamento: <strong>{hu} horas</strong> (≈ {vu}) por adulto da URSS com filhos. Ao adulto sem filhos, nas contas deste país, não é atribuída nenhuma hora (simulado).",
    "en": "On top of that, in unpaid care: <strong>{hu} hours</strong> (≈ {vu}) per adult in the URSS with children. In this country's accounts, no hours are assigned to the adult without children (simulated).",
    "es": "Además, en cuidado no remunerado: <strong>{hu} horas</strong> (≈ {vu}) por adulto de la URSS con hijos. Al adulto sin hijos, en las cuentas de este país, no se le atribuye ninguna hora (simulado).",
    "fr": "En plus, en soins non rémunérés : <strong>{hu} heures</strong> (≈ {vu}) par adulte de l’URSS avec enfants. Dans les comptes de ce pays, aucune heure n’est attribuée à l’adulte sans enfants (simulé).",
    "ko": "여기에 무급 돌봄이 더해집니다: 자녀 있는 URSS 성인 1인당 <strong>{hu}시간</strong> (≈ {vu}). 이 나라의 계정에서 자녀 없는 성인에게 귀속되는 시간은 없습니다(모의 추정).",
    "it": "Inoltre, in cura non retribuita: <strong>{hu} ore</strong> (≈ {vu}) per adulto della URSS con figli. Nei conti di questo paese all’adulto senza figli non è attribuita alcuna ora (simulato).",
    "zh": "此外还有无偿照料：有子女的URSS成年人人均<strong>{hu}小时</strong>（≈ {vu}）。在该国账户中，无子女成年人未分配任何时间（模拟）。",
    "ja": "さらに無償ケア：子のいるURSSの大人1人当たり<strong>{hu}時間</strong>（≈ {vu}）。この国の勘定では、子のいない大人に時間は割り当てていません（シミュレーション）。",
    "fi": "Lisäksi palkatonta hoivaa: <strong>{hu} tuntia</strong> (≈ {vu}) aikuista kohti URSS:ssa, jossa on lapsia. Tämän maan tileissä lapsettomalle aikuiselle ei kohdisteta tunteja (simuloitu).",
}


# marca visível junto ao cabeçalho: a divisão com e sem filhos não é observada
DIVISAO = {"pt": "divisão com e sem filhos simulada", "en": "split with and without children is simulated",
           "es": "división con y sin hijos simulada", "fr": "répartition avec et sans enfants simulée", "ko": "자녀 유무 구분은 모의 추정",
           "it": "divisione con e senza figli simulata", "zh": "有无子女的划分为模拟", "ja": "子の有無の区分はシミュレーション",
           "fi": "jako lapsellisiin ja lapsettomiin simuloitu"}


# quadro "Quem paga o consumo dos Descendentes" (2026-12-08): uma lista por chave, na ordem de IDIOMAS
QUEM = {
    't': [
        'Quem paga o consumo dos Descendentes',
        "Who pays for the Descendants' consumption",
        'Quién paga el consumo de los Descendientes',
        'Qui paie la consommation des Descendants',
        '후속 세대의 소비는 누가 부담하는가',
        'Chi paga i consumi dei Discendenti',
        '谁为后代的消费买单',
        '次世代の消費は誰が払うのか',
        'Kuka maksaa jälkeläisten kulutuksen',
    ],
    'sub': [
        'De cada 100 consumidos, incluídos a escola e a saúde públicas',
        'Of every 100 consumed, public school and health included',
        'De cada 100 consumidos, incluidas la escuela y la salud públicas',
        'Sur 100 consommés, école et santé publiques comprises',
        '소비 100 가운데 (공교육과 공공보건 포함)',
        'Su 100 consumati, scuola e sanità pubbliche comprese',
        '每消费100中（含公立教育和公共卫生）',
        '消費100のうち（公立の学校と保健を含む）',
        'Jokaisesta kulutetusta 100:sta, julkinen koulu ja terveys mukana',
    ],
    'fam': [
        'Família',
        'Family',
        'Familia',
        'Famille',
        '가족',
        'Famiglia',
        '家庭',
        '家族',
        'Perhe',
    ],
    'est': [
        'Estado, já descontados os tributos',
        'State, net of taxes',
        'Estado, ya descontados los impuestos',
        'État, impôts déjà déduits',
        '국가 (세금을 뺀 순액)',
        'Stato, al netto delle imposte',
        '国家（扣除税收后）',
        '国（税を差し引いた後）',
        'Valtio, verot vähennettynä',
    ],
    'yl': [
        'Trabalho próprio',
        'Own work',
        'Trabajo propio',
        'Travail propre',
        '본인의 노동',
        'Lavoro proprio',
        '本人劳动',
        '本人の労働',
        'Oma työ',
    ],
    'out': [
        'Ativos e outros',
        'Assets and other',
        'Activos y otros',
        'Actifs et autres',
        '자산 및 기타',
        'Attività e altro',
        '资产及其他',
        '資産その他',
        'Varat ja muut',
    ],
    'linha': [
        '{ano}, 0 a {x} anos',
        '{ano}, ages 0 to {x}',
        '{ano}, 0 a {x} años',
        '{ano}, 0 à {x} ans',
        '{ano}년, 0~{x}세',
        '{ano}, da 0 a {x} anni',
        '{ano}年，0–{x}岁',
        '{ano}年、0～{x}歳',
        '{ano}, 0–{x}-vuotiaat',
    ],
    'tabela': [
        'Ver em tabela',
        'View as a table',
        'Ver como tabla',
        'Voir en tableau',
        '표로 보기',
        'Vedi in tabella',
        '以表格查看',
        '表で見る',
        'Näytä taulukkona',
    ],
    'nota': [
        'Os anos das contas e a faixa de idade mudam entre os países: compare as proporções com essa ressalva. Família: transferências privadas líquidas. Estado: o que a faixa recebe em dinheiro e serviços menos os tributos atribuídos a ela (Coreia do Sul: saldo publicado). Ativos e outros: o que falta para fechar 100. Somas podem não fechar por arredondamento. Fontes em “Como ler”, abaixo.',
        'Account years and age groups differ between countries: compare the proportions with that caveat. Family: net private transfers. State: what the age group receives in cash and services minus the taxes assigned to it (South Korea: published balance). Assets and other: what remains to make 100. Sums may not add up because of rounding. Sources under “How to read”, below.',
        'Los años de las cuentas y los grupos de edad cambian entre países: compare las proporciones con esa salvedad. Familia: transferencias privadas netas. Estado: lo que el grupo recibe en dinero y servicios menos los impuestos que se le atribuyen (Corea del Sur: saldo publicado). Activos y otros: lo que falta para llegar a 100. Las sumas pueden no cerrar por redondeo. Fuentes en “Cómo leer”, más abajo.',
        'Les années des comptes et les tranches d’âge diffèrent selon les pays : comparez les proportions avec cette réserve. Famille : transferts privés nets. État : ce que la tranche reçoit en argent et services moins les impôts qui lui sont attribués (Corée du Sud : solde publié). Actifs et autres : le reste pour arriver à 100. Les sommes peuvent différer à cause des arrondis. Sources dans « Comment lire », ci-dessous.',
        '계정 연도와 연령 구분이 나라마다 다르므로 비율 비교에는 이 점을 감안해야 합니다. 가족: 사적 이전 순액. 국가: 해당 연령이 현금과 서비스로 받는 것에서 그 연령에 배분된 세금을 뺀 값(한국은 발표된 순액). 자산 및 기타: 100을 채우는 나머지. 반올림 때문에 합이 맞지 않을 수 있습니다. 출처는 아래 ‘읽는 법’을 참조하세요.',
        'Gli anni dei conti e le fasce d’età cambiano tra i paesi: si confrontino le proporzioni con questa riserva. Famiglia: trasferimenti privati netti. Stato: ciò che la fascia riceve in denaro e servizi meno le imposte a essa attribuite (Corea del Sud: saldo pubblicato). Attività e altro: il resto per arrivare a 100. Le somme possono non tornare per gli arrotondamenti. Fonti in “Come leggere”, qui sotto.',
        '各国账户年份和年龄分组不同：比较比例时请注意这一点。家庭：私人转移净额。国家：该年龄段获得的现金和服务减去分配给它的税收（韩国：已公布的差额）。资产及其他：凑足100的余数。因四舍五入，合计可能不为100。来源见下方“阅读说明”。',
        '勘定の年と年齢区分は国により異なるため、比率の比較にはその点に注意してください。家族：私的移転の純額。国：その年齢層が現金とサービスで受け取る分から、割り当てられた税を引いた値（韓国は公表された差額）。資産その他：100になるまでの残り。四捨五入のため合計が合わないことがあります。出典は下の「読み方」にあります。',
        'Tilien vuodet ja ikäryhmät vaihtelevat maittain: vertaa osuuksia tämä huomioon ottaen. Perhe: yksityiset nettotulonsiirrot. Valtio: se, mitä ikäryhmä saa rahana ja palveluina, vähennettynä sille kohdistetuilla veroilla (Etelä-Korea: julkaistu saldo). Varat ja muut: se, mikä puuttuu sadasta. Summat eivät pyöristysten vuoksi aina täsmää. Lähteet kohdassa ”Lukuohje” alempana.',
    ],
}


def chaves(lang: str) -> dict:
    valores = TEXTOS[lang]
    assert len(valores) == len(CHAVES), (lang, len(valores), len(CHAVES))
    return {**{f"cg_{k}": v for k, v in zip(CHAVES, valores)}, "cg_adulto_h0": SEM_HORAS[lang], "cg_divisao": DIVISAO[lang],
            **{f"cg_q_{k}": v[IDIOMAS.index(lang)] for k, v in QUEM.items()}}


def fontes_html() -> dict:
    ordem = ("ITA", "KOR", "JPN", "CRI", "horas_ita", "cuidado_jpn", "cuidado_cri")
    return {lang: [[C.FONTES[k][0 if lang == "pt" else 1], C.FONTES[k][2]] for k in ordem] +
                  [["docs/contas_coorte_fonte.md", "https://github.com/itibere-muarrek/Ainu-Narayama/blob/main/docs/contas_coorte_fonte.md"]]
            for lang in ("pt", "en")}


def aplicar(caminho: Path) -> None:
    bruto = caminho.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in bruto else "\n"
    s = bruto.replace("\r\n", "\n")
    d = arredondar(dados())
    d["fontes"] = fontes_html()
    json_txt = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
    bloco = ("<!-- CG-DATA-BEGIN -->\n"
             f'    <script type="application/json" id="cg-data">{json_txt}</script>\n'
             "    <!-- CG-DATA-END -->")
    s, n = re.subn(r"<!-- CG-DATA-BEGIN -->.*?<!-- CG-DATA-END -->", lambda _m: bloco, s, flags=re.S)
    assert n == 1, "marcadores CG-DATA não encontrados (ou duplicados) no index.html"
    s = re.sub(r"^[ \t]*cg_\w+: .*// CG\n", "", s, flags=re.M)
    for lang in IDIOMAS:
        m = re.search(rf"^(\s*){lang}: \{{\n", s, flags=re.M)
        assert m, f"bloco do idioma {lang} não encontrado"
        ident = m.group(1) + "  "
        linhas = "".join(f"{ident}{k}: {json.dumps(v, ensure_ascii=False)}, // CG\n" for k, v in chaves(lang).items())
        s = s[: m.end()] + linhas + s[m.end():]
    caminho.write_bytes(s.replace("\n", nl).encode("utf-8"))


if __name__ == "__main__":
    aplicar(PAGINA)
    print(f"ok: seção de coortes ({len(ORDEM)} países, {len(CHAVES)} textos x {len(IDIOMAS)} idiomas) aplicada em {PAGINA.relative_to(RAIZ)}")
