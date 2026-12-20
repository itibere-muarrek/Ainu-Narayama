# Índice de nomenclaturas do IVAT

Referência única dos termos usados no cálculo do IVAT, para quem constrói ou lê o cálculo. Consolidado em 14/12/2026
a partir do EcoPol (V0.1, cópia v7), da nota metodológica do autor sobre 1/(1+λ) (14/12/2026) e do que o AINU calcula.
Detalhes técnicos, fontes e cautelas: `docs/ivat_dicionario.md`. Código: `src/ivat.py`, `src/ivat_cenarios.py`,
`src/ivat_automacao.py`, `src/ivat_encargos.py`.

Cada verbete traz: significado, fórmula ou regra, como se obtém e situação no AINU. Os valores publicados mantêm a
separação [E]/[H]/[S]/[C] e o protocolo PQDF-N\*.

## 0. Parâmetro do IVAT e amostra inicial (decisões do autor, 14/12/2026)

**Parâmetro.** O IVAT é o imposto, a tarifa extra ou a exigência corretiva **imputada às indústrias de fora**, em
comparação com o que o país exige internamente. O parâmetro são as **exigências internas** feitas à indústria
nacional: trabalhistas (jornada, descanso, férias, encargos), tributárias (sobre o trabalho e sobre a automação),
ambientais (licenças, descarte, logística reversa), regulatórias e as que vêm de acordos entre países e
supranacionais. Quem vem de fora deve operar sob as mesmas condições, inclusive quando o país não tem indústria
nacional no setor: nesse caso valem os deveres da indústria nacional em geral, cumpridos pelos representantes
locais. É recíproco: cada país aplica o próprio parâmetro ("Pax Comercial", isonomia competitiva).

**Mecânica.** Os deveres de A e os do país de origem de B são comparados na mesma base (custo em % da produção do
setor). Há sobretaxa quando B cumpre menos, bloco a bloco, sem desconto quando cumpre mais (leitura de 14/12/2026,
a confirmar). O resultado é uma **taxa única anual**, revista a cada semestre e atualizada quando o país de origem muda
as condições.

**Amostra inicial.** Para começar com número reduzido, o núcleo são os países com NTA completo e todos os componentes
calculados: **17 países**: ARG, AUS, BRA, CHL, CHN, CRI, DEU, FRA, IDN, ITA, JPN, KOR, MEX, POL, SWE, THA, USA. Dos 21
com NTA, ficam fora por enquanto IND (sem encargos sobre o trabalho na OCDE), RUS (sem dados de encargos), ZAF (sem
NCII) e NGA (sem L do país nem Fator_Alocativo líquido).

## 1. Componentes demográficos e institucionais

**N\* — Índice de Narayama Sistêmico.** Métrica observável central; não entra no IVAT, mas condiciona a leitura.
N\* = √N_Base, N_Base = NGII_Obs × Fator_Geracional. Pipeline do AINU (UN WPP 2024); N\*_Obs publicado para os 30 países.

**NGII — Potência Geracional (Pilar 1).** NGII_Obs = (Pop_Base / Pop_Topo) × (Nascimentos / Óbitos), 2024. Vai de 0,32
(Japão) a 30,9 (Arábia Saudita). 30 países.

**g — NGII normalizado.** g = NGII / (1 + NGII), entre 0 e 1; NGII = 1 vira 0,5. Usado no lugar do NGII no IES para que o
NGII não domine a média geométrica (decisão de 13/12/2026). 30 países.

**NCII — Coesão Civilizacional Intergeracional (Pilar 2).** NCII = média entre (a) a proporção que confia na maioria
das pessoas e (b) a proporção média que confia "muito" ou "bastante" na polícia, nos tribunais, no governo e no
parlamento. Fontes: WVS 7 (2017–2022) e EVS 5 (FRA, ITA, POL, SWE). **Ressalvas:** China e Vietnã (confiança
institucional declarada de 90% e 93%, valor mantido); Costa Rica (0,231) e Paraguai (0,243) **provisórios**, pelo
Latinobarómetro 2015, até a onda de 2018 ou 2020. Sem dado: África do Sul, Congo, Arábia Saudita. 27 países.

**NSII — Sustentabilidade Institucional (Pilar 4).** NSII = (efetividade do governo + Estado de direito + qualidade
regulatória) / 300, notas 0–100 do WGI (Banco Mundial). 30 países.

**L — Fator de Glocalização (operacionaliza o NGIO, Pilar 5), com o valor de reprodução geracional-ambiental
(Simetria Reprodutiva Homem-Meio-ambiente).** L único (decisão de 14/12/2026): L = (G × A × D × T × (1 − R))^(1/5) ≤ 1,
multiplicador de penalização, nunca de bônus; índice de alteração = 1 − L.
- G, retenção de valor = 1 − importações/PIB (Banco Mundial; é o L em uso hoje), 29 países;
- A, autonomia alimentar = autossuficiência em cereais, raízes, hortaliças e leguminosas (FAOSTAT), 30;
- D, densidade nutricional (proxy) = lavoura orgânica % ÷ 20 (FAOSTAT), 30;
- T, arquitetura 3-30-300 = calculado em paralelo (Brasil: IBGE, MapBiomas e OSM; 5 países pelo método internacional: GHSL, Copernicus e OSM); o L publicado ainda não o usa;
- 1 − R, ciclo hídrico (proxy) = esgoto tratado com segurança (ODS 6.3.1), 29.
Piso de 0,05, média geométrica. Escala territorial: L_nacional = Σ w_i·L_i (só há dado nacional por enquanto). Calculado
em paralelo (28 países, "4 de 5"); o IES e a EIS publicados ainda usam G até a substituição.
Setor: L(A,X) = 1 − importações / (produção − exportações + importações) do setor (OCDE TiVA 2026), 27 países; no IVAT
por setor, multiplicado pelo fator territorial do país (A, D, T, 1 − R).

**I_HC(0-25) / C(65+).** Investimento em capital humano da coorte 0–25 (educação e saúde, públicas e privadas, sem as
horas parentais) sobre o consumo da coorte 65+ (NTA). 24 países.

**Farol Institucional (+ / n / −).** Sinal do Fator_Alocativo; não altera o N\*. C(0–25)/C(65+) do NTA (definição do autor
de 19/12/2026): 24 países; versão líquida (transferências): 20.

## 2. Automação e imputação da força substituída

**λ — Fator de Compensação Tecnológica.** Mede a exposição à substituição tecnológica.
- Definição preferencial da tese: índice composto (densidade robótica + tarefas automatizáveis + capital digital). A
  densidade robótica (IFR) é paga e está **fora** por decisão do autor (sem financiador).
- País: λ = (VA da indústria % PIB) ÷ (emprego da indústria % emprego), "Proxy de Produtividade Industrial"
  (Banco Mundial), 30 países.
- Setor: λ(A,X) = VA por trabalhador do setor ÷ VA por trabalhador da economia do próprio país (OCDE TiM 2025, ano
  2022), 27 países. **Por construção é medido país por país** (relativo à economia de cada um); serve para ler cada
  país, não para comparar países entre si. As comparações entre países usam a assimetria tributária (seção 3).

**1/(1+λ) — Termo de imputação da força substituída.** Leitura do autor (nota de 14/12/2026): a parte da base de
contribuição que continua humana.
1/(1+λ) = contribuição da força remanescente ÷ (contribuição da remanescente + da substituída).
Com a mesma alíquota τ nas duas, τ se cancela: 1/(1+λ) = L_rem / (L_rem + L_sub), ou seja, λ = L_sub / L_rem.
**O τ não muda o termo**; ele determina o montante imputado (verbete t). Entra na EIS e no IES setorial. A medida de
L_sub ainda não está implementada (candidata gratuita: queda de trabalhadores por unidade produzida no setor, OCDE TiM
2018–2022; atribui à automação todo ganho de produtividade). Publicar sempre λ, τ e 1/(1+λ) juntos.

**τ — Alíquota de imputação (τ efetivo).** A carga média vigente sobre a renda do trabalho do país; não é parâmetro
livre.
τ = (contribuições sociais + impostos sobre a folha, % do PIB) ÷ (participação do trabalho na renda, % do PIB).
Fontes: OCDE Global Revenue Statistics (numerador) e OIT, ILOSTAT, estimativas modeladas (denominador), mesmo ano.
25 países (faltam ETH, IND, IRN, RUS, SAU). Exemplos: Brasil 14,6%, Alemanha 24,8%, EUA 10,8%, Polônia 30,3%.
**Cautelas:** não inclui o imposto de renda sobre salários (Acemoglu, Manera e Restrepo, 2020, incluem: 25,5–33,5% nos
EUA); subestima países que financiam a seguridade pelo imposto geral (Austrália) ou por contas privadas obrigatórias
(Chile, Austrália); a renda do trabalho inclui os informais. A OCDE SOCX mede **gasto** social e não serve para τ.

**t — Taxa de imputação sobre a produção (proposta, a implementar).** Cálculo autônomo, candidato a farol de
referência (como o N\*): quanto a automação deveria contribuir pelos postos que eliminou (ideia de Gates, 2017 e 2026).
t(A,X) = τ(A) × salário médio(A,X) × L_sub(A,X) ÷ produção(A,X), em % da produção. Depende da medida de L_sub.

**Assimetria trabalho × máquina (assimetria_pp).** "A mágica": carga sobre o trabalho menos carga sobre a máquina, em
pontos percentuais. assimetria_pp = 100 × τ − EMTR(máquinas e software). Positiva: a máquina é favorecida. Exemplos:
Polônia +42, Alemanha +25, EUA +23, França +17; China −3; Brasil −28. 24 países.
**Farol da automação** (provisório): entre −5 e +5 = isonomia; acima de +5 = máquina favorecida; abaixo de −5 = trabalho
favorecido.

## 3. Encargos (deveres) por país

**Índice de Encargos (IE).** Média, com pesos iguais, de **três** blocos levados a [0, 1], só com os três (23 países;
decisões de 14/12/2026):
- trabalho: contribuições sociais + folha, % do PIB (OCDE Global Revenue Statistics), mín–máx;
- automação: EMTR média sobre máquinas e software (OCDE Corporate Tax Statistics), mín–máx; negativa = subsídio;
- ambiente: média geométrica de D (lavoura orgânica) e 1 − R (esgoto tratado) do Fator L; licenciamento e descarte
  complementam quando houver fonte. O EPS da OCDE fica só como referência;
- regulação: **retirada** (já está no NSII), fica só como referência.

**Favorecimento da máquina (F).** F = trabalho − automação (normalizados), entre −1 e 1; F > 0: o trabalho carrega mais
encargo que a máquina, em comparação com a amostra. Gap de automação entre A e B: F(B) − F(A).

## 4. Índices compostos e IVAT

**EIS — Equação de Isonomia Sistêmica.** Diagnóstico operacional.
EIS = [I_HC(0-25) / C(65+)] × L × [1 / (1 + λ)]. 23 países (desde 11/12/2026).

**IES — Índice de Equilíbrio Sistêmico.** Condição estrutural.
País: IES = L × (g × NCII × NSII)^(1/3) (fórmula V.V com g no lugar do NGII), 26 países.
Setor: IES(A,X) = L(A,X) × (g × NCII × NSII)^(1/3) × 1/(1 + λ(A,X)) (nota de revisão de 13/12/2026), 24 países, 45
setores da OCDE e 7 grupos da Tabela 7.1. Seis variantes calculadas como cenário (escala do NGII × com ou sem 1/(1+λ)).
**O IVAT usa o IES, não a EIS.**

**IVAT diagnóstico (razão).** IVAT(A/B,X) = IES(A,X) / IES(B,X) − 1 (Apêndice 2, 2.1.1). Calculado para 24 países.
Decomposição: 1 + IVAT = [L_A/L_B] × [núcleo_A/núcleo_B] × [(1+λ_B)/(1+λ_A)]; nos grupos da Tabela 7.1, 55% a 76% da
variação vem da glocalização. **Uso: diagnóstico.** Não é a taxa aplicada (seção 0).

**IVAT (taxa aplicada).** Pelo parâmetro de 14/12/2026:
IVAT(A sobre B, X) = Σ por bloco k de max(0, dever_k(A) − dever_k(B)), cada dever convertido em % do custo de produção
do setor X, com crédito do que B já cumpre na origem. Taxa única anual, revisão semestral. **A implementar**, começando
pelo bloco trabalhista (jornada, descanso, férias, encargos) e pelo de automação (τ e EMTR).

**τ(T+1) — regra de ajuste (Cap. 11.2).** τ(T+1) = τ(T) × [1 + α · IES_gap]. Cenário-base aceito (condicional e
variável): IES_gap = (IES_A − IES_B)/(IES_A + IES_B), α = 1,0, teto de ±50% por período, convergência de 10% por
período; 72 cenários alternativos. Atenção: este τ(T) é a **taxa do IVAT ao longo do tempo**, não a alíquota de
imputação τ da seção 2.

**IVAT aplicado nos 7 grupos (20/12/2026).** `data/ivat/processed/ivat_aplicado_setores.csv` (`src/ivat_aplicado_setores.py`): blocos de
trabalho e de automação, 24 países A × 22 parceiros B, em duas leituras (trabalho direto do setor e trabalho na cadeia). Usa deveres de fonte
comparável entre 25 países; o automotivo detalhado (`ivat_aplicado_automotivo.csv`) usa o catálogo de deveres de 4 países, e os dois não se
substituem. Sem ambiente, imposto de renda e imposto de importação por setor.

**URSS — Unidade de Reprodução Social Sustentável.** Estrutura familiar e civil responsável pela formação de Capital
Humano Relacional; destinatária prioritária da receita do IVAT (Anexo 7).

## 5. Fontes

- AINU (ainu.systems): N\*, NGII, L, λ, EIS, IES, IVAT, encargos.
- UN WPP 2024; NTA Project; Banco Mundial (WDI, WGI); OCDE (TiVA 2026, TiM 2025, Global Revenue Statistics, Corporate
  Tax Statistics, Environmental Policy Stringency); OIT (ILOSTAT); WVS 7, EVS 5, Latinobarómetro 2015.
- Acemoglu, Manera e Restrepo (2020), "Does the US Tax Code Favor Automation?", Brookings Papers on Economic Activity,
  2020(1), pp. 231–300 (conferido: trabalho 25,5–33,5%; equipamento e software ~10% nos anos 2010 e ~5% depois de 2017).
- Gates (2017 e 2026): unidade de trabalho com a mesma carga de FICA (Fortune, 18/02/2017 e 26/08/2026).
- Holtmann et al. (2025), arqus Discussion Paper 308: redução coreana do crédito para automação (2018).
- Casas & Torres (2026): localizado — Hacienda Pública Española / Review of Public Economics, v. 256, n. 1, pp. 69–104, https://doi.org/10.7866/hpe-rpe.26.1.3. As taxas de 18–28% não foram conferidas.
