"""Camada 1 do IVAT (Compêndio Simplificado v9, autor, 21/12/2026): registro mínimo de VP e SI por país e setor.

Campos: pais, setor, ano, VP, SI, moeda, VP_SI, fonte, data, status (realizado / n/d / simulação), papel (referência /
concorrente), nota. Medida uniforme: VP = produção, SI = salários (UNIDO INDSTAT); onde a fonte está defasada, fonte
nacional ou publicações independentes. Dado inexistente = n/d, sem estimativa.
Uso: python scripts/ivat/registro_vp_si.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data/ivat/raw"
SAIDA = RAIZ / "data/ivat/registro/vp_si.csv"
DATA = "2026-12-31"
SETOR = "G2 calçados e vestuário (ISIC 13+14+15)"
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
import referencias_ivat as _R  # noqa: E402
REFERENCIAS = _R.referencias()   # ativos em data/ivat/registro/referencias.csv (selecionados primeiro; ordem do autor, 22/12/2026)
LISTA = RAW / "fornecedores_lista.csv"   # exportadores que cobrem 90% das importações de cada referência (OCDE TiVA 2024)
MOEDA = {"BRA": "BRL", "CHN": "CNY", "ITA": "EUR", "USA": "USD", "IND": "INR", "BGD": "BDT", "IDN": "IDR", "TUR": "TRY",
         "PER": "PEN", "KOR": "KRW", "JPN": "JPY", "CRI": "CRC", "VNM": "VND", "ARG": "ARS", "NGA": "NGN", "FRA": "EUR",
         "ESP": "EUR", "DEU": "EUR", "PAK": "PKR", "CHE": "CHF", "ROU": "RON", "TUN": "TND", "POL": "PLN", "GBR": "GBP",
         "PRT": "EUR", "AUT": "EUR", "NLD": "EUR", "CZE": "CZK", "BEL": "EUR", "BGR": "BGN", "COL": "COP", "MEX": "MXN",
         "MAR": "MAD", "MYS": "MYR", "THA": "THB", "CHL": "CLP", "MMR": "MMK", "KHM": "KHR", "TWN": "TWD", "E_O": "",
         "SAU": "SAR", "EGY": "EGP", "PRY": "PYG", "IRN": "IRR", "AUS": "AUD", "RUS": "RUB", "SWE": "SEK", "ARE": "AED",
         "KEN": "KES", "CAN": "CAD", "MUS": "MUR", "UZB": "UZS", "HKG": "HKD", "JOR": "JOD", "DNK": "DKK", "NOR": "NOK",
         "FIN": "EUR", "EST": "EUR", "ETH": "ETB"}
NOTA_ND = {"ARG": "sem dados do setor na UNIDO", "NGA": "sem dados do setor na UNIDO",
           "MMR": "sem dados do setor na UNIDO", "KHM": "sem dados do setor na UNIDO", "TWN": "fora da UNIDO",
           "E_O": "agregado da OCDE (demais da Europa), não é um país", "MAR": "não consultado (concorrente só da Alemanha, fora dos 5 países)"}


def linhas() -> list[dict]:
    out = []
    u = pd.read_csv(RAW / "unido_indstat4_g2.csv")
    for r in u.itertuples():
        principal = not (r.codigo in ("JPN", "CHN", "CRI"))   # JPN, CHN e CRI: fonte nacional ou independente abaixo
        out.append({"pais": r.codigo, "ano": r.ano, "VP": r.producao_moeda_local, "SI": r.salarios_moeda_local,
                    "fonte": r.fonte, "principal": principal, "nota": ""})
    j = pd.read_csv(RAW / "japao_g2_2024.csv")
    out.append({"pais": "JPN", "ano": 2024, "VP": j.producao_expedida_milhoes_iene.sum() * 1e6, "SI": j.custo_pessoal_milhoes_iene.sum() * 1e6,
                "fonte": "METI, 経済構造実態調査 2025, 産業別統計表 第4表 (divisões JSIC 11 e 20), resultados de 2024", "principal": True,
                "nota": "SI = custo de pessoal (人件費) mais pagamentos a agências de trabalho temporário; conceito mais amplo que salários"})
    c = pd.read_csv(RAW / "china_g2_2024.csv").set_index("item").valor
    vp = (c.receita_textil_17 + c.receita_vestuario_18 + c.receita_couro_calcados_19) * 1e9
    emp = (c.emprego_textil_17 + c.emprego_vestuario_18 + c.emprego_couro_calcados_19) * 1e6
    w = (c.salario_independente_min + c.salario_independente_max) / 2
    out.append({"pais": "CHN", "ano": 2024, "VP": vp, "SI": emp * w, "principal": True,
                "fonte": "NBS (receita e emprego das empresas acima do porte mínimo, 2024); salário: Public Eye 2024, ponto médio de 6.000–10.000 yuan/mês",
                "nota": "SI = emprego × salário efetivamente pago com horas extras (publicação independente)"})
    cr = pd.read_csv(RAW / "costa_rica_g2_2022.csv").set_index("item").valor
    out.append({"pais": "CRI", "ano": 2022, "VP": cr.producao_precos_basicos * 1e6, "SI": cr.remuneracao_assalariados * 1e6, "principal": True,
                "fonte": "BCCR, matriz insumo-produto 2022 (CEPAL, repositório COU-MIP)",
                "nota": "SI = remuneração dos assalariados (inclui contribuições patronais); renda dos trabalhadores por conta própria fora do SI"})
    vn = pd.read_csv(RAW / "vietna_g2_2024.csv").set_index("item").valor
    out.append({"pais": "VNM", "ano": 2024, "VP": vn.producao_2024 * 1e6, "SI": vn.salarios_2024 * 1e6, "principal": True, "moeda": "USD",
                "fonte": "VP: OCDE TiVA 2026 (2024); SI: NSO, Anuário Estatístico 2025 (2024), em US$ pelo câmbio do Banco Mundial",
                "nota": "fontes diferentes para VP e SI; no Brasil e na Itália a mesma combinação dá VP/SI até 10% acima da medida só da UNIDO. Renda média (NSO 2024): têxteis 11,63 e confecção 9,98 milhões de dong/mês"})
    l = _R.lista()
    tem = {o["pais"] for o in out}
    for p in sorted((set(l.parceiro) | set(REFERENCIAS)) - tem):
        out.append({"pais": p, "ano": np.nan, "VP": np.nan, "SI": np.nan, "principal": True,
                    "fonte": "UNIDO INDSTAT 2026", "nota": NOTA_ND.get(p, "sem dado")})
    return out


def montar() -> pd.DataFrame:
    d = pd.DataFrame(linhas())
    d["setor"] = SETOR
    d["moeda"] = d["moeda"].fillna(d.pais.map(MOEDA)) if "moeda" in d else d.pais.map(MOEDA)
    d["VP_SI"] = d.VP / d.SI
    d["status"] = np.where(d.VP_SI.notna(), "realizado", "n/d")
    d.loc[d.pais.eq("CRI") & ~d.principal, "nota"] = "UNIDO sem salários do setor; usada a matriz do BCCR 2022"
    conc = set(_R.lista().parceiro)
    d["papel"] = np.where(d.pais.isin(REFERENCIAS), "referência", "concorrente")
    d.loc[d.pais.isin(conc) & d.pais.isin(REFERENCIAS), "papel"] = "referência e concorrente"
    d["data"] = DATA
    cols = ["pais", "setor", "ano", "VP", "SI", "moeda", "VP_SI", "status", "papel", "principal", "fonte", "data", "nota"]
    return d[cols].sort_values(["papel", "pais", "ano"], ascending=[False, True, False]).reset_index(drop=True)


def main() -> Path:
    d = montar()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    d.to_csv(SAIDA, index=False, lineterminator="\n")
    return SAIDA


if __name__ == "__main__":
    print(main())
