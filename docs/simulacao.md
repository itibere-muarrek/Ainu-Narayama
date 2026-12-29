# Simulação geracional (ainu.systems — beta)

Página separada (`app/ainu_systems/pages/1_Simulacao.py`), só para usuários
logados. Decisões do autor: a simulação altera **apenas a TFR**; idades e
mortalidade de 2024, sem migração (regra de 2026-12-29, a mesma da home do
narayama.live); horizonte de **dois ciclos geracionais** (2024 → 2049 → 2074).

## O que ela faz

1. O usuário escolhe um país (os 11 do panorama) e uma TFR-alvo.
2. Na tendência mantida, a TFR segue a queda medida desde o seu ponto mais
   alto entre 1999 e 2024, no mesmo ritmo. No cenário, converge **linearmente**
   ao alvo em 25 anos, a partir do ano em que o N* do país cai abaixo de 0,71,
   e permanece (mesma convenção do P_eq — `definitions.md`, seção 8).
3. O motor projeta a população por idade simples e sexo e calcula, ano a ano,
   o N* pela mesma cadeia do projeto (NGII_Obs → N_Base →
   N*_Obs = √N_Base).
4. A página mostra o resumo (2049 e 2074), três leituras de **ponto de
   virada**, e gráficos (população, N* sobre as 5 zonas, nascimentos e óbitos,
   estrutura etária com as faixas Pop_Base/Pop_Topo).

**Cenário, não previsão.** Responde "o que aconteceria *se* a TFR fizesse esta
trajetória, com idades e mortalidade de 2024 e sem migração".

### Pontos de virada (os três são calculados)
- nascimentos passam a superar óbitos (saldo natural de negativo a positivo);
- população: ano do pico (se depois cai) e ano em que a queda termina;
- N* alcança 0,90 (piso do PEA), de baixo para cima.

Quando o evento não ocorre, a página diz o que acontece em vez de "não ocorre"
(ex.: "já ≥ 0,90 em 2024; abaixo a partir de 2063").

## Método (`src/tendencia.py`)

Componentes de coorte, passo anual, a partir da população de 2024 por idade e
sexo. Sobrevivência: mortalidade de 2024. Nascimentos: fecundidade por idade de
2024, escalada pela TFR do ano. Sem migração. A população para no limite de
36,2 pessoas por hectare arável (Egito, 2023). RD Congo segue a queda medida no
Egito. `python test_tendencia.py` confere os 30 países com os números da home
do narayama.live (`scripts/narayama_live/home/dados.json`).

## Motor com a projeção da ONU (`src/projecao.py`: Paper 3 e validação)

Componentes de coorte, passo anual de 1º de julho a 1º de julho:

- **Sobrevivência:** `P(a+1,t+1) = P(a,t)·S(a,t) + M(a+1,t+1)`; `S` usa a taxa
  de mortalidade da ONU (óbitos/população por idade e sexo) média ao longo da
  diagonal de Lexis. Para a idade 0, só a fração `W_INFANTIL = 0,25` da taxa
  atinge a coorte presente em 1º de julho (os óbitos de idade 0 do ano-calendário
  incluem recém-nascidos que ainda não existiam); `W_INFANTIL` foi calibrado
  contra o saldo migratório oficial (grade 0,15–0,75), então a validação V2 não
  é independente para essa idade — a V4 é.
- **Migração:** `M` é o resíduo que faz o modelo reproduzir a projeção média da
  ONU, em número absoluto por idade/sexo/ano (confere com o `NetMigrations` da
  ONU — ver V2 da validação).
- **Nascimentos:** fecundidade por idade da ONU × mulheres em cada grupo
  quinquenal, escalada por `TFR_cenário/TFR_ONU` (preserva o padrão etário) e
  calibrada ao total oficial de nascimentos (`c(t)`, entre 0,99 e 1,01).
- **N\*:** cortes de Pop_Base/Pop_Topo calculados **na hora** a partir de
  `COMPOSICAO_PERFIL_POR_PAIS`; valor observado (N*_Obs), sem ajustes de falseabilidade.

## Ajuste à mão dos perfis (até 3 por país)

`COMPOSICAO_PERFIL_POR_PAIS` em `src/config.py` já guarda até 3 perfis
(A–E) por país, com pesos que somam 1. Na simulação os cortes etários são
recalculados a partir dela a cada execução, então **editar um peso tem efeito
imediato**, sem refazer nenhum arquivo. A própria página tem um painel
"Ajuste à mão" para testar outra composição sem mexer no código.

Observação: nos números *de produção* (`data/raw/un_wpp.csv` → `n_index_2024.csv`)
Pop_Base/Pop_Topo continuam pré-calculados por `scripts/build_un_wpp_raw.py`;
mudar a composição ali exige rodar esse script.

Limite conhecido: os perfis são definidos por faixas de TFR (Tabela 14); na
simulação a composição fica **fixa** mesmo quando a TFR muda muito.

## Dados e validação

- `scripts/build_projecao_inputs.py` → `data/processed/projecao_inputs.npz`
  (30 países, ~5 MB, versionado). Lê os dumps da ONU em `data/raw/_cache`:
  `proj.csv.gz` (população por idade), `deaths_proj.csv.gz` (óbitos por idade),
  `fertility_age5.csv.gz` (fecundidade por idade), `demographic_indicators.csv.gz`.
- `scripts/validar_projecao.py` → `docs/validacao_projecao.md` (relatório) e
  `docs/validacao_projecao.json` (números que a página exibe — nada escrito à
  mão). Resumo atual: calibração de nascimentos até 0,98%; N* de 2024 do motor
  vs produção ≤ 0,03%; cenário sem migração vs variante "Zero migration" da
  ONU (teste independente): 0,36% (mediana), 1,12% (máximo); migração residual
  vs `NetMigrations`: mediana 3 mil/ano, máximo 30 mil/ano.
- **Diferença vs o P_eq anterior a 29/12/2026 (2,6% mediana, 4,5% máx.):** explicada
  pelo *efeito de eco* — o método antigo escala os nascimentos pela razão de
  TFRs e não deixa os nascimentos de hoje mudarem o número de mulheres férteis
  25 anos depois. Teste (V6): com o eco desligado o motor reproduz o P_eq antigo
  em 0,54% (mediana).
- `python test_projecao.py` — testes que rodam só com o repositório.

A página já mostra os 11 países do panorama mais Costa Rica e Paraguai. Ampliar para os 30: editar
`PAISES_SIMULACAO` na página (os insumos já cobrem os 30).

## Acesso (beta: Visitor1..Visitor6)

Ver `src/auth.py`. Gere logins com `python scripts/gerar_credenciais.py`:
senhas em texto em `~/ainu_credenciais/senhas_AAAAMMDD.txt` (fora do git;
entregar por canal separado) e hashes em `AINU_USERS_AAAAMMDD.json` — o
conteúdo deste vai na variável `AINU_USERS` do serviço `ainu-systems` no
Render. Rodar de novo gera senhas novas para todos.

A senha única (`AINU_SYSTEMS_PASSWORD`, modo legado) continua valendo, com um
login próprio: usuário definido pela variável `AINU_LEGACY_USER`. Para
desativá-la, apague `AINU_SYSTEMS_PASSWORD` no Render.

## Idiomas

Textos da página em PT e EN (fonte) e es, fr, it, ko, ja, zh, fi
(`src/i18n_simulacao_outros.py`). As 7 traduções foram feitas por IA, **sem
revisão de falante nativo**; revisar antes de divulgar fora do beta. Um teste
(`test_projecao.py`) garante que nenhuma chave fica sem idioma e que os
marcadores de formato são idênticos.

## Limites (também exibidos na página)

Só a TFR varia; ajustes de falseabilidade constantes; composição de perfis
fixa; cenário condicional; TFR é medida de período (sem efeito de calendário);
controle de
acesso simples (sem recuperação de senha nem 2FA).

## Emprego por criança e curva em J (Paper 3, página 8)

Página `app/ainu_systems/pages/8_Emprego_por_Crianca.py` (só para usuários logados), cálculo em `src/emprego_paper3.py`, testes em `test_emprego_paper3.py`.
Parte econômica do working paper "O emprego que nascerá": empregos brutos por criança adicional (consumo médio de um Descendente × intensidade de emprego da ICIO 2019),
ciclo do casal e curva em J da renda dos Estruturadores (renda na Meta menos na Tendência, menos o custo das crianças adicionais pelo déficit do ciclo de vida de 0 a 22 anos).
Controles: país, TFT-alvo, anos de rampa, deslocamento de outros gastos, número de filhos e retorno da demanda. Método e fórmulas: https://ainu.systems/metodo-paper3/ ; valores do paper: .../calculos/.

- **Itália** (NTA 2008, portal) reproduz o paper (fundo −10,3% em 2059; volta a superar a Tendência em 2078). **Coreia do Sul** usa o perfil KOSIS 2024, como o paper v2.7 (fundo −20,9% em 2060; volta em 2081). O paper v2.6 usava a NTA 2019 do portal (−19,7% em 2059).
- **Costa Rica**: o perfil por idade do CCP-UCR não é redistribuído; a página usa parâmetros agregados (razão custo/renda e razão de consumo, perfis planos). A aproximação fica a cerca de 0,4 ponto percentual do vale do paper.
- As constantes derivadas da ICIO 2019 e do ILOSTAT (consumo por pessoa, intensidade de emprego, retorno da demanda) são valores do paper v2.7 em `PARAMETROS`; os arquivos brutos não estão no repositório.
- Empregos são tetos de demanda (brutos); o custo é limite superior; cenário condicional, não previsão.
