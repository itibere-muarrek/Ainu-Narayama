# Contas por ano de cada unidade e idoso avulso: fontes, método e limites

Leitura complementar: não integra o working paper. Aba "Ficha econômica da URSS" (Contas por Nascimentos). Contas em `src/ficha_urss.py`, testes em `test_ficha_urss.py`. Dinheiro na moeda e no ano de cada perfil NTA: Itália 2023 (European NTA 2.0.1, desde 25/12/2026; antes 2008), Japão 2019, Coreia do Sul 2024, Costa Rica 2013.

## Unidades

- **Ganha com o trabalho:** renda média NTA do trabalho de um adulto de 35 a 64 anos; dupla = 2. A NTA não separa quem tem filhos.
- **Vai para os filhos:** consumo NTA médio de 0 a 25 anos x parte do consumo das crianças paga pela família, calculada de `data/contas_coorte/base.json` (`src/contas_coorte.parte_familia`): Itália 57,7% (2023), Japão 40,8% (2019, 0 a 24 anos), Coreia do Sul 51,1% (2024, saldo), Costa Rica 61,4% (2013). Até 08/12/2026 usava-se 48% (Coreia) e a faixa simulada de 48% a 61,4% (Itália e Japão). Dois e três filhos são múltiplos.
- **Fica para os adultos:** o que sobra; inclui consumo próprio, tributos e poupança.
- **Conferência por filho e por mês:** Itália, € 640 ([Banca d'Italia, 2017–2020, via AGI](https://www.agi.it/economia/news/2022-05-31/bankitalia-mantenere-un-figlio-costa-640-euro-al-mese-16935297/), preços de 2021); Japão, ¥ 21.727.154 / 216 meses, primeiro filho, sem poupança e seguros ([NCCHD](https://www.ncchd.go.jp/press/2025/1016.pdf), 2024); Coreia do Sul, ₩ 1.116.000 por domicílio com criança pequena ([pesquisa de creches 2024, via Etoday](https://www.etoday.co.kr/news/view/2471950)); Costa Rica, n/d.

## Horas sem pagamento com os filhos (homem / mulher, por ano)

| País | Horas | O que mede | Valor por hora |
|---|---|---|---|
| Itália | 213 / 584 | a mais com filhos, casais ocupados em tempo integral, 2013–2014 (ISTAT, fig. 2.18) | € 7,45 |
| Coreia do Sul | 450 / 1.180 | a mais com pré-escolar; o grupo sem inclui filhos maiores, 2024 (KOSTAT) | ₩ 12.180 |
| Japão | 395 / 1.460 | só cuidado de filhos, filho menor de 6, 2021 (Statistics Bureau) | ¥ 1.309 |
| Costa Rica | ~380 / ~620 | cuidado de menores de 12, por pessoa, 2022 ([imprensa](https://delfino.cr/2023/06/inec-mujeres-dedican-mas-del-doble-del-tiempo-que-los-hombres-al-trabajo-domestico-no-remunerado)); soma do casal n/d | n/d |

As definições não são comparáveis entre países.

## Idoso avulso (65 anos ou mais)

Média NTA de todas as pessoas de 65 anos ou mais: o perfil não separa quem vive só.

| País | Vive só | Fonte |
|---|---|---|
| Itália | n/d (entre os de 75+ que vivem sós, 53,8% recebem ajuda; 43,3% informal, 2024) | [ISTAT](https://www.istat.it/wp-content/uploads/2026/07/StatisticaReport_Aiuti-dati-e-ricevuti.pdf) |
| Japão | 8,73 milhões de pessoas, 21,7% dos 65+; 64,1% são mulheres (2022) | [MHLW](https://www.mhlw.go.jp/toukei/saikin/hw/k-tyosa/k-tyosa22/dl/05.pdf) |
| Coreia do Sul | 2,456 milhões de domicílios (censo 2025) | [YTN](https://www.ytn.co.kr/_ln/0102_202607281324445082) |
| Costa Rica | 124.530 pessoas, 15,6%; 2 em cada 3 mulheres (ENAHO 2024) | [La Nación](https://www.nacion.com/el-pais/el-42-de-los-hogares-unipersonales-en-costa-rica/6MHEY46V6NCJZFHJZIWJJOGGGQ/story/) |

Cuidado sem pagamento a idosos por tipo de unidade: n/d nos quatro países.
