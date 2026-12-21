"""
IVAT aplicado · automóveis e autopeças · Brasil sobre China, EUA e Argentina (14/12/2026).

Parâmetro (decisões do autor de 14/12/2026): os deveres que o Brasil exige da própria indústria. O IVAT de A (Brasil)
sobre o produto de B é o que falta a B para operar sob as mesmas condições, bloco a bloco, sem desconto, com crédito
integral do que B já cumpre na origem, em % do custo de produção do setor. Mede-se a prática de B (o que B cumpre de
fato), não a lei de B; o parâmetro de A é a exigência legal brasileira.

Blocos calculados (deveres de ORIGEM; os tributos indiretos IPI, PIS/Cofins e ICMS já incidem na importação, então a
isonomia deles já existe na fronteira e o bloco vale zero):
  1. Trabalho: custo dos deveres por hora de trabalho, sem o salário: C = (1 + encargos sobre a folha) ÷ horas.
     falta = C_A / C_B − 1 (regra única do autor, 21/12/2026: sinal nos dois sentidos). Sobretaxa = parte do trabalho no custo × falta, em duas leituras:
       direta  = só a montagem (remuneração do trabalho ÷ produção do setor C29, OCDE 2022): limite inferior
       cadeia  = montagem + fornecedores nacionais (participação do trabalho na renda, OIT × conteúdo nacional do setor,
                 L setorial da OCDE): estimativa, porque os deveres brasileiros recaem sobre toda a cadeia nacional
  2. Automação: carga efetiva sobre investimento em máquinas e software (EMTR médio, OCDE). falta = EMTR_A −
     EMTR_B (com sinal). Sobretaxa ≈ renda do capital ÷ produção (VA/produção × (1 − parte do trabalho no VA)) × falta.
     Aproximação: o EMTR é a carga sobre o retorno marginal do investimento.
Fora do cálculo por enquanto: imposto de renda (falta a margem de lucro do setor), ambiente (falta dado), tempo de
conformidade tributária (não monetizado).
Combinação com o imposto de importação (decisão do autor, 14/12/2026): o IVAT cobra só o que falta.
  complemento = max(0, IVAT − imposto de importação)   excedente = max(0, imposto de importação − IVAT)
O excedente é proteção à indústria nacional, passível de reciprocidade ou de pedido de isonomia pelo país afetado.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
OUT = RAIZ / "data" / "ivat" / "processed" / "ivat_aplicado_automotivo.csv"

# --- Parâmetro do Brasil (exigência legal; catálogo docs/ivat_catalogo_brasil_automotivo.md) ---
BRASIL = {
    "encargos": 0.618,   # INSS 20 + RAT 3 + terceiros 5,8 + FGTS 8 + férias 11,11 + 13º 8,33 + aviso 2,4 + multa 3,2
    "horas": 42.0,       # EC 141/2026: 42 h a partir de ~16/12/2026 (40 h em dez/2027)
    "emtr": (27.1 + 58.2) / 2,
}

# --- Prática dos parceiros (comparativo docs/ivat_comparativo_automotivo.md) ---
# China: seguro social + habitação ≈ 30% por lei (Xangai, fontes: 27%–33%) × cobertura efetiva 0,64 (menos de 80% dos
# empregados inscritos e menos de 80% da folha segurada, Tsinghua) + férias 2,6 + aviso 1,6 + indenização 8,3 (EW20).
CHN_ENC = 0.30 * 0.64 + 0.026 + 0.016 + 0.083
# EUA: previdência 7,65% + seguro-desemprego federal ~0,04% + seguro-saúde do empregador (média entre cobertura
# individual US$ 7.885 e familiar US$ 20.143 = US$ 14.014/ano) ÷ salário anual da produção (BLS: hora × horas × 52).
# Argentina (texto oficial conferido em 14/12/2026): contribuições patronais 18% na indústria (Lei 27.541, art. 19, b);
# o Fundo de Assistência Laboral (1% ou 2,5%) é descontado delas (Lei 27.802, arts. 60 e 76), portanto não soma; obra
# social 6% (Lei 27.802, art. 165) + aguinaldo 8,33 + férias 6,9 + aviso 2,6 + indenização 8,3.
ARG_ENC = 0.18 + 0.06 + 0.0833 + 0.069 + 0.026 + 0.083

SAUDE_EUA = (7885 + 20143) / 2
SAL_EUA = {"veiculos": 40.57 * 46.6 * 52, "autopecas": 31.77 * 44.9 * 52}
PARCEIROS = {
    ("CHN", "veiculos"): {"encargos": CHN_ENC, "horas": 49.8, "horas_pico": 60.0, "emtr": (11.2 + 21.2) / 2},
    ("CHN", "autopecas"): {"encargos": CHN_ENC, "horas": 49.8, "horas_pico": 60.0, "emtr": (11.2 + 21.2) / 2},
    ("USA", "veiculos"): {"encargos": 0.0765 + 0.0004 + SAUDE_EUA / SAL_EUA["veiculos"], "horas": 46.6, "emtr": -11.9},
    ("USA", "autopecas"): {"encargos": 0.0765 + 0.0004 + SAUDE_EUA / SAL_EUA["autopecas"], "horas": 44.9, "emtr": -11.9},
    ("ARG", "veiculos"): {"encargos": ARG_ENC, "horas": 39.0,
                          "emtr": (11.0 + 19.4) / 2},
    ("ARG", "autopecas"): {"encargos": ARG_ENC, "horas": 39.0,
                           "emtr": (11.0 + 19.4) / 2},
}
# Setor C29 (veículos e peças), OCDE 2022: remuneração do trabalho ÷ produção; VA ÷ produção; trabalho ÷ VA.
SETOR = {"CHN": (0.031, 0.233, 0.134), "USA": (0.052, 0.230, 0.226), "ARG": (0.041, 0.285, 0.143)}
# Participação do trabalho na renda (OIT, % do PIB) e conteúdo nacional do setor C29 (L setorial, OCDE 2022).
RENDA_TRAB = {"CHN": 0.5117, "USA": 0.5581, "ARG": 0.5012}
# Alíquota cheia vigente; Argentina: zero no comércio automotivo dentro do ACE-14 (flex e origem).
# Kits eletrificados (MDIC, 06/2026): SKD 35% desde 07/2026; CKD 14% em 2026; cota zero de 07 a 12/2026.
IMPOSTO_IMPORTACAO_BR = {"veiculos": 0.35, "autopecas": 0.18}
ORIGEM_SEM_IMPOSTO = {"ARG"}
# Câmbio médio de venda de 2025 (BCB, SGS 3694).
CAMBIO_2025 = 5.5855


def custo_hora(encargos: float, horas: float) -> float:
    return (1 + encargos) / horas


def arrecadacao_2025(d: pd.DataFrame) -> pd.DataFrame:
    """Complemento aplicado às importações realizadas de 2025 (CIF), com as regras de 2026. Sem projeção.
    É teto (o IVAT é sobre custo de produção) e não isola kits CKD/SKD, que ficam dentro da posição 8703.
    Posições 8702 e 8704 usam a alíquota de 35% dos veículos (premissa)."""
    imp = pd.read_csv(RAIZ / "data" / "ivat" / "raw" / "importacoes_automotivo_2025.csv")
    imp = imp.groupby(["pais_b", "setor"], as_index=False).cif_usd.sum()
    r = imp.merge(d[["pais_b", "setor", "complemento_direto", "complemento_cadeia"]], on=["pais_b", "setor"])
    for c in ("direto", "cadeia"):
        r[f"valor_brl_{c}"] = r.cif_usd * r[f"complemento_{c}"] * CAMBIO_2025
    return r


def complemento(ivat: float, imposto_importacao: float) -> float:
    """O que o IVAT ainda cobra na fronteira depois do imposto de importação vigente."""
    return max(0.0, ivat - imposto_importacao)


def calcular(L_setor: dict[str, float]) -> pd.DataFrame:
    ca = custo_hora(BRASIL["encargos"], BRASIL["horas"])
    linhas = []
    for (p, setor), b in PARCEIROS.items():
        sl, va, sl_va = SETOR[p]
        falta = ca / custo_hora(b["encargos"], b["horas"]) - 1
        cadeia = RENDA_TRAB[p] * L_setor[p]
        falta_pico = ca / custo_hora(b["encargos"], b["horas_pico"]) - 1 if "horas_pico" in b else None
        aut = va * (1 - sl_va) * (BRASIL["emtr"] - b["emtr"]) / 100
        ii = 0.0 if p in ORIGEM_SEM_IMPOSTO else IMPOSTO_IMPORTACAO_BR[setor]
        linhas.append({
            "pais_b": p, "setor": setor,
            "encargos_b": b["encargos"], "horas_b": b["horas"], "custo_hora_b": custo_hora(b["encargos"], b["horas"]),
            "custo_hora_brasil": ca, "falta_trabalho": falta,
            "trabalho_direto": sl, "trabalho_cadeia": cadeia,
            "sobretaxa_trabalho_direta": sl * falta, "sobretaxa_trabalho_cadeia": cadeia * falta,
            "falta_trabalho_horas_pico": falta_pico,
            "emtr_b": b["emtr"], "falta_automacao_pp": BRASIL["emtr"] - b["emtr"],
            "sobretaxa_automacao": aut,
            "ivat_direto": sl * falta + aut, "ivat_cadeia": cadeia * falta + aut,
            "imposto_importacao_brasil": ii,
            "complemento_direto": complemento(sl * falta + aut, ii), "complemento_cadeia": complemento(cadeia * falta + aut, ii),
            "excedente_cadeia": complemento(ii, cadeia * falta + aut),
        })
    return pd.DataFrame(linhas)


def main() -> None:
    s = pd.read_csv(RAIZ / "data" / "ivat" / "processed" / "painel_setor.csv")
    L = s[(s.setor == "C29") & (s.ano == 2022)].set_index("codigo")["L_setor"].to_dict()
    d = calcular(L).round(4)
    d.to_csv(OUT, index=False, lineterminator="\n")
    print(d[["pais_b", "setor", "falta_trabalho", "sobretaxa_trabalho_direta", "sobretaxa_trabalho_cadeia",
             "sobretaxa_automacao", "ivat_direto", "ivat_cadeia", "imposto_importacao_brasil",
             "complemento_direto", "complemento_cadeia", "excedente_cadeia"]].to_string(index=False))
    r = arrecadacao_2025(d).round(4)
    r.to_csv(RAIZ / "data" / "ivat" / "processed" / "ivat_arrecadacao_2025.csv", index=False, lineterminator="\n")
    print(r.to_string(index=False))
    print("total R$ cadeia:", round(r.valor_brl_cadeia.sum()), " só montagem:", round(r.valor_brl_direto.sum()))


if __name__ == "__main__":
    main()
