# Base de dados do IVAT: dicionário (fases 1 e 2)

Base separada da base do N\*, em `data/ivat/`, para abastecer o IVAT (Imposto sobre Valor Agregado Tecnológico) do
EcoPol v6 (Cap. 11, Apêndice 2 e Anexo 7). Atualizada pelo robô do **dia 6** (`.github/workflows/atualizar_ivat.yml`),
com o mesmo protocolo de autorização dos outros robôs (`docs/protocolo_atualizacao.md`). Índice de termos e parâmetro do IVAT: `docs/ivat_nomenclatura.md`.

Fase 1: **dados**, os componentes do IES por país e por setor e o comércio bilateral (seções 2 a 4). Fase 2
(13/12/2026): o **cálculo** do IES por país e por setor e da matriz IVAT, em `src/ivat.py`, com as decisões do autor
da seção 5 (seção 6).

## 1. Fórmulas da tese e como a base as abastece

| Fórmula (EcoPol v6) | O que a base fornece |
|---|---|
| IVAT(A/B,X) = IES(A,X) / IES(B,X) − 1 (Apêndice 2, 2.1.1) | IES do país A e do parceiro B no setor X, e as importações de A vindas de B no setor X |
| IES = L × (NGII × NCII × NSII)^(1/3) (V.V) | NGII (do N\*), NCII (WVS), NSII (WGI), L |
| IES setorial, decisão de 13/12/2026: IES(A,X) = L(A,X) × (NGII × NCII × NSII)^(1/3) × 1/(1 + λ(A,X)) | L setorial e λ setorial (OCDE) |
| τ(T+1) = τ(T) × [1 + α · IES_gap], α = 1 (11.2) | série do IES (fase 2) |

A decisão de 13/12/2026 acrescenta ao IES setorial o fator 1/(1 + λ), que a fórmula V.V do IES não tem. Ela capta a
automação do setor, que a Tabela 7.1 usa como justificativa. A tese precisa registrar essa mudança.

## 2. Fontes

| Componente | Fonte | Acesso | Cobertura | Licença |
|---|---|---|---|---|
| NGII | N\*_Obs do AINU (`data/processed/n_index_2024.csv`) | já no repositório | 30 países | — |
| L e λ do país | AINU (`data/processed/indices_sistemicos_2024.csv`), Banco Mundial | já no repositório | 29 e 30 países | CC BY 4.0 |
| NSII | Worldwide Governance Indicators, Banco Mundial (fonte 3): efetividade do governo, Estado de direito, qualidade regulatória, nota 0–100 | API, automático | 30 países, 2018–2025 | CC BY 4.0 |
| NCII | World Values Survey, onda 7 (2017–2022), completado pelo European Values Study, rodada 5 (2017–2021, GESIS ZA7503) para França, Itália, Polônia e Suécia | manual, com cadastro (seção 4) | 25 dos 30 países; faltam Congo, Costa Rica, Paraguai, Arábia Saudita e África do Sul | termos do WVS e do EVS: só os agregados vão para o repositório |
| L setorial, comércio bilateral | OCDE, TiVA edição 2026 (Principal Indicators, levels) | API SDMX, automático | cerca de 80 economias, 45 setores, até 2024 | CC BY 4.0 |
| λ setorial, participação do trabalho | OCDE, TiM edição 2025 (Trade in Employment) | API SDMX, automático | cerca de 80 economias, 45 setores | CC BY 4.0 |

Dos 30 países do AINU, a OCDE não cobre Etiópia, Irã e Paraguai: ficam sem dados setoriais. Os 21 países com NTA
estão todos cobertos.

## 3. Arquivos e variáveis

### `data/ivat/raw/` (como vem da fonte)

| Arquivo | Script | Colunas |
|---|---|---|
| `wgi.csv` | `scripts/ivat/coletar_wgi.py` | codigo, indicador (GOV_WGI_GE.SC, RL.SC, RQ.SC), ano, valor (0–100) |
| `oecd_setores.csv` | `scripts/ivat/coletar_oecd.py` | codigo, setor (ISIC rev. 4), medida, unidade, mult, ano, valor |
| `oecd_bilateral.csv` | `scripts/ivat/coletar_oecd.py` | codigo (importador, 21 países NTA), parceiro (exportador), setor, ano (último), imgr_musd |
| `wvs_ncii.csv` | `scripts/ivat/processar_wvs.py` (manual) | codigo, fonte (WVS7 ou EVS5), ano_pesquisa, n, confianca_interpessoal, confianca_instituicoes, ncii |

Medidas da OCDE (parceiro = mundo, milhões de US$ correntes salvo indicação):

| Medida | Base | Significado |
|---|---|---|
| PROD | TiVA | produção bruta |
| VALU | TiVA | valor adicionado |
| EXGR | TiVA | exportações brutas |
| IMGR | TiVA | importações brutas |
| EMPN | TiM | pessoas ocupadas (milhares) |
| VALU_EMPN | TiM | valor adicionado por pessoa ocupada (US$) |
| LABR | TiM | remuneração do trabalho |

### `data/ivat/processed/` (montado por `scripts/ivat/montar_paineis.py`)

**`painel_pais.csv`**, uma linha por país (30):

| Coluna | Definição |
|---|---|
| ngii_obs | NGII_Obs = (Pop_Base / Pop_Topo) × (Nasc / Mort), 2024 |
| L, lambda | Fator L e λ do país (Proxy de Produtividade Industrial) |
| wgi_ge, wgi_rl, wgi_rq, ano_wgi | notas WGI do último ano disponível |
| nsii | (wgi_ge + wgi_rl + wgi_rq) / 300, em [0, 1] |
| confianca_interpessoal, confianca_instituicoes, ncii, ano_wvs | do WVS, quando processado; vazio até lá |
| tem_nta | país com perfil NTA (21) |

**`painel_setor.csv`**, uma linha por país × setor × ano:

| Coluna | Definição |
|---|---|
| prod, valu, exgr, imgr | medidas do TiVA |
| L_setor | 1 − imgr / (prod − exgr + imgr): parte do uso doméstico do setor que é produzida no país, em [0, 1]. Mesma ideia do L do país (1 − importações/PIB), por setor |
| empn, valu_empn, labr | medidas do TiM |
| lambda_setor | valu_empn(setor) / valu_empn(total da economia): produtividade relativa do setor. Mesma forma do λ do país (Proxy de Produtividade Industrial, não o índice composto de automação). λ > 1: setor mais produtivo que a média |
| part_trabalho | labr / valu: participação do trabalho no valor adicionado do setor (indicador auxiliar de automação) |

## 4. Como atualizar o NCII (WVS, manual)

1. Em https://www.worldvaluessurvey.org/WVSDocumentationWV7.jsp, aceitar os termos e baixar **WVS Cross-National
   Wave 7**, formato CSV.
2. Conferir no codebook da versão baixada os números das perguntas: Q57 (confiança interpessoal), Q69 polícia, Q70
   tribunais, Q71 governo, Q73 parlamento. Se mudarem, ajustar `VARIAVEIS` em `scripts/ivat/processar_wvs.py`.
3. Para França, Itália, Polônia e Suécia, que não estão no WVS 7: na GESIS (login gratuito), estudo **ZA7503**
   ("EVS Trend File 1981-2017"), baixar o arquivo **Stata (.dta)**. O script usa só a rodada 5 (2017–2021); as
   variáveis são as do questionário integrado (A165, E069_06, E069_17, E069_11, E069_07), com a mesma codificação.
4. Rodar `python scripts/ivat/processar_wvs.py CAMINHO_DO_CSV_WVS --evs CAMINHO_DO_DTA_EVS` e depois
   `python scripts/ivat/montar_paineis.py`. Nos países presentes nas duas pesquisas vale o WVS 7; o EVS aparece só como
   conferência (13/12/2026: Reino Unido 0,46 e 0,46; Rússia 0,36 e 0,38; Alemanha 0,54 e 0,48).
5. Os arquivos brutos do WVS e do EVS **não** vão para o repositório; só `data/ivat/raw/wvs_ncii.csv`.
6. Costa Rica, África do Sul, Congo, Paraguai e Arábia Saudita não estão em nenhuma das duas rodadas. Para Costa Rica
   e Paraguai: **Latinobarómetro**, da Corporación Latinobarómetro (Santiago do Chile), em
   https://www.latinobarometro.org/data. Cada onda tem seu próprio arquivo de microdados e documentação (questionário e
   livro de códigos); há também a série temporal harmonizada. Onda mais próxima da janela do WVS 7 (2017–2022):
   **Latinobarómetro 2020**; a mais recente publicada é a **Latinobarómetro 2024** ("La democracia resiliente"). O
   Latinobarómetro 2023 também está no CIS da Espanha (estudo 3481). Antes de usar, conferir no livro de códigos as
   perguntas de confiança interpessoal e de confiança na polícia, no Judiciário, no governo e no Congresso, e a escala
   (mucha, algo, poca, ninguna). A redistribuição dos microdados é proibida: só os agregados vão para o repositório,
   como no WVS.

   **14/12/2026:** o autor baixou as ondas de 1995, 2006 e 2015 (Stata). NCII provisório pelo Latinobarómetro 2015
   (`scripts/ivat/processar_latinobarometro.py ARQUIVO_DTA_EM_INGLES --onda 2015` → `data/ivat/raw/latinobarometro_ncii.csv`;
   perguntas P15STGBS, P16TGB_B polícia, P16ST_H Judiciário, P16ST_G governo, P16ST_F Congresso; peso wt):
   **Costa Rica 0,231 e Paraguai 0,243**. `montar_paineis.py` usa o Latinobarómetro só para quem não está no WVS 7 nem
   no EVS 5 (coluna `fonte_ncii`); o IES desses países sai com `ressalva_ncii` = "provisório". Conferência nos países
   que estão nas duas pesquisas (Latinobarómetro 2015 × WVS 7): Argentina 0,271 × 0,227; Brasil 0,173 × 0,216; Chile
   0,267 × 0,237; México 0,200 × 0,147. A onda de 2006 dá Costa Rica 0,286 e Paraguai 0,176: o NCII varia bastante
   entre ondas, por isso a de 2018 ou 2020 deve substituir a de 2015.

Proposta de NCII (13/12/2026, para o autor confirmar): média entre a proporção que confia na maioria das pessoas e a
proporção média que confia "muito" ou "bastante" na polícia, nos tribunais, no governo e no parlamento.

## 5. Decisões do autor para a fase 2 (13/12/2026)

| Tema | Decisão |
|---|---|
| a) Escala do NGII | g = NGII_Obs / (1 + NGII_Obs), em (0, 1); NGII = 1 vira 0,5. JPN 0,24; DEU 0,36; BRA 0,75; SAU 0,97 |
| b) Ano de referência | L e λ setoriais de **2022** (último ano com os dois: o TiM vai até 2022); NGII (2024), NSII (último ano do WGI) e NCII (ano da pesquisa) no último ano de cada fonte. O ano de cada componente vai na saída |
| c) Setores | os 45 da OCDE **e** os 7 grupos da Tabela 7.1 do EcoPol (seção 6.2) |
| d) Parceiros B | só os países do AINU com dados setoriais; a ampliação do pipeline do N\* fica pendente. A cobertura das importações é medida (`ivat_cobertura.csv`) |
| e) NCII | fórmula da seção 4 confirmada. China e Vietnã ficam com o valor calculado e **ressalva** (`ressalva_ncii`): confiança institucional declarada de 90% e 93% |
| f) NCII faltante | África do Sul, Congo e Arábia Saudita: IES **n/d**. Costa Rica e Paraguai: NCII **provisório** pelo Latinobarómetro 2015 (decisão de 14/12/2026), até a onda de 2018 ou 2020 |

## 6. Cálculo do IES e do IVAT (fase 2)

`python -m src.ivat` lê `data/ivat/processed/painel_pais.csv`, `painel_setor.csv` e `data/ivat/raw/oecd_bilateral.csv`
e grava seis arquivos em `data/ivat/processed/` (os dois de cenários na seção 6.5). Teste: `python test_ivat.py` (também no CI).

### 6.1 Fórmulas

| Grandeza | Fórmula |
|---|---|
| núcleo(A) | (g(A) × NCII(A) × NSII(A))^(1/3) |
| IES(A), por país | L(A) × núcleo(A) (fórmula V.V, com g no lugar do NGII) |
| IES(A, X), setorial | L(A, X) × núcleo(A) × 1/(1 + λ(A, X)) |
| IVAT(A/B, X) | IES(A, X) / IES(B, X) − 1 |
| τ(T+1) | τ(T) × [1 + α · IES_gap], α = 1,0 (função `ajustar_tau`) |

**Mudança na tese a registrar:** o IES setorial adotado inclui o fator 1/(1 + λ(A, X)), que a fórmula V.V do EcoPol
(IES = L × (NGII × NCII × NSII)^(1/3)) não tem, e usa g = NGII/(1 + NGII) no lugar do NGII. O IES por país segue a V.V
(sem o fator de λ), só com g.

### 6.2 Grupos da Tabela 7.1 → setores da OCDE (ISIC rev. 4)

| Grupo | Setores |
|---|---|
| G1_eletronicos: Eletrônicos e Componentes | C26 |
| G2_vestuario: Vestuário e Têxtil | C13T15 |
| G3_autopecas: Autopeças | C29 (veículos automotores, inclui autopeças) |
| G4_alimentos_processados: Alimentos Processados | C10T12 |
| G5_farmaceuticos: Farmacêuticos e Saúde | C21 |
| G6_maquinas: Máquinas e Equipamentos | C27 + C28 |
| G7_alimentos_frescos: Produtos Orgânicos / Alimentos Frescos | A01_02 + A03 |

No grupo, L e λ são refeitos sobre as somas dos setores (produção, exportação, importação, emprego e valor adicionado
do TiM = valu_empn × empn), não pela média dos IES. O λ do grupo só é calculado quando todos os setores têm emprego.

### 6.3 Arquivos

| Arquivo | Linhas | Colunas |
|---|---|---|
| `ies_pais.csv` | 30 países | codigo, ngii_obs, g_ngii, ncii, ano_wvs, nsii, ano_wgi, L, lambda, nucleo, ies, ressalva_ncii |
| `ies_setor.csv` | país × setor (45 OCDE + 7 grupos), 2022 | codigo, setor, tipo (ocde ou tabela_7_1), nome_grupo, ano_setor, valu, L_setor, lambda_setor, nucleo, ies_setor, ressalva_ncii |
| `ivat_matriz.csv` | A × B × setor | pais_a, pais_b, setor, ies_a, ies_b, ivat, imgr_a_de_b_musd (importações de A vindas de B, 2024, só para os importadores com NTA) |
| `ivat_cobertura.csv` | A × setor | codigo, setor, imgr_total_musd, imgr_parceiros_com_ies_musd, cobertura, ano_bilateral |

### 6.4 Resultado de 13/12/2026 e cautelas

- IES por país em 24 de 30 países (faltam os 5 sem NCII e a Nigéria, sem L do país). IES setorial em 23 países
  (os 27 com OCDE menos os 4 sem NCII). Matriz com 25.674 pares A/B × setor.
- Cobertura: os parceiros com IES respondem, na mediana, por 47% (farmacêuticos) a 87% (vestuário) das importações
  dos importadores com NTA nos grupos da Tabela 7.1.
- Os números divergem dos valores ilustrativos [C] da Tabela 7.1. Exemplo: Eletrônicos, Brasil × China: IES 0,065 e
  0,209, IVAT −69% (a tabela ilustra 0,55, 0,34 e +62%). O fator 1/(1 + λ) e o L setorial puxam os IES setoriais para
  baixo de 0,1 a 0,4 e pesam mais que o núcleo.
- λ setorial extremo em mineração (B05_06, B07_08), imobiliário (L) e alguns transportes (H50, H52) gera IES perto de
  zero e IVAT muito alto ou perto de −1. Nesses setores o IVAT é pouco informativo.
- L_setor = 0 (Suécia, B05_06: sem produção doméstica) dá IES = 0; o IVAT com esse país como parceiro fica n/d.
- O NCII de China e Vietnã (ressalva) eleva o núcleo desses países e reduz o IVAT de quem importa deles.

### 6.5 Cenários (decisão do autor de 13/12/2026, `src/ivat_cenarios.py`)

O autor pediu cenários com opções em três frentes: a fórmula do IES setorial, o α e o limite da regra do τ, e a
convergência do IES no tempo. O IES_gap entra em duas definições.

**Fórmula do IES setorial** (`ies_cenarios.csv`, país × setor × variante): 6 variantes.

| escala_ngii | Fórmula | fator_lambda |
|---|---|---|
| ngii_norm (base) | NGII / (1 + NGII) | com: × 1/(1 + λ(A, X)) (base) |
| nstar_norm | N\*_Obs / (1 + N\*_Obs) | sem: fórmula V.V aplicada ao setor |
| ngii_teto1 | min(NGII, 1) | |

**Regra do τ** (`tau_cenarios.csv`), sobre a fórmula-base e os 7 grupos da Tabela 7.1:

| Parâmetro | Opções |
|---|---|
| τ(0) | IVAT(A/B, X) da fórmula-base, limitado ao teto |
| τ(T+1) | τ(T) × [1 + α · gap(T)], limitado a [−teto, teto] a cada passo |
| gap = simetrico | (IES_A − IES_B) / (IES_A + IES_B), entre −1 e 1 |
| gap = meta | IES_meta(X) − IES_A, com IES_meta = mediana do IES do setor entre os países com IES |
| α | 1,0 (tese), 0,5, 0,25 |
| teto | sem, 100%, 50%, 25% |
| convergência c | gap(T) = gap(0) × (1 − c)^T, c = 0 (IES estáticos), 0,10, 0,25 |
| T | 0, 1, 2, 5, 10 (períodos de ajuste) |

São 72 cenários (2 gaps × 3 α × 4 tetos × 3 convergências). Colunas: codigo (país A), setor (grupo), gap, alpha,
teto, convergencia, T, tau_ponderado (média sobre os parceiros B, ponderada pelas importações de A vindas de B em
2024; só para os importadores com NTA), tau_mediana (sem ponderação), n_parceiros.

O que os cenários mostram (13/12/2026):

- **Sem teto e sem convergência, o τ explode** com gap simétrico: Brasil, Eletrônicos, α = 1: τ ponderado de −32% em
  T = 0 a +615% em T = 10. Com convergência de 25% ao período, chega a +53%; com teto de 100%, a +16%.
- **A regra é multiplicativa:** quando o τ é negativo (desconto) e o gap também, o desconto **encolhe** em direção a
  zero; quando os dois são positivos, a sobretaxa cresce. Com gap "meta" o sinal do gap não depende do parceiro, e
  um τ negativo pode ficar ainda mais negativo (Nigéria, Eletrônicos, sem teto: −96% para −171% em T = 10).
- **O gap "meta" é pequeno** (unidades de IES, de 0,01 a 0,1) e move o τ devagar. O Brasil coincide com a mediana em
  Eletrônicos (0,065), então o τ dele fica parado nesse grupo.
- **Fórmula:** sem o fator 1/(1 + λ), o IES setorial sobe 2 a 4 vezes (Brasil, Eletrônicos: 0,065 para 0,236) e fica
  mais perto da escala dos valores ilustrativos da Tabela 7.1. As três escalas do NGII mudam pouco o resultado.

**Cenário-base (aceito pelo autor em 13/12/2026), condicional e variável:** gap simétrico, α = 1,0, teto de 50% e
convergência de 10% por período (`CENARIO_BASE` em `src/ivat_cenarios.py`; coluna `cenario_base` em
`tau_cenarios.csv`). Condicional: vale enquanto os IES vierem das fontes atuais e é revisto a cada atualização.
Variável: α, teto e convergência são parâmetros; os outros 71 cenários continuam calculados. Brasil no cenário-base
(τ ponderado, T = 0 → 10): Eletrônicos −27% → +7%; Vestuário +9% → +12%; Autopeças 0% → +16%; Alimentos
processados +14% → +24%; Farmacêuticos −9% → +3%; Máquinas −32% → +2%; Alimentos frescos 0% → +11%.

**Registro na tese:** `EcoPol_Narayama_V1_1_131226_v7.docx` (cópia da v6, em i'M thinker), com destaque amarelo:
nota e fórmula do IES setorial logo depois da fórmula V.V; nota e fórmula do cenário-base logo depois da regra 11.2;
no glossário (IES), "Ainda não implementado no AINU" trocado pela data e cobertura da implementação.

### 6.6 Pendências

1. Trocar o NCII provisório de Costa Rica e Paraguai (Latinobarómetro 2015) pela onda de 2018 ou 2020 (seção 4, item 6).
2. Ampliar o pipeline do N\* para os principais exportadores fora dos 30 (cobertura da seção 6.4).
3. No EcoPol v7, o Anexo 9 (teste F8) ainda diz que o IES não está implementado.

O robô do dia 6 recalcula o IES, o IVAT e os cenários (`python -m src.ivat`) depois de montar os painéis, e roda
`test_ivat.py` junto com `test_ivat_base.py` (decisão do autor de 13/12/2026).

## 7. IVAT de automação e interpretação (13/12/2026, `src/ivat_automacao.py`)

O IVAT busca a **isometria competitiva entre automação e trabalho** (Cap. 11.1). Como a decisão política depende da
leitura dos números, o IVAT é decomposto em três fatores, e a parte de automação é medida de três formas comparáveis
entre países.

### 7.1 Decomposição

1 + IVAT(A/B, X) = [L(A,X) / L(B,X)] × [núcleo(A) / núcleo(B)] × [(1 + λ(B,X)) / (1 + λ(A,X))]

| Fator | Mede | Coluna |
|---|---|---|
| L(A,X) / L(B,X) − 1 | glocalização: quanto do uso do setor cada país produz internamente | fator_glocalizacao |
| núcleo(A) / núcleo(B) − 1 | pilares sociais: NGII normalizado, NCII e NSII | fator_social |
| (1 + λ(B,X)) / (1 + λ(A,X)) − 1 | **automação × trabalho** (o "IVAT de automação") | fator_automacao |

Os três fatores multiplicados reproduzem o IVAT total.

### 7.2 Medidas de automação (λ)

| Medida | λ(A, X) | Comparável entre países? | O que capta |
|---|---|---|---|
| relativo (atual) | VA por trabalhador do setor ÷ VA por trabalhador da economia do próprio país | não | dualismo interno: país com média baixa tem λ alto em todo setor moderno |
| capital | (1 − s_L) / s_L, s_L = remuneração do trabalho ÷ VA do setor; então 1/(1+λ) = s_L | sim | quanto do valor produzido não volta ao trabalho, por automação **ou** por trabalho barato |
| va_usd | VA por trabalhador em US$ ÷ mediana do setor entre os países | sim | nível de produtividade, misturado com salários e preços (separa ricos de pobres) |
| robos | densidade de robôs ÷ mediana, só indústria de transformação | sim | automação direta; a tese prefere esta versão (Cap. 10.2) |

Com a medida "capital", o IVAT de automação é s_L(A) / s_L(B) − 1: é positivo quando o parceiro B paga ao trabalho uma
parte menor do valor que produz no setor.

### 7.3 Resultado

Parte da variação de ln(1 + IVAT) explicada por cada fator (`ivat_peso_fatores.csv`):

| Setores | Medida | Glocalização | Social | Automação |
|---|---|---|---|---|
| 7 grupos da Tabela 7.1 | relativo | 76% | 5% | 19% |
| | capital | 60% | 8% | 32% |
| | va_usd | 55% | 0% | 45% |
| 45 setores da OCDE | relativo | 50% | 6% | 45% |
| | capital | 42% | 10% | 48% |
| | va_usd | 55% | 2% | 43% |

As três medidas discordam entre si: correlação de Spearman de 0,38 (relativo × capital), 0,25 (relativo × va_usd) e
−0,03 (capital × va_usd). Exemplos do Brasil (IVAT de automação):

| Setor × parceiro | relativo | capital | va_usd |
|---|---|---|---|
| Eletrônicos × China | −40% | −17% | −15% |
| Eletrônicos × Índia | +232% | +77% | +19% |
| Eletrônicos × EUA | −13% | −21% | +259% |
| Autopeças × China | −3% | +116% | +11% |
| Vestuário × Vietnã | +31% | −19% | 0% |

### 7.4 Interpretação para a decisão política

1. **O IVAT da fórmula-base é sobretudo um instrumento de glocalização.** Nos grupos da Tabela 7.1, 55% a 76% da
   variação vem do L setorial, isto é, de quanto cada país depende de importação no setor, e não da automação. Um
   IVAT positivo pode significar apenas que B importa mais do que A naquele setor.
2. **O fator social pesa pouco** (0% a 10%): NGII, NCII e NSII mudam o nível do IES, mas quase não mudam a razão
   entre países dentro do setor.
3. **O λ atual não serve para isometria entre países.** Ele trata a Índia como muito automatizada em eletrônicos
   porque a média da economia indiana é baixa, e trata a China como menos automatizada que o Brasil.
4. **"va_usd" mede riqueza, não automação.** O IVAT de automação fica alto contra EUA e Alemanha em quase todos os
   setores; na prática seria uma tarifa sobre países ricos.
5. **"capital" é a medida mais próxima da preocupação da tese** (o valor que não volta ao trabalho e à reprodução
   social), mas não distingue automação de trabalho barato: Egito, Tailândia e Índia pagam a menor parte ao trabalho
   em eletrônicos. Na linguagem da Tabela 7.1, ela capta a "competição predatória com baixo custo social" junto com a
   automação.
6. **Só a densidade de robôs mede automação diretamente**, e ainda não há dado (seção 7.5).
7. **Recomendação de leitura:** publicar o IVAT de automação separado do IVAT total, sempre com a medida declarada, e
   não ler o IVAT total como medida de automação.

Cautelas dos dados: a parte do trabalho do TiM (LABR/VALU) fica em torno de 20% a 30% da economia, abaixo da parte do
trabalho das contas nacionais (perto de 50% nos países ricos), provavelmente por diferença de conceito; por isso só a
razão entre países é usada. Dez setores com parte do trabalho acima de 100% (erros da fonte, ex.: Costa Rica C29) ficam
de fora. O VA por trabalhador de Marrocos tem valores muito baixos em alguns setores (C19, C26).

### 7.5 Arquivos e pendências

| Arquivo | Conteúdo |
|---|---|
| `automacao_medidas.csv` | país × setor (45 + 7 grupos): L_setor, s_L, va_trab (US$), λ das quatro medidas |
| `ivat_automacao.csv` | pares A/B × grupos da Tabela 7.1 × medida: IES, IVAT total e os três fatores, importações |
| `ivat_peso_fatores.csv` | peso de cada fator por medida (grupos e 45 setores) |

Pendências:
1. **Densidade de robôs:** o IFR World Robotics é pago; os dados gratuitos (comunicados de imprensa) cobrem só os
   países do topo e mudam entre edições (a China foi revista de 567 para 193 robôs por 10 mil trabalhadores). Para
   usar, gravar `data/ivat/raw/ifr_densidade.csv` com colunas codigo, ano, densidade (robôs por 10 mil trabalhadores
   da indústria); o cálculo já lê o arquivo.
2. Decidir qual medida de automação entra no IES setorial da fórmula-base (hoje: relativo).
3. Os cenários do τ (seção 6.5) usam a fórmula-base; refazer com a medida escolhida.

## 8. Índice de Encargos e IVAT de encargos (13/12/2026, `src/ivat_encargos.py`)

Decisão do autor: a isometria competitiva entre automação e trabalho se mede pelos **encargos**, não pela renda nem
pelo líquido. O que importa é se B paga sobre o trabalhador, a máquina, o meio ambiente e a regulação o que A paga.
Exemplo do autor: a FIAT do Brasil, que paga INSS, FGTS, licenças, logística reversa e ESG, diante de uma montadora
que só importa da China. A assimetria entre o encargo do trabalho e o da automação é o centro ("a mágica"): a regra
tributária costuma cobrar do trabalhador e não da máquina, que ainda abate a depreciação (Acemoglu, Manera e Restrepo,
2020; valores a conferir no artigo antes de citar).

### 8.1 Blocos (pesos iguais, decisão do autor)

| Bloco | Indicador | Fonte (gratuita, CC BY 4.0) | Escala | Cobertura |
|---|---|---|---|---|
| trabalho | contribuições sociais (2000) + impostos sobre a folha (3000), governo geral, % do PIB | OCDE Global Revenue Statistics | mín–máx na amostra | 25 (faltam ETH, IND, IRN, RUS, SAU) |
| automacao | taxa efetiva marginal (EMTR) média sobre investimento em máquinas (TAN) e software (AWS), juros e inflação fixos | OCDE Corporate Tax Statistics | mín–máx | 26 (faltam ETH, IRN, MAR, RUS) |
| ambiente | Environmental Policy Stringency, 0 a 6 | OCDE | ÷ 6 | 18, só até 2020 |
| regulacao | qualidade regulatória (WGI RQ), 0 a 100 | Banco Mundial | ÷ 100 | 30 |

- **IE** = média dos blocos disponíveis, só com 3 ou 4 blocos (25 países).
- **favorecimento_maquina F** = trabalho − automacao, entre −1 e 1. F > 0: o trabalho carrega mais encargo que a
  máquina, em comparação com a amostra.
- **ivat_encargos(A/B)** = IE(A)/IE(B) − 1: positivo quando B produz com menos encargos que A.
- **gap_automacao(A/B)** = F(B) − F(A): positivo quando B favorece mais a máquina sobre o trabalho do que A.

Coleta: `scripts/ivat/coletar_encargos.py` → `data/ivat/raw/oecd_encargos.csv`, no robô do dia 6. Saídas:
`encargos_pais.csv` (país) e `ivat_encargos.csv` (pares A × B, com as diferenças por bloco e as importações de A
vindas de B, somadas sobre os setores).

### 8.2 Resultado (13/12/2026)

- **O Brasil tem a maior taxa efetiva sobre investimento em automação da amostra:** 58% em software e 27% em
  máquinas. EUA, Alemanha (software) e Polônia **subsidiam** a automação (taxa efetiva negativa, de −12% a −14% em
  software). O Brasil cobra muito do trabalho (8,7% do PIB) **e** da máquina; os EUA cobram 6,1% do PIB do trabalho e
  subsidiam a máquina.
- Favorecimento da máquina (F): Polônia +0,89, Alemanha +0,71, França +0,58, EUA +0,34; China −0,15; Brasil −0,50.
- Brasil diante dos principais fornecedores (gap de automação, ivat de encargos): China +0,35 e +9%; EUA +0,84 e +35%;
  Alemanha +1,21 e −15%; Argentina +0,29 e +21%; França +1,08 e −28%.
- Leitura: diante de todos os grandes fornecedores, o sistema do parceiro favorece mais a máquina sobre o trabalho
  do que o do Brasil. Pela métrica de encargos totais, o Brasil cobra mais que China, EUA e Argentina e menos que os
  europeus e o Japão, porque o bloco ambiental e o de regulação puxam o Brasil para baixo (ver cautelas).

### 8.3 Cautelas para a interpretação

1. **Ambiente:** o EPS mede sobretudo política de clima e energia (impostos sobre carbono e diesel, limites de
   emissão das usinas, apoio a renováveis). Não capta licenciamento ambiental, descarte e logística reversa nem ESG,
   que são o centro do exemplo da FIAT. Por isso o Brasil aparece com o menor rigor (0,89 de 6). Falta uma medida de
   exigência ambiental sobre a indústria.
2. **Regulação:** o WGI RQ mede a **qualidade** da regulação para o setor privado, não o **peso** das exigências; um
   valor alto pode significar regulação mais simples. O sinal pode estar invertido para o conceito do autor, e o mesmo
   indicador já entra no NSII.
3. **Trabalho em % do PIB** depende também da formalidade e da parte do trabalho na renda: países com muita
   informalidade (Indonésia, Nigéria) aparecem com encargo quase zero, o que é real para o trabalhador informal, mas
   não é a alíquota sobre o formal.
4. **EMTR** é a taxa da lei aplicada a um investimento-modelo (prospectiva), não o imposto efetivamente pago.
5. Os blocos são normalizados na amostra: o valor de um país depende dos outros.

### 8.4 Pendências

1. Medida de exigência ambiental sobre a indústria (licenciamento, descarte, ESG) com cobertura ampla e gratuita.
2. Decidir se o bloco de regulação fica, sai ou troca de sinal.
3. Camada setorial: ponderar o gap de automação pela intensidade de trabalho do setor (trabalhadores por milhão de
   US$ produzidos, já na base) e o bloco ambiental pela intensidade poluidora do setor.
4. Conferir os números de Acemoglu, Manera e Restrepo (2020) no artigo.

### 8.5 τ efetivo e assimetria direta (14/12/2026)

`encargos_pais.csv` ganhou `renda_trabalho_pib` (OIT, ILOSTAT LAP_2GDP_NOC_RT_A, coletada por
`coletar_encargos.py`), `tau_efetivo` = trabalho_pib ÷ renda_trabalho_pib (mesmo ano) e `assimetria_pp` = 100 × τ −
EMTR de máquinas e software. Definições e cautelas em `docs/ivat_nomenclatura.md`, seção 2.

## 9. L territorial (Simetria Reprodutiva), ao lado do L atual (14/12/2026, `src/l_territorial.py`)

Proposta do autor: L = (A × D × T × (1 − R))^(1/4), a operacionalização da **Simetria Reprodutiva Homem-Meio-ambiente**
(a circularidade geracional e a ambiental são a mesma estrutura). Decisão de 14/12/2026: calcular **ao lado** do L atual,
sem substituir. Análise de fontes e cautelas: `docs/privado/Analise_Fator_L_Simetria_Reprodutiva_141226.md`.

| Componente | Cálculo | Fonte | Cobertura |
|---|---|---|---|
| A, autonomia alimentar | min(1, Σ produção ÷ Σ (produção + importação − exportação)) de cereais, raízes, hortaliças e leguminosas, último ano com os quatro | FAOSTAT, Food Balance Sheets | 30 |
| D, densidade nutricional (proxy) | min(1, área orgânica % da área agrícola ÷ 20) | FAOSTAT, Land Use | 30 |
| T, 3-30-300 | pendente: sem fonte nacional comparável | — | 0 |
| 1 − R, ciclo hídrico (proxy) | esgoto doméstico tratado com segurança ÷ 100 | ONU, ODS 6.3.1 | 29 (falta IDN) |

L_terr = média geométrica dos componentes disponíveis (3 enquanto não houver T), cada um com piso de 0,05;
L_terr_arit = média aritmética (sensibilidade). Coleta: `scripts/ivat/coletar_l_territorial.py` →
`data/ivat/raw/l_territorial.csv`; saída `data/ivat/processed/l_territorial.csv`, com L_atual, ies_atual (= L_atual ×
núcleo) e ies_terr (= L_terr × núcleo) lado a lado. O IVAT, o IES e a EIS publicados continuam com o L atual.

Resultado de 14/12/2026 (29 países):
- **O L territorial não se relaciona com o L atual** (Spearman −0,08): mede outra coisa (fechamento de ciclos
  ambientais, não dependência de importação).
- Maiores: Austrália 0,89, Suécia 0,85, Itália 0,78, Alemanha 0,78, França 0,74. Menores: Etiópia 0,13, Costa Rica
  0,15, Arábia Saudita 0,18. Brasil 0,28 (A = 1, orgânico 0,43% → D = 0,02, esgoto tratado 43%).
- **D domina:** quase todos os países têm menos de 5% de área orgânica, D fica perto de zero e o piso de 0,05 decide.
  Com o limiar de 20%, só a Itália chega perto de 1.

Cautelas:
1. A área orgânica da Austrália (14,6%) é sobretudo pastagem extensiva certificada, não lavoura de alimentos; a parcela
   orgânica da **lavoura** (FAOSTAT, item 6668) seria mais fiel à densidade nutricional.
2. A é limitado a 1: grandes exportadores (ARG 1,92, AUS 1,90, PRY 1,55) ficam iguais a quem só se abastece.
3. 1 − R mede tratamento de esgoto, não a remoção de hormônios (EE2), que o tratamento convencional não completa.
4. Sem T, o índice tem três dos quatro componentes previstos.

Princípios do autor (14/12/2026), já aplicados:
- **L é penalização, nunca bônus.** Cada componente é limitado a 1, que é o **parâmetro de referência** (ciclo fechado);
  L ≤ 1, e L = 1 só quando todos os parâmetros são atendidos. Parâmetros atuais: A = 1 com autossuficiência em staples
  (produção ≥ consumo); D = 1 com 20% ou mais de área orgânica; 1 − R = 1 com todo o esgoto tratado com segurança;
  T = 1 com os três limiares do 3-30-300.
- **Índice de alteração = 1 − L** (coluna `indice_alteracao`): 0 = harmonização plena; 0,60 = 60% da robustez potencial
  perdida pela não restauração das condições materiais da reprodução.
- **Escala territorial.** O L é da unidade onde a URSS opera (cidade, região, bacia); L_nacional = Σ w_i·L_i, com w_i =
  parcela da população ou da coorte formadora. Com dado só nacional, a coluna `resolucao` registra "nacional
  (territorial não alcançada)".
- O autor define o L como **um fator só**: o Fator de Glocalização com seu valor de reprodução geracional-ambiental.
  Como juntar a retenção de valor do L atual (1 − importações/PIB) aos componentes territoriais está pendente.

Pendências: decisão do autor sobre onde o L territorial entra (IES e EIS por país, ou bloco ambiental do Índice de
Encargos); D pela lavoura orgânica e limiar; fonte para T; fonte direta para R.

## 10. Decisões de 14/12/2026 aplicadas (respostas do autor às 23 dúvidas)

Lista completa no arquivo privado de decisões. Já aplicadas no cálculo:

**Fator L único** (`l_territorial.csv`), em paralelo ao L atual até substituí-lo no IES e na EIS:
L = (G × A × D × T × (1 − R))^(1/5) ≤ 1, com G = L atual (1 − importações/PIB). D passa a ser a **lavoura** orgânica
(FAOSTAT, área de lavoura orgânica ÷ área de lavoura; Japão e Coreia sem o dado usam a área agrícola total, coluna
`fonte_D`). T pendente: "4 de 5". Piso de 0,05 e média geométrica oficial; aritmética só como sensibilidade. Coleta
anual (janeiro).

| | L único | Índice de alteração |
|---|---|---|
| Itália, Suécia, França | 0,75 · 0,72 · 0,71 | 0,25 · 0,28 · 0,29 |
| Alemanha, Polônia, China | 0,66 · 0,56 · 0,52 | |
| EUA, Austrália | 0,49 · 0,44 | |
| **Brasil** | **0,37** | **0,63** |
| Etiópia, Vietnã, Congo | 0,23 · 0,24 · 0,25 | |

Sem dado: Indonésia (sem esgoto tratado, ODS 6.3.1) e Nigéria (sem G). A Austrália cai (0,89 → 0,44) porque a lavoura
orgânica dela é 0,2%; os 14,6% eram pastagem. O Brasil aparece com 0 de lavoura orgânica na FAO (a conferir).

**IVAT por setor com o fator territorial** (`ivat_l_comparacao.csv`, decisão 2): 1 + IVAT_novo = (1 + IVAT) ×
ft(A)/ft(B), com ft = média geométrica de A, D, T e 1 − R. Brasil × Alemanha em eletrônicos: +74% → −29%; Brasil × China
em eletrônicos: −69% → −80%. Os países europeus fecham mais os ciclos ambientais, e isso inverte o diagnóstico.

**Índice de Encargos** com **três blocos** (decisões 13 e 14): trabalho, automação e ambiente. Regulação retirada
(fica como referência). Ambiente = média geométrica de D e 1 − R do Fator L; o EPS da OCDE fica como referência
(`ambiente_eps`). IE em 23 países (Indonésia sai por falta do esgoto tratado).

**Farol da automação** (`farol_automacao`, decisão 18, provisório): assimetria entre −5 e +5 pontos = isonomia; acima
de +5 = máquina favorecida (POL, DEU, USA, FRA, GBR, CHL, SWE); abaixo de −5 = trabalho favorecido (IDN, AUS, BRA, MEX,
ZAF, KOR, NGA, EGY, JPN, THA); isonomia: ITA, VNM, PRY, CRI, CHN, ARG.

**Núcleo de calibração** (decisão 20): 17 países, coluna `nucleo_calibracao` em `ies_pais.csv` e `l_territorial.csv`.
A Indonésia, do núcleo, está sem L único e sem IE por falta do esgoto tratado.

Próximos passos decididos: bloco trabalhista da taxa aplicada (jornada, descanso, férias, 13º, encargos do empregador,
aviso prévio; OIT e SSA), taxa de imputação t com a queda de trabalhadores por unidade produzida (OCDE 2018–2022),
substituição do L no IES e na EIS.

## 11. Taxa aplicada · bloco trabalhista (14/12/2026, `src/ivat_trabalhista.py`)

Decisões 8 a 11 do autor: sem desconto, base em % do custo de produção do setor, crédito integral do que o produtor de
fora já cumpre na origem.

**Fontes.** Banco Mundial, *Employing Workers* (EW20, coleta de maio de 2019, caso-padrão de trabalhador da indústria;
por cidade nos países grandes, e o país é a média das cidades): jornada diária, dias por semana, adicional de hora
extra, férias, aviso prévio e indenização. OIT, ILOSTAT: horas semanais efetivamente trabalhadas na indústria. τ
efetivo do Índice de Encargos. Coleta: `scripts/ivat/coletar_trabalhista.py` → `data/ivat/raw/trabalhista.csv`.

**Cálculo.**
- Custo dos deveres por hora, sem o salário: C(c) = [1 + τ + férias + rescisão + 13º] ÷ horas.
  Férias = dias ÷ 260; rescisão = (aviso + indenização, em semanas) ÷ (52 × 5,3 anos de casa); 13º = 0, pendente.
  Horas: OIT indústria; sem ela, OIT total (AUS, JPN, MAR); sem ela, jornada legal × 5 dias (CHN, SAU).
- Falta de B diante de A: gap = max(0, C(A)/C(B) − 1).
- Sobretaxa de A sobre B no setor X = s_L(B,X) × gap, com s_L = remuneração do trabalho ÷ produção do setor em B
  (OCDE, 2022).
Saídas: `trabalhista_pais.csv` e `ivat_trabalhista.csv` (pares A × B × 7 grupos da Tabela 7.1, com importações).

**Resultado (25 países).** Deveres sobre o salário: França 44%, Polônia 46%, Alemanha 42%, Suécia 41%; Brasil 30%;
China 25%; EUA 11%; Tailândia 18%. Por hora (com as horas trabalhadas), o Brasil fica no meio da amostra. Brasil diante
dos fornecedores, falta por hora: Tailândia 29%, Vietnã 22%, África do Sul 23%, EUA 19%, México 18%, China 4%, Coreia 3%.
Quem teria a cobrar do Brasil: Alemanha, França, Itália, Japão, Polônia, Suécia, Austrália e Argentina.
A sobretaxa em % do custo de produção é pequena (mediana de 0,2% a 2,3% contra os maiores fornecedores do Brasil),
porque a parte do trabalho no custo de produção (s_L) da OCDE é baixa.

**Cautelas.**
1. A China entra com 40 h (jornada legal); a prática industrial chinesa é maior, então a falta da China está
   subestimada. Sem dado de horas da OIT para a China.
2. O FGTS (8% da folha) não é tributo nas contas da OCDE e não está no τ do Brasil; outros fundos obrigatórios
   (Chile, Austrália) também ficam fora.
3. O 13º salário (e aguinaldos) não está em nenhuma fonte gratuita comparável: pendente.
4. A rescisão é um limite superior (supõe dispensa ao fim do tempo médio de casa).
5. A remuneração do trabalho do TiM (LABR) parece baixa em nível (seção 7.4); a sobretaxa em % da produção herda isso.
6. EW20 é de 2019 e não tem atualização prevista; a revisão semestral dependerá de outra fonte para a legislação.
7. Índia, Rússia, Irã, Etiópia e Arábia Saudita ficam sem custo por hora por falta de τ.
