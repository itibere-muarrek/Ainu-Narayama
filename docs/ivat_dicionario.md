# Base de dados do IVAT: dicionário (fase 1)

Base separada da base do N\*, em `data/ivat/`, para abastecer o IVAT (Imposto sobre Valor Agregado Tecnológico) do
EcoPol v6 (Cap. 11, Apêndice 2 e Anexo 7). Atualizada pelo robô do **dia 6** (`.github/workflows/atualizar_ivat.yml`),
com o mesmo protocolo de autorização dos outros robôs (`docs/protocolo_atualizacao.md`).

Fase 1 (esta): **dados**. Os componentes do IES por país e por setor e o comércio bilateral. Fase 2: o **cálculo**
do IES setorial e do IVAT, depois do NCII (WVS) e das decisões em aberto da seção 5.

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
6. Costa Rica, África do Sul, Congo, Paraguai e Arábia Saudita não estão em nenhuma das duas rodadas. Candidata para a
   Costa Rica: Latinobarómetro (mesmas perguntas de confiança, escala parecida).

Proposta de NCII (13/12/2026, para o autor confirmar): média entre a proporção que confia na maioria das pessoas e a
proporção média que confia "muito" ou "bastante" na polícia, nos tribunais, no governo e no parlamento.

## 5. Em aberto para a fase 2 (decisões do autor)

1. **Escala do NGII no IES.** O NGII_Obs vai de cerca de 0,5 a mais de 5; NCII e NSII ficam em [0, 1]. Na média
   geométrica, o NGII domina. Opções: usar o N\*_Obs no lugar do NGII, limitar o NGII, ou normalizar
   (por exemplo, NGII / (1 + NGII)).
2. **Ano de referência** quando as fontes diferem (NTA de 2008 a 2024, TiVA até 2024, TiM até 2022, WVS de 2017 a 2022).
3. **Setores do IVAT:** os 45 da OCDE ou um agrupamento próximo ao da Tabela 7.1 (eletrônicos, vestuário,
   autopeças, alimentos processados, farmacêuticos, máquinas, alimentos frescos).
4. **Parceiros B:** o IES do parceiro exige NGII, que o AINU só tem para os 30 países. Ampliar o pipeline do N\* para os
   principais exportadores, ou limitar o IVAT aos parceiros entre os 30.
5. **NCII:** confirmar a proposta da seção 4.
