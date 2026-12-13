# Agente avaliador dos robôs mensais

Decisão do autor (13/12/2026): um agente Claude agendado na nuvem avalia o trabalho dos robôs e manda a
recomendação por **comentário no GitHub** (o GitHub manda e-mail). Ele **não altera código**, não faz merge, commit
nem push. O Merge continua sendo a autorização do autor (`docs/protocolo_atualizacao.md`).

| Tarefa | Quando | O que avalia |
|---|---|---|
| Avaliador · dia 3 | dia 3, 09:00 (Brasília) | robôs dos dias 1 (N\* e NTA) e 2 (L, λ e EIS), a tempo de aprovar antes do robô do dia 6 |
| Avaliador · dia 7 | dia 7, 09:00 (Brasília) | robô do dia 6 (base do IVAT) e propostas de melhoria do ainu.systems |

Configuração: ambiente Default da conta claude.ai, modelo `claude-sonnet-5-5`, repositório
`itibere-muarrek/Ainu-Narayama`. Gerenciar, pausar ou apagar em https://claude.ai/code/routines.

## O que o agente faz

1. Lê as issues "Relatório do robô · dia N · AAAA-MM" e os PRs abertos com o label `robô`
   (`🟢 rotina`, `🟡 revisar`, `🔴 atenção`).
2. Confere os arquivos alterados, a tabela de impacto e a classificação contra a seção 3 do protocolo.
3. Comenta no PR (ou, sem PR, na issue do relatório) começando por uma destas linhas:
   **Recomendação: vale atualizar** / **Recomendação: revisar antes** / **Recomendação: não atualizar**, com os
   motivos e o que conferir.
4. Só no dia 7: abre até 3 issues "Proposta de melhoria: …" (label `proposta-melhoria`) sobre o ainu.systems,
   sem repetir propostas abertas. São sugestões; nada é implementado.

O texto completo do prompt está guardado na própria tarefa agendada.
