# Protocolo de atualização de dados (robô mensal)

O AINU.Systems tem um robô que verifica as fontes de dados todo mês. Ele **nunca publica sozinho**: quando encontra
alguma mudança, abre um **pedido de autorização** (Pull Request no GitHub), e só o autor decide se os dados novos
entram no site. Este documento descreve o que o robô faz, como ele avisa e como autorizar ou recusar.

## 1. Calendário

| Quando | Workflow | O que verifica |
|---|---|---|
| **Dia 1, 00:00 (Brasília)** | `.github/workflows/atualizar_dados.yml` ("Robô dia 1: N\* e NTA") | UN WPP, UN Migrant Stock, portal NTA, lembrete de IPSS e KOSIS |
| **Dia 2, 00:00 (Brasília)** | `.github/workflows/atualizar_indices.yml` ("Robô dia 2: Fator L, λ e EIS") | Banco Mundial (WDI) |
| **Dia 6, 00:00 (Brasília)** | `.github/workflows/atualizar_ivat.yml` ("Robô dia 6: base do IVAT") | Banco Mundial (WGI, NSII), OCDE (TiVA e TiM), lembrete do WVS (NCII) |

O dia 6 é de propósito: a base do IVAT usa o N\*, o L e o λ dos dias 1 e 2, e os dias 3 a 5 ficam para aprovar
esses pedidos antes. A base do IVAT está descrita em `docs/ivat_dicionario.md`.

O horário é 03:00 UTC. O GitHub pode atrasar tarefas agendadas em algumas horas. Para rodar fora do calendário:
aba **Actions**, escolher o workflow e clicar em **Run workflow**.

Em repositório público, o GitHub desliga os agendamentos depois de 60 dias sem nenhum commit. Se isso acontecer, o
GitHub avisa por e-mail; basta reativar na aba Actions.

## 2. Fontes e o que o robô faz com cada uma

| Fonte | Dado | Como o robô trata | Arquivo |
|---|---|---|---|
| UN World Population Prospects 2024 | Pop_Base/Pop_Topo, nascimentos, óbitos, TFR (base do N\*) | **Coleta** e recalcula | `data/raw/un_wpp.csv`, `un_wpp_historico.csv`, `convergencia_un.csv` |
| UN WPP, revisões futuras (2026, 2028, 2030) | Revisão nova | **Vigia**: avisa 🔴 quando sair; os scripts precisam ser adaptados à mão | `data/robo/estado_dia1.json` |
| UN WPP 2024, arquivos em uso | Republicação (correção) pela ONU | **Vigia**: avisa 🟡 | `data/robo/estado_dia1.json` |
| UN International Migrant Stock 2024 | % de imigrantes (proxy do ajuste migratório) | **Coleta** e **vigia** revisão nova | `data/raw/migracao_un.csv` |
| Portal NTA (ntaccounts.org) | Lista de países e variáveis | **Vigia**: avisa 🟡 se mudar. O portal não informa ano nem revisão dos perfis; a coleta é manual (`docs/nta_perfis_fonte.md`) | `data/robo/estado_dia1.json` |
| IPSS (Japão) e KOSIS (Coreia do Sul) | NTA nacional | **Lembrete** mensal no relatório; sem verificação automática | — |
| Banco Mundial, WDI | Importações, indústria (Fator L e λ) | **Coleta**, **vigia** a data de atualização e recalcula o EIS | `data/raw/wdi_glocalizacao.csv` |

Quando os dados mudam, o robô recalcula:

- **Dia 1:** N\*_Obs (`data/processed/n_index_2024.csv`), série histórica (`n_index_historico.csv`), ranking da home,
  testes PQDF-N\* e o teste do ranking.
- **Dia 2:** índices sistêmicos (`data/processed/indices_sistemicos_2024.csv`, `docs/indices_sistemicos.md`),
  testes PQDF-N\* e o teste dos índices.
- **Dia 6:** painéis da base do IVAT, IES por país e por setor, matriz IVAT e cenários do τ
  (`data/ivat/processed/`, `docs/ivat_dicionario.md`) e os testes da base e do cálculo.

O robô **não** regera a projeção por coorte (`projecao_inputs.npz`, que precisa do cache da ONU), a curva J, as
coortes, a pressão entre gerações nem o instantâneo do narayama.live. Isso é feito à mão quando a mudança for 🔴.

## 3. Classificação

| Nível | Quando |
|---|---|
| 🟢 **rotina** | Nenhuma mudança de zona (N\*) ou regime (EIS) e nenhuma variação acima de 2% |
| 🟡 **revisar** | Algum valor varia mais que 2%, uma fonte mudou ou não respondeu |
| 🔴 **atenção** | Algum país muda de zona ou regime, entra ou sai da amostra, sai revisão nova de uma fonte, ou algum teste falhou |

O limite de 2% fica em `scripts/robo_resumo.py` (`LIMITE`).

## 4. Como o robô avisa

1. **Todo mês, sempre:** abre uma issue **"Relatório do robô · dia N · AAAA-MM"** com o resultado de cada fonte, mesmo
   quando nada mudou. O relatório do mês seguinte fecha o anterior. Se não aparecer relatório num mês, o robô não rodou.
2. **Quando algo mudou:** abre um Pull Request **"Robô dia N · AAAA-MM · … · 🟢/🟡/🔴"**, que é o pedido de autorização.
3. **Quando falha:** o GitHub manda e-mail de "workflow run failed", e o relatório do mês sai com 🔴.

Para receber os avisos por e-mail: no repositório, **Watch > Custom > Issues e Pull requests**. Em
**Settings > Notifications**, deixar **Actions** marcado.

## 5. Como autorizar ou recusar

O pedido de autorização traz: classificação geral, a tabela do vigia, a tabela de impacto (país, valor antes e
depois, variação, zona ou regime), os arquivos alterados, o que fazer em cada nível e um checklist.

1. Ler a classificação e a tabela de impacto.
2. Conferir a fonte e o motivo da mudança. Em 🔴, entender a causa antes de qualquer decisão.
3. Para rodar o CI no pedido: **fechar e reabrir** o PR. PRs abertos pelo robô não disparam o CI sozinhos.
4. **Autorizar:** **Merge**. Os dados entram no `main`, o CI roda e o Render publica o ainu.systems.
5. **Recusar:** fechar sem Merge e anotar o motivo num comentário. Se a mudança continuar na fonte, o robô pede de
   novo no mês seguinte.

Um pedido que só registra mudança nas fontes (por exemplo, revisão nova do WPP, sem dado alterado) altera apenas
`data/robo/estado_dia1.json` ou `estado_dia2.json`. Autorizar significa **ciente**: o robô para de avisar sobre aquela
mudança. O trabalho de adaptar os scripts fica registrado à parte.

Se o pedido do mês anterior ainda estiver aberto, o do mês novo é aberto separado: fechar o antigo.

## 6. Configuração única no GitHub

Sem isto, o robô roda mas não consegue abrir o pedido de autorização:

- **Settings > Actions > General > Workflow permissions:** marcar **Read and write permissions** e
  **Allow GitHub Actions to create and approve pull requests**. Salvar.
- **Settings > General > Features:** **Issues** ligado (para o relatório mensal).

## 7. Arquivos do robô

| Arquivo | Função |
|---|---|
| `scripts/robo_vigia_fontes.py` | Verifica as fontes e compara com o estado aprovado |
| `scripts/robo_resumo.py` | Tabela de impacto antes/depois e classificação |
| `scripts/robo_pedido.py` | Texto do pedido de autorização e do relatório mensal |
| `data/robo/estado_dia1.json`, `estado_dia2.json`, `estado_dia6.json` | Último estado aprovado de cada fonte |
| `.github/workflows/atualizar_dados.yml`, `atualizar_indices.yml`, `atualizar_ivat.yml` | Os três robôs (dias 1, 2 e 6) |
