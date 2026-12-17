# Glocalização Urbana — arquivos-fonte do piloto brasileiro (baixados em 15/12/2026)

Arquivos baixados das fontes oficiais, sem alteração. Ainda fora do git (sem commit). Nada calculado.

| Arquivo | Fonte | Conteúdo | Ano |
|---|---|---|---|
| areas_urbanizadas_2022_estatisticas_2026_09_14.xlsx | IBGE, Áreas Urbanizadas do Brasil 2022 (geoftp.ibge.gov.br/organizacao_do_territorio/tipologias_do_territorio/areas_urbanizadas_do_brasil/2022/Tabelas/) | aba MUNICIPIOS: área territorial e feições urbanizadas (densas, pouco densas, loteamentos vazios, outros equipamentos, vazios intraurbanos), km², 5.570 municípios | 2022 |
| areas_urbanizadas_2022_comparacao_2019.xlsx | idem | comparação 2019 × 2022 | 2019, 2022 |
| areas_por_recorte_territorial_2019.xlsx | IBGE, Áreas Urbanizadas 2019 (…/2019/Tabelas/) | áreas por recorte | 2019 |
| censo2022_pop_municipio_sidra4709.json | IBGE, SIDRA tabela 4709, variável 93 (apisidra.ibge.gov.br/values/t/4709/n6/all/v/93/p/2022) | população residente por município | 2022 |
| TabelasDeDados_2ed.xls, DICIONARIO_ArranjosPopulacionais_2ed.xls, LEIA_ME_2ed.txt | IBGE, Arranjos Populacionais e Concentrações Urbanas do Brasil, 2ª ed. (geoftp…/divisao_regional/arranjos_populacionais/) | Tabela 1.1: municípios de cada arranjo, núcleo, índice de integração, "Mancha Urbanizada Contígua" | 2016 (dados Censo 2010) |
| MAPBIOMAS-…-URBAN-VEGETATION-COLLECTION_11-TERRITORIES_WEBSITE_LIST.zip (extraído em mapbiomas_c11_veg_urbana/) | MapBiomas 30 m, Coleção 11, Vegetação Urbana, versão 1, out/2026 | área (ha) por ano, 1985–2025, de 3 classes: vegetação intraurbana; maciços vegetais urbanos e vegetação periurbana; área urbanizada não vegetada. Recortes: municípios, concentrações urbanas (185), regiões metropolitanas, estados, biomas etc. Arquivos .xlsm: lidos só como dados (sem macros) | 1985–2025 |
| Factsheet-Urbano-Colecao-11-05112026.pdf | MapBiomas | factsheet do módulo urbano, Coleção 11 | 2026 |

Citação exigida pelo MapBiomas: "Projeto MapBiomas – Coleção 11 da Série Anual de Mapas de Cobertura e Uso da Terra no Brasil, acessado em 15/12/2026 através do link: https://brasil.mapbiomas.org/".

Fatos a considerar no cálculo:
- MapBiomas mede vegetação (inclui vegetação periurbana), não copa de árvores; para o critério 30 é proxy, a marcar.
- Arranjos Populacionais: 2ª edição (2016, Censo 2010). A atualização 2021/2025 citada pelo IBGE não estava no geoftp (só nos metadados/Quadro Geográfico).
- Não baixado: SINISA (esgoto por município). O arquivo SINISA_Resultados_Ref2023.zip (gov.br/cidades) respondeu 403 ao download automático.

## Acréscimos (15/12/2026, Ac)

| Pasta/arquivo | Fonte |
|---|---|
| grade/grade_idNN.zip (25 blocos) | IBGE, Grade Estatística do Censo 2022 (geoftp…/recortes_para_fins_estatisticos/grade_estatistica/censo_2022/grade_estatistica/); campo TOTAL = população por célula |
| malha_municipal_2022/ | IBGE, Malha Municipal 2022 (BR_Municipios_2022) |
| areas_urbanizadas_2022_shp/ | IBGE, Áreas Urbanizadas 2022, vetor |
| osm/*.json | OpenStreetMap pela Overpass API (© colaboradores do OpenStreetMap, ODbL); 11 unidades |
| geofabrik/*-latest.osm.pbf (5 regiões, baixadas em 16/12/2026) e verdes_*.gpkg | OpenStreetMap, extratos da Geofabrik (download.geofabrik.de/south-america/brazil/); © colaboradores do OpenStreetMap, ODbL. Fonte do Ac das 41 unidades |
| ghsl_ucdb/ (temas GHSL, LULC, GREENNESS, SDG, GENERAL_CHARACTERISTICS, V1-2) | Comissão Europeia, JRC: GHS-UCDB R2024A (jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_UCDB_GLOBE_R2024A/); centros urbanos, população 2020, área construída, cobertura do solo 2019 (Copernicus Global Land Cover) |
| ghs_pop/ (blocos R8_C10, R5_C30 e esquema de blocos) | JRC: GHS-POP R2023A, população 2020, 100 m, Mollweide |
| geofabrik/costa-rica, south-korea (16/12/2026) e verdes_*.gpkg | OpenStreetMap (Geofabrik), © colaboradores do OSM, ODbL |
