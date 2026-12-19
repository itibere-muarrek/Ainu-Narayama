# Índices sistêmicos de 11/12/2026: Fator_Alocativo líquido, L, λ e EIS

Saída: `data/processed/indices_sistemicos_2024.csv` (`python scripts/gerar_indices_sistemicos.py`). Nada disso altera o N*_Obs nem o Farol publicados.

| Grandeza | Definição adotada | Fonte | Cobertura |
|---|---|---|---|
| Fator_Alocativo líquido | Σ₀₋₂₅ (TGI − TGO)·pop ÷ Σ₆₅₊ (TGI − TGO)·pop; população da ONU de 2024 | NTA (`docs/nta_transferencias_fonte.md`) | 20 países |
| Fator_Alocativo em benefícios | mesma razão, só com as transferências recebidas (TGI) | NTA | 20 países |
| L | 1 − importações/PIB, limitado a [0, 1] | WDI (`data/raw/wdi_glocalizacao.csv`) | 29 (sem NGA) |
| λ, "Proxy de Produtividade Industrial" | (valor adicionado da indústria, % do PIB) ÷ (emprego na indústria, % do emprego) | WDI | 30 |
| EIS | [I_HC(0–25) ÷ C(65+)] × L × 1/(1+λ) | NTA + WDI | 23 (sem a Nigéria, que não tem L, e sem os 6 países sem perfil NTA) |

Pontos a conhecer antes de usar:

- Colunas `fa_farol` e `farol` (antes `fa_proxy` e `farol_proxy`, renomeadas em 19/12/2026): o Farol publicado, C(0–25) ÷ C(65+) com consumo total do NTA (público e privado) e faixa 0,90–1,10 (`docs/definitions.md`, seção 5). O Fator_Alocativo líquido e o de benefícios são versões de referência, com transferências públicas: o líquido e o Farol dão sinais diferentes em ARG, BRA, CHL, CRI e SWE ('+' no Farol e '−' no líquido), porque o consumo total vai mais para os jovens, mas as transferências públicas líquidas vão mais para os idosos.
- O denominador do líquido (transferências líquidas aos 65+) fica perto de zero na África do Sul e na Indonésia e a razão explode (2.908 e 47); por isso o teste F7 usa postos.
- As transferências têm anos antigos em Chile (1997), Alemanha (2003), México (2004) e China (2009). Japão (2019, IPSS) e Coreia do Sul (2024, KOSIS) foram atualizados em 19/12/2026; a Coreia só tem a transferência líquida, e por isso não tem a versão em benefícios.
- O EIS não inclui as horas parentais (CHR), que o NTA do portal não traz; os limiares dos regimes (0,12 / 0,08 / 0,04) não foram calibrados para a escala de λ adotada: 15 dos 23 países caem em "Equilíbrio sustentável".
- A tese define λ = Y_ind/L_ind em unidade monetária; a forma relativa acima é adimensional, o que a torna utilizável em 1/(1+λ).
