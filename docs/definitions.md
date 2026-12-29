# Definições técnicas — AINU.Systems

Texto de referência do que o sistema calcula hoje. Cada fórmula aponta para o código que a implementa.
O texto de origem é a pesquisa independente "Do Dilema de Narayama ao Oikoceno Civilizacional" (V1_1, Anexo 9 — PQDF-N\*);
quando o código e o texto divergem, vale o texto, e a divergência é registrada na seção 9.

## 1. Cadeia de cálculo

```
NGII_Obs      = (Pop_Base / Pop_Topo) × (Nascimentos / Mortes)
N_Base        = NGII_Obs × Fator_Geracional
N*  (N*_Obs)  = √N_Base
```

O valor publicado é sempre o **N\*_Obs**: calculado direto das fontes oficiais, sem hipóteses contrafactuais
(PQDF-N\*, camada A). Os três ajustes do protocolo (migração, inércia e políticas) entram **só como cenários separados** (seção 6).

Exemplo (Brasil, 2024, UN WPP 2024): NGII_Obs = 2,9493; Fator_Geracional = 0,6913; N_Base = 2,0387; **N\*_Obs = 1,4278**.

Implementação: `src/indices.py` (`calcular_ngii_obs` calcula a razão do NGII, `calcular_n_base`, `normalizar_n_base`),
`src/data_pipeline.py` (`executar_pipeline_completo`, `executar_pipeline_historico`).

## 2. Entradas

- **UN World Population Prospects 2024**, variante média: população por idade simples, nascimentos, mortes, TFR
  (`scripts/build_un_wpp_raw.py`, saída em `data/raw/un_wpp*.csv`).
- **Pop_Base e Pop_Topo** vêm de uma composição ponderada de até 3 perfis estruturais A–E por país
  (`COMPOSICAO_PERFIL_POR_PAIS` em `src/config.py`; cortes etários por perfil: A 0–16/44+, B 0–18/55+, C 0–21/60+,
  D 0–23/62+, E 0–25/65+; média ponderada com arredondamento round-half-up).
- **Migração** (`scripts/build_migracao_raw.py`): estoque de migrantes da ONU, usado só como referência do cenário migratório.

## 3. NGII_Obs

Índice de Potência Geracional observado: razão entre a coorte formadora (Pop_Base) e a coorte ascendente (Pop_Topo),
multiplicada pela razão nascimentos/mortes. Sem ajuste algum.

## 4. Fator_Geracional

```
Fator_Geracional(i,t) = TFR(i,t) / TFR(i,t−25)
```

Acima de 1: a fecundidade melhorou frente à geração anterior; abaixo de 1: piorou. Implementado em `calcular_fator_geracional`.

## 5. Fator_Alocativo e farol institucional

```
Fator_Alocativo = C(0–25) / C(65+)       farol: (+) > 1,10 · (n) 0,90–1,10 · (−) < 0,90
```

**Definição do autor de 19/12/2026.** C é o consumo total por idade do NTA (público e privado juntos), ponderado pela população de
2024 (UN WPP 2024, variante média) e somado nas faixas etárias **fixas** 0–25 e 65+ (não a composição de perfil do país). O
consumo do NTA já soma o que é financiado por renda do trabalho, pensões, patrimônio e transferências públicas e privadas; é o
mesmo consumo total (privado mais público) do CFCc. O farol indica se o ambiente institucional favorece o futuro (+), mantém
equilíbrio (n) ou reforça tendências gerontocráticas (−), e não altera o valor de N\*. A divisão entre público e privado, para
conferência, está no próprio NTA. Substituiu, em 19/12/2026, o proxy do déficit do ciclo de vida (C − YL) de 09/12/2026, que
tinha a mesma cobertura mas exigia a renda do trabalho e misturava necessidade com financiamento.

Não faz parte do N_Base: é reportado à parte.

**Cobertura: 26 dos 30 países** — os 24 com perfil NTA por idade simples (`src.nta_derivados.NOME_NTA`) mais ETH e PRY, cujo C do
portal está em `data/raw/nta_transferencias_ihc.csv` (`FAROL_PAISES_EXTRA`). Os outros 4 (COD, EGY, MAR, SAU) ficam com
farol `None` ("s/d") — lacuna documentada, não um valor estimado: o portal lista COD, EGY e MAR sem perfil de consumo
total, e a Arábia Saudita não consta no portal. Os anos dos perfis são de 2004 (Índia) a 2024 (Coreia do Sul) e acompanham cada valor.

Resultado de 2024: `+` em 19 países (de 1,16 na Suécia a 17,2 na Etiópia), `n` em Polônia (1,00), Reino Unido (0,98) e EUA (0,94), `−`
em França (0,8996), Alemanha (0,71), Itália (0,68) e Japão (0,50). Valores altos (Etiópia, Nigéria) refletem o grande peso da população jovem.

Implementação: `src.nta_derivados.fluxo_etario_farol` (C(0–25), C(65+)) alimenta `calcular_fator_alocativo` e
`classificar_farol_alocativo` (`src/indices.py`), chamados em `src.data_pipeline.executar_pipeline_completo`.

**Versão líquida (11/12/2026, fora do N* e do farol publicados).** Com as transferências públicas por idade do NTA
(`data/raw/nta_transferencias_ihc.csv`, 20 países), o Fator_Alocativo líquido é Σ₀₋₂₅ (TGI − TGO)·pop ÷ Σ₆₅₊ (TGI − TGO)·pop,
população da ONU de 2024 (`src/nta_transferencias.py`; saída em `data/processed/indices_sistemicos_2024.csv`). Ele mede a alocação das
transferências públicas (não o consumo total) e por isso discorda do Farol: em países como ARG, BRA, CHL, CHN, CRI e KOR o consumo total vai mais para os jovens, mas as transferências públicas líquidas vão mais para os idosos. Não é o farol publicado.
Nenhum substitui o outro sem decisão do autor. Detalhes e limites: [`indices_sistemicos.md`](indices_sistemicos.md).

## 5-bis. Fator L, λ e EIS (11/12/2026)

L = 1 − importações/PIB (limitado a [0, 1]); λ, "Proxy de Produtividade Industrial" = (valor adicionado da indústria, % do PIB) ÷
(emprego na indústria, % do emprego), adimensional (WDI, `src/glocalizacao.py`); EIS = [I_HC(0–25) ÷ C(65+)] × L × 1/(1+λ), com I_HC =
gasto público e privado em educação e saúde (NTA), sem as horas parentais. 23 países; limiares dos regimes não calibrados. Fonte, formas
canônicas adotadas e limites: [`indices_sistemicos.md`](indices_sistemicos.md) e [`nta_transferencias_fonte.md`](nta_transferencias_fonte.md).

## 6. PQDF-N\* (qualidade, decomposição e falseabilidade)

Camadas do protocolo (EcoPol V1_1, Anexo 9):

- **A — Observada:** NGII_Obs, N_Base e N\*_Obs, das fontes oficiais. É o valor publicado.
- **B — Corrigida:** correção documentada de completude registral (`B_corr = B_reg / c_B`). Fora do pipeline da ONU, cujos nascimentos já são estimativas; reservada a análises com dado nacional (INEC, SINASC). Não implementada.
- **C — Decomposta:** cenários separados para migração, inércia e políticas. Implementados como cenários
  unitários `N*_k = √(NGII_Obs × (1 − a_k) × Fator_Geracional)` (colunas `n_estrela_mig/ine/pol`), com os valores de
  `AJUSTES_FALSEABILIDADE_POR_PAIS` em `src/config.py`. Esses valores são **dados pelo autor**, sem fonte automatizável;
  não são estimativas.
- **D — Estrutural:** exige evidência de nível A ou B. Não reportada.
- **E — Falsificável:** testes F1–F9. Execução e limites em [`testes_pqdf_n_estrela.md`](testes_pqdf_n_estrela.md).

Observação de método: o sub-registro não é ajuste do pipeline. Pelo texto, ele corrige o numerador (`B_corr = B_reg / c_B`) e só se aplica a dado nacional de nascimentos.

## 7. Zonas

Classificação em 5 zonas, na escala do N\* (`classificar_zona_5` recebe o N_Base; a raiz é monotônica):

| Zona | N\* | N_Base |
|---|---|---|
| Colapso de Narayama (PEC) | < 0,71 | < 0,50 |
| Tensão Acelerada | 0,71–0,90 | 0,50–0,81 |
| Ponto de Equilíbrio Autossustentável (PEA) | 0,90–1,40 | 0,81–1,96 |
| Tensão Populacional | 1,40–2,00 | 1,96–4,00 |
| Saturação por Excesso de Contingente (PEEC) | ≥ 2,00 | ≥ 4,00 |

O PEEC também é diagnosticado por TFR > 2,8. **As zonas são provisórias** (teste F4, seção 6): a ordenação dos países é estável,
mas a zona de vários países muda com pequenas escolhas metodológicas.

## 8. Normalização, série histórica e convergência

- **Raiz quadrada** (decisão de 2026-07-09): preserva a ordenação, não usa constante arbitrária e mantém N_Base = 1 como ponto fixo.
- **Série histórica** (`n_index_historico.csv`): quinquenal, 1990–2024; para anual, trocar `ANOS_ALVO_HISTORICO` em `src/config.py`.
- **P_tendência e P_eq** (regra do autor, 29/12/2026): P_tendência é a população de 2074 com a tendência mantida: a TFR segue a queda medida
  desde o seu ponto mais alto entre 1999 e 2024, no mesmo ritmo. P_eq é a população de 2074 com a volta a 2,1: a volta começa no ano em que o
  N\* do país cai abaixo de 0,71, chega a 2,1 em 25 anos e permanece; até lá, vale a tendência mantida. Nos dois casos: idades e mortalidade
  de 2024, sem migração, e teto de 36,2 pessoas por hectare arável (Egito, 2023). RD Congo segue a queda medida no Egito. Cenário, não previsão.
- **Simulação por coorte:** `src/tendencia.py`; método em [`simulacao.md`](simulacao.md), validação em [`validacao_projecao.md`](validacao_projecao.md).

## 9. Diferenças conhecidas entre código e texto

1. O N\*_Estrutural e a camada B do PQDF-N\* não estão implementados.
2. O proxy de migração (estoque de imigrantes, não nascimentos de mães imigrantes) difere da definição do texto.
3. Testes F6 e F9 não foram executados e o F3 só de forma exploratória (14/11/2026, fora do script); F8 é parcial (só o EIS, sem o IES); F2, F5, F7 e F10 foram executados em 11/12/2026 com
   especificações e limiares definidos no mesmo dia, sem pré-registro externo. Ver [`testes_pqdf_n_estrela.md`](testes_pqdf_n_estrela.md).
4. O Fator_Alocativo e o farol têm dado para 26 dos 30 países (consumo total C(0–25)/C(65+) do NTA); a versão líquida cobre 20 e o EIS, 23.
   O IES está implementado em `src/ivat.py` (por país e por setor); o F8 do PQDF-N\* testa só o EIS.
5. A composição de perfis é escolha do autor e fica fixa na simulação, mesmo quando a TFR muda muito.

## 10. Referências

- UN DESA, *World Population Prospects 2024* — population.un.org/wpp
- UN DESA, *International Migrant Stock 2024*
- Pesquisa independente "Do Dilema de Narayama ao Oikoceno Civilizacional" (V1_1), Anexo 9 (PQDF-N\*)
