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

- O Fator_Alocativo líquido e o Farol por proxy (déficit do ciclo de vida) discordam em 8 dos 20 países, e em 6 deles (ARG, BRA, CHL, CHN, CRI, KOR) o proxy dá '+' e o líquido, '−': a necessidade de recursos dos jovens é alta, mas as transferências públicas líquidas vão mais para os idosos. Com os limiares 0,95 e 1,05, 12 dos 20 países ficam em '−'.
- O denominador do líquido (transferências líquidas aos 65+) fica perto de zero na África do Sul e na Indonésia e a razão explode (2.908 e 47); por isso o teste F7 usa postos.
- As transferências têm anos antigos em Chile (1997), Alemanha (2003), México (2004), Japão (2004) e China (2009).
- O EIS não inclui as horas parentais (CHR), que o NTA do portal não traz; os limiares dos regimes (0,12 / 0,08 / 0,04) não foram calibrados para a escala de λ adotada: 15 dos 23 países caem em "Equilíbrio sustentável".
- A tese define λ = Y_ind/L_ind em unidade monetária; a forma relativa acima é adimensional, o que a torna utilizável em 1/(1+λ).
