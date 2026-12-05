# Contas por coorte e por casal: fontes, método e limites

Leitura complementar: não integra o working paper. Dados em `data/contas_coorte/base.json` (gerado por `scripts/gerar_contas_coorte.py`), contas em `src/contas_coorte.py`, testes em `test_contas_coorte.py`.

## O que está no repositório

Só totais anuais por três faixas de idade (Descendentes, Estruturadores, Ascendentes): população, renda do trabalho, serviços públicos, transferências públicas em dinheiro, tributos, transferências privadas em saldo e, na Coreia do Sul, o saldo de tempo sem pagamento. Os arquivos de origem não são redistribuídos.

Cortes: Itália, Coreia do Sul e Costa Rica 0–22 / 23–60 / 61+; Japão 0–24 / 25–62 / 63+.

| País | Ano | Fonte | Acesso |
|---|---|---|---|
| Itália | 2023 | European National Transfer Accounts 2.0.1 (Hammer et al., 2026), CC BY 4.0, https://doi.org/10.5281/zenodo.24141615 | arquivo CSV, 05/12/2026 |
| Japão | 2019 | IPSS (2025), "The Japanese NTA Data Fiscal Year 2019, Version 3.0", aba `population_aggregate` da planilha oficial | 05/12/2026 |
| Coreia do Sul | 2024 | KOSIS, https://kosis.kr/eng/: realocação por idade, ciclo de vida (totais) e contas de transferências de tempo (`DT_1NTTA1002`) | 05/12/2026 |
| Costa Rica | 2013 | CCP-UCR, `CNT_CR2013.xlsx`; população da ONU de 2013 | arquivo local |

A população da Coreia do Sul é a projeção do repositório para 2024; a da Itália vem do próprio ENTA; a do Japão, da planilha do IPSS.

## Método

Posições: Descendente; adulto em URSS com filhos; adulto sem filhos; Ascendente.

- **Recebe:** dinheiro e serviços do Estado, dinheiro da família e cuidado sem pagamento. **Entrega:** tributos, dinheiro à família e cuidado. **Saldo:** recebe menos entrega. **Conserva:** renda própria do trabalho mais o saldo.
- **Casal:** dois Estruturadores médios com a taxa de fecundidade total de 2025 (Itália 1,14; Coreia do Sul 0,80; Japão 1,14; Costa Rica 1,12).
- **Base restituível B:** dinheiro dos pais aos filhos, mais as horas sem pagamento com os filhos e com idosos e dependentes. **Valor de simetria:** ρ × B, com ρ central 0,75 (0,65 a 0,85).
- **Quem põe nos Descendentes:** dinheiro da família, tributos (na proporção do que cada posição paga) e, onde medido, cuidado.
- **Horas:** Itália, ISTAT, *I tempi della vita quotidiana* (2019), horas de 2014 em famílias conviventes (crianças 5,7 bilhões; adultos e dependentes 815 milhões), a € 7,45 por hora (2026). Coreia do Sul, saldo das contas de tempo de 2024, em won.

## Suposições e limites

- A divisão dos Estruturadores entre com e sem filhos é simulada: Itália 77%, Japão 72%, Coreia do Sul 87%, Costa Rica 86% (coorte que teve filho; para a Costa Rica, mediana latino-americana da coorte de mulheres de 1975, Rosero-Bixby, Castro-Martín e Martín-García, *Demographic Research* 20(9), 2009). Renda, tributos e recebimentos por pessoa são iguais nas duas partes.
- A transferência privada para os Descendentes e a transferência pública à família são atribuídas aos adultos com filhos.
- Japão e Costa Rica não têm horas: os valores do casal e os saldos desses países são só em dinheiro e serviços.
- A Coreia do Sul publica as transferências em saldo; várias parcelas ficam como não disponíveis.
- Os anos diferem entre países e diferem da ficha econômica da URSS, que usa a NTA da Itália de 2008. Valores em moeda local nominal: não comparar níveis entre países.
- A taxa de fecundidade da Costa Rica (1,12, INEC, via imprensa) ainda não foi conferida na publicação do INEC; a estimativa da ONU para 2025 é 1,31.
