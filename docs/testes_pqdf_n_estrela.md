# Testes F1–F10 do PQDF-N* — execução de 2026-12-29

> Sensibilidades, especificações e limiares (aprovados em 11/12/2026) definidos no mesmo dia da execução, não pré-registrados: valem como diagnóstico, não como confirmação nem refutação formal. Os testes não executados constam como tal.

| Teste | Situação | Resultado |
|---|---|---|
| F1 Reprodutibilidade | executado | passa (dif. entre execuções 0,0e+00; recálculo independente × CSV 4,9e-05) |
| F2 Validade convergente | executado | passa (associação em parte mecânica; ver abaixo) |
| F4 Robustez classificatória | executado | falha em: cortes etários −1 ano; cenário migratorio (N*_mig); cenário inercia (N*_ine) |
| F5 Migração e inércia | executado | acionado pela parte de zonas: migratorio, inercia, politicas mudam a zona de 3 ou mais países; inércia × Pop_Base/Pop_Topo: R² 0,06 (exploratório) |
| F7 NTAI/Farol | executado | falha em todas as versões |
| F8 IES/EIS | parcial (só o EIS) | indeterminado: o teste do IES não foi executado; no EIS, não há redundância forte entre componentes (Spearman em módulo ≥ 0,8) e os regimes do EIS na tese não discriminam os países (15 de 23 caem em 'Equilíbrio sustentável') |
| F10 Elasticidade com TFR muito baixa | executado | refutada pela regra literal (elasticidade ≤ −0,5 com IC que inclui −0,9); sem poder (n = 5) |
| F3 | fora deste script | Valor incremental: rodado de forma exploratória em 14/11/2026, fora deste script (Seção 9-B do EcoPol); aqui não é reexecutado porque o alvo disponível (projeção da ONU) não é desfecho observado. |
| F6 | não executado | Políticas e conjuntura: exige desenho de efeito causal (diferença-em-diferenças etc.) por política; não há estimativas. |
| F9 | não executado | Replicação externa: precisa de equipe independente; não é executável pelo autor nem por este sistema. |

## F2 — Spearman (IC95% por bootstrap) entre o N*_Obs e cada medida

| Medida (sinal esperado) | 30 países | Sem os 5 de maior N* | Só países com perfil NTA | Veredito |
|---|---|---|---|---|
| TFR (+) | 0,92 [0,82; 0,96] | 0,88 [0,72; 0,94] | 0,90 [0,73; 0,96] | converge |
| NRR (+) | 0,93 [0,81; 0,96] | 0,88 [0,70; 0,94] | 0,90 [0,73; 0,97] | converge |
| crescimento_2024_2049 (+) | 0,93 [0,81; 0,97] | 0,88 [0,71; 0,95] | 0,92 [0,79; 0,97] | converge |
| OADR (−) | −0,90 [−0,96; −0,76] | −0,84 [−0,94; −0,61] | −0,86 [−0,95; −0,64] | converge |

Alvo e benchmarks: N*_Obs de 2024 × TFR 2024, NRR 2024, razão de dependência dos idosos 2024 e variação da população 2024→2049 (UN WPP 2024, variante média). Especificação e execução no mesmo dia (11/12/2026); associação em parte mecânica (N* e as medidas partilham nascimentos, óbitos e estrutura etária).

## F4 — sensibilidades

| Sensibilidade | Spearman | Concordância de zonas | Países que mudam de zona |
|---|---|---|---|
| cortes etários −1 ano | 0,999 | 77% | BRA, CHN, FRA, IRN, MAR, POL, ZAF |
| cortes etários +1 ano | 0,999 | 93% | CRI, THA |
| cenário migratorio (N*_mig) | 0,997 | 67% | BRA, CHN, CRI, FRA, GBR, IRN, MAR, POL, SWE, ZAF |
| cenário inercia (N*_ine) | 0,994 | 73% | BRA, CHN, CRI, FRA, IRN, MAR, POL, ZAF |
| cenário politicas (N*_pol) | 0,997 | 80% | BRA, CHN, CRI, FRA, IRN, MAR |

Decisão prevista pelo protocolo quando F4 falha: Publicar zonas como provisórias.

## F5 — cada ajuste isolado (limiar aprovado: 3 ou mais países)

| Ajuste | Países que mudam de zona | 'Extensas' | Redução mediana do N* |
|---|---|---|---|
| migratorio | 10 | sim | 5,66% |
| inercia | 8 | sim | 6,72% |
| politicas | 6 | sim | 3,05% |

Decisão prevista: Separar cenário; impedir incorporação automática. É o tratamento já adotado: os três ajustes são cenários, e o N* publicado é o N*_Obs.

Inércia × log(Pop_Base/Pop_Topo), 28 países com ajustes do autor: Spearman 0,15; R² 0,06. exploratória, sem veredito: os ajustes são valores dados pelo autor, não estimados; o R² mede quanto da variação entre países desses valores acompanha log(Pop_Base/Pop_Topo).

## F7 — Farol / Fator_Alocativo (alvo: variação da população 2024–2049, postos)

Resultado: AINU, tendência mantida. A projeção da ONU (WPP 2024, variante média) aparece como referência.

| Versão do Fator_Alocativo | Alvo | n | Coeficiente (posto) | IC95% | Sinal + nas exclusões | RMSE base → ampliado | Direção estável | Ganho | Falha |
|---|---|---|---|---|---|---|---|---|---|
| fa_farol | AINU | 26 | 0,08 | [−0,16; 0,39] | 100% | 2,82 → 2,96 | não | não | sim |
| fa_farol | ONU (referência) | 26 | −0,09 | [−0,40; 0,27] | 4% | 3,35 → 3,48 | não | não | sim |
| fa_liquido | AINU | 20 | 0,06 | [−0,25; 0,19] | 95% | 2,78 → 2,87 | não | não | sim |
| fa_liquido | ONU (referência) | 20 | 0,17 | [−0,11; 0,41] | 100% | 2,89 → 2,87 | não | sim | não |
| fa_beneficios | AINU | 20 | −0,03 | [−0,58; 0,21] | 10% | 2,70 → 3,03 | não | não | sim |
| fa_beneficios | ONU (referência) | 20 | −0,00 | [−0,56; 0,29] | 40% | 3,18 → 3,40 | não | não | sim |

Farol publicado × Farol líquido (referência): 10 de 20 países com o mesmo sinal; '+' no Farol e '−' no líquido: ARG, BRA, CHL, CRI, SWE.
O Farol publicado (fa_farol = C(0-25)/C(65+)) falha neste critério: coeficiente 0,08, IC95% (−0,16 a 0,39), RMSE 2,82 → 2,96. O Farol é um indicador interpretativo que não altera o N*; o teste mede se ele acrescenta informação sobre o crescimento populacional, e esse não é o seu papel declarado.
Perfis NTA de anos diferentes (de 1997 a 2017) com a população de 2024; n pequeno; o Fator_Alocativo líquido tem denominador próximo de zero em alguns países (África do Sul, Indonésia): por isso o teste usa postos. O Fator_Alocativo líquido e o de benefícios são versões de referência (transferências públicas), não publicadas como Farol.

## F8 — EIS (parcial)

23 países com EIS. Spearman entre componentes: I_HC/C65 × L 0,12; I_HC/C65 × 1/(1+λ) −0,57; L × 1/(1+λ) −0,02. EIS × N*: 0,58; EIS × crescimento 2024–2049: 0,54. Regimes: Equilíbrio sustentável 15, Tensão moderada 5, Alerta crítico 3. Limiares 0,12 / 0,08 / 0,04 não calibrados para a escala de λ adotada (produtividade industrial relativa); I_HC sem as horas parentais (CHR); NGA sem L.

## F10 — elasticidade do gasto por criança em relação à TFR

| Subconjunto | n | Elasticidade | IC95% |
|---|---|---|---|
| Todos | 24 | −0,68 | [−0,98; −0,38] |
| TFR ≥ 1,5 | 19 | −0,72 | [−1,14; −0,29] |
| TFR < 1,5 em 5 anos seguidos (DEU, ITA, JPN, KOR, POL) | 5 | −1,04 | [−2,24; 0,15] |

Lee & Mason (2010): −0,9. Resultado: refutada pela regra literal (elasticidade ≤ −0,5 com IC que inclui −0,9). Leitura prudente: o subconjunto tem 5 países e o IC95% vai de −2,2 a 0,2: inclui também valores acima de −0,5 e a variação da TFR dentro do subconjunto é pequena; o teste praticamente não tem poder para distinguir as duas leituras. Seção transversal de perfis de anos distintos (2004–2018); gasto sem as horas parentais; descritivo, sem causalidade.
