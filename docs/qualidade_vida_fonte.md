# Qualidade de vida por tipo de família: fontes, método e limites

Leitura complementar: não integra o working paper. Página "Qualidade de vida" (app/ainu_systems/pages/10_Qualidade_de_Vida.py), dados em `src/qualidade_vida.py`, testes em `test_qualidade_vida.py`. Valores conferidos nas fontes em 05/12/2026. Nenhum arquivo de terceiros é redistribuído.

## Itália, 2024 (Eurostat, EU-SILC)

API: `https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/<dataset>?geo=IT&time=2024` (dados atualizados em 20/10/2026).

| Indicador | Dataset | Filtro |
|---|---|---|
| Renda mediana equivalente, EUR | ilc_di04 | MED_EI, EUR |
| Risco de pobreza | ilc_li03 | MED_EI, B_60, PC |
| Superlotação | ilc_lvho05b | PC |
| Dificuldade para fechar o mês | ilc_mdes09 | GRT + DIF + SOME, total (soma feita aqui) |
| Privação material e social severa | ilc_mdsd02 | total |

Códigos de domicílio: A1_LT65, A2_2LT65, A2_DCH1, A2_DCH2, A2_DCH_GE3, A1_DCH, A1_GE65, A2_GE1_GE65, DCH, NDCH, TOTAL. A renda de um adulto sozinho não é publicada nesses códigos (n/d).

## Japão, pesquisa de 2024, renda de 2023

[MHLW, 国民生活基礎調査の概況](https://www.mhlw.go.jp/toukei/saikin/hw/k-tyosa/k-tyosa24/dl/10.pdf): renda média, disponível e por pessoa (tabela 4), composição da renda (tabela 8), vida difícil (figura 13) e média de pessoas por domicílio (tabela do domicílio, junho de 2024). *Dinheiro público* = pensões públicas + outros benefícios sociais; não inclui serviços.

## OCDE

- Superlotação no quinto mais pobre por idade: [HC2.1.5](https://webfs.oecd.org/Els-com/Affordable_Housing_Database/HC2-1-Living-space.pdf) (atualizado em 02/10/2025). Itália e Costa Rica 2024, Coreia do Sul 2023; Japão não está no gráfico.
- Pobreza relativa (50% da mediana), crianças e total: [CO2.2.A](https://webfs.oecd.org/els-com/Family_Database/CO_2_2_Child_Poverty.pdf) (novembro de 2024). Itália e Japão 2021, Coreia do Sul 2022, Costa Rica 2023.

Os PDFs não trazem esses valores em texto. Eles foram medidos na posição dos marcadores dos gráficos vetoriais (calibrados pelo eixo), com erro aproximado de 0,3 ponto; a média da OCDE para crianças medida (12,3%) difere 0,1 ponto da escrita no texto do documento (12,2%). As planilhas da OCDE não foram baixadas. Os dois PDFs trazem no cabeçalho a marcação "Restricted Use", embora sejam servidos nas páginas públicas das bases.

## Limites

- Anos e definições diferem entre as três fontes; não somar nem comparar valores entre elas.
- O Japão mede renda por domicílio, sem escala de equivalência; a renda por pessoa é a divisão simples publicada pela fonte.
- Coreia do Sul e Costa Rica: sem renda e dificuldade por tipo de domicílio (n/d). Não entram nesta página o preço da moradia maior nem as prioridades e descontos por idade ou para famílias (inventário incompleto).
- Os indicadores descrevem situações; não isolam o efeito de ter filhos.
