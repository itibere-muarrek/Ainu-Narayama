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

## Horas a dois preços

Segunda comparação do casal (`casal_salario_proprio`): as mesmas horas valoradas (a) pelo custo de contratar o cuidado e (b) pelo salário-hora próprio da mulher e do homem, nunca abaixo de (a). O dinheiro dos pais é o mesmo nas duas.

| País | Horas por casal | Parte da mulher | Contratação | Salário próprio (mulher / homem) |
|---|---|---|---|---|
| Itália | 580, observadas (ISTAT, 2014): filhos 545, idosos e dependentes 35 | 70,8% filhos; 57,4% adultos | € 7,45, mínimo contratual da babá (CCNL, 2026) | € 15,90 / € 16,80, ISTAT, [struttura delle retribuzioni 2022](https://www.istat.it/comunicato-stampa/la-struttura-delle-retribuzioni-in-italia-anno-2022/), unidades com 10 ou mais empregados |
| Coreia do Sul | 810, derivadas: saldo em won / ₩ 12.180; inclui trabalho doméstico | 72% (horas a mais com pré-escolar, 2024) | ₩ 12.180, serviço público de cuidado infantil (2025) | ₩ 20.363 / ₩ 28.734, Ministério do Emprego e Trabalho, junho de 2024, lido na [Asiae](https://www.asiae.co.kr/en/article/2025042915200220229) |
| Japão | 545, simulação: horas italianas por criança x fecundidade; só filhos | 79% (cuidado de filhos, 2021) | ¥ 1.309, cuidadores infantis | ¥ 285.900 / ¥ 373.400 por mês (2025, [JIL](https://www.jil.go.jp/english/estatis/esaikin/2026/documents/e202603.pdf)) por 165 horas |
| Costa Rica | 535, simulação, como no Japão | 62% (menores de 12, 2022, imprensa) | ₡ 148.992,22 por mês, serviço doméstico, [Decreto 37397-MTSS](https://salasegunda.poder-judicial.go.cr/images/documentos/revistas/revista10/15-fijacion_salarios_37397.pdf), por 208 horas | renda anual do trabalho do adulto (NTA 2013) por 2.000 horas, igual para os dois |

As divisões por 165, 208 e 2.000 horas são suposições. Os salários da Itália (2022), da Coreia do Sul (2024) e do Japão (2025) são de anos diferentes dos perfis de dinheiro da Itália (2023) e do Japão (2019). O salário sul-coreano por sexo foi lido só na imprensa.

## Suposições e limites

- A divisão dos Estruturadores entre com e sem filhos é simulada: Itália 77%, Japão 72%, Coreia do Sul 87%, Costa Rica 86% (coorte que teve filho; para a Costa Rica, mediana latino-americana da coorte de mulheres de 1975, Rosero-Bixby, Castro-Martín e Martín-García, *Demographic Research* 20(9), 2009). Renda, tributos e recebimentos por pessoa são iguais nas duas partes.
- A transferência privada para os Descendentes e a transferência pública à família são atribuídas aos adultos com filhos.
- Japão e Costa Rica não têm horas: os valores do casal e os saldos desses países são só em dinheiro e serviços.
- A Coreia do Sul publica as transferências em saldo; várias parcelas ficam como não disponíveis.
- Os anos diferem entre países e diferem da ficha econômica da URSS, que usa a NTA da Itália de 2008. Valores em moeda local nominal: não comparar níveis entre países.
- A taxa de fecundidade da Costa Rica de 2025 (1,12) foi conferida na publicação do INEC, "Indicadores demográficos 2025" (novembro de 2026, Cuadro 1: 1,77 em 2015; 1,22 em 2023; 1,12 em 2025); a estimativa da ONU para 2025 é 1,31. Parte da imprensa atribui o 1,12 a 2024, o que a tabela do INEC não confirma.

## Seção "Contribuição entre gerações" na página inicial

Valores de `ficha_publica` (src/contas_coorte.py), gravados na página por `scripts/gerar_coortes_landing.py`. Cada posição: população, renda do trabalho, consumo (NTA, agregado por faixa de idade), o que recebe do Estado e o que paga, saldo e empregos.

- **Setas.** Dinheiro da família para os Descendentes: transferência privada líquida dos Estruturadores (toda à URSS com filhos) e dos Ascendentes. Impostos: o que Descendentes e Ascendentes recebem do Estado, financiado na proporção dos tributos de cada posição; não aparecem a parte financiada pelo próprio grupo nem a que os tributos dos Descendentes financiam para os Ascendentes. Coreia do Sul: saldos, divididos entre as posições dos Estruturadores pela parcela com filhos. Cuidado sem pagamento: Itália (ISTAT) e Coreia do Sul (KOSIS); Japão e Costa Rica sem dado.
- **Por adulto.** Dinheiro da família mais impostos entregues aos Descendentes e Ascendentes, dividido pela renda do trabalho da posição. O cuidado aparece à parte, em horas e valor.
- **Empregos (estimativa).** Consumo final por pessoa e empregos por US$ de consumo (OCDE ICIO 2019 e ILOSTAT; constantes do Paper 3, e as do Japão em `src/ficha_urss.py`) x população do ano do perfil, repartidos pela parcela de cada posição no consumo NTA. Diretos e indiretos não separados. Não são vagas novas.
- **Casal.** Os mesmos valores da página "Contas por Coorte" do app.
