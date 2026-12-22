"""Cadeias estratégicas de Oikobionomia no AINU.systems (Compêndio do autor, 22/12/2026): nutrientes e energia distribuída.

Registro único (país, setor, ano, VP/SI, índice de paridade, polo, fluxo disponível, status de escala, fonte, data de acesso),
para Brasil, Costa Rica, Japão, Coreia do Sul e Itália (incluída pelo autor em 22/12/2026). Mesma medida do IVAT: VP/SI do setor de referência ÷ VP/SI do setor comparado;
alíquota = max(0, 1 − índice) sobre as importações vindas de cada concorrente; dados ausentes = n/d, sem estimativa.

Entradas (data/ivat/cadeias/): unido_cadeias.csv (UNIDO INDSTAT), nacionais_cadeias.csv (fonte nacional; substitui a UNIDO
quando houver), importacoes_cadeias.csv (importações por origem), polos_cadeias.csv (escala mínima e balanço de massa).
Saídas: registro_cadeias.csv e paridade_cadeias.csv. O agente diário (16h) acrescenta dados às entradas e roda este script.
Uso: python scripts/ivat/registro_cadeias.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / "data/ivat/cadeias"
REFERENCIAS = ["BRA", "CRI", "JPN", "KOR", "ITA"]   # Itália incluída pelo autor em 22/12/2026
# Regra do autor (22/12/2026): outros países do painel de 30 só viram referência (e são publicados) depois de dados completos e
# compatíveis com os dos selecionados e de liberados por ele; os agentes podem coletar os dados deles, mas não mudam esta lista.
SETORES = {"nutrientes": "Nutrientes (fertilizantes, bioinsumos e recuperação de nutrientes; ISIC 2012)",
           "energia_distribuida": "Energia distribuída (módulos, inversores, armazenamento; ISIC 2610+2710+2720)"}
MOEDA = {"BRA": "BRL", "CRI": "CRC", "JPN": "JPY", "KOR": "KRW", "CHN": "CNY", "RUS": "RUB", "CAN": "CAD", "MAR": "MAD",
         "USA": "USD", "DEU": "EUR", "MYS": "MYR", "VNM": "VND", "IND": "INR", "NOR": "NOK", "ITA": "EUR", "FRA": "EUR",
         "ESP": "EUR", "NLD": "EUR", "POL": "PLN"}


def vp_si() -> pd.DataFrame:
    u = pd.read_csv(PASTA / "unido_cadeias.csv")
    u = u.assign(moeda=u.codigo.map(MOEDA), fonte="UNIDO INDSTAT 2026, ISIC " + u.isic, nota="")
    n = pd.read_csv(PASTA / "nacionais_cadeias.csv")
    if len(n):
        u = pd.concat([u[~u.set_index(["codigo", "setor"]).index.isin(n.set_index(["codigo", "setor"]).index)], n], ignore_index=True)
    u["VP_SI"] = u.producao_moeda_local / u.salarios_moeda_local
    u["status"] = np.where(u.VP_SI.notna(), "realizado", "n/d")
    return u.rename(columns={"codigo": "pais"})


def paridade(v: pd.DataFrame) -> pd.DataFrame:
    imp = pd.read_csv(PASTA / "importacoes_cadeias.csv")
    if not len(imp):
        return pd.DataFrame(columns=["referencia", "setor", "ano", "concorrente", "valor_usd", "parte", "vp_si_referencia",
                                     "vp_si_concorrente", "indice_paridade", "aliquota", "arrecadacao_usd", "status"])
    imp = imp[imp.pais.isin(REFERENCIAS)]   # só referências liberadas pelo autor entram na paridade publicada (22/12/2026)
    imp = imp.groupby(["pais", "setor", "origem"], as_index=False).agg(ano=("ano", "max"), valor_usd=("valor_usd", "sum"))
    imp["parte"] = imp.valor_usd / imp.groupby(["pais", "setor"]).valor_usd.transform("sum")
    k = v.set_index(["pais", "setor"]).VP_SI
    imp["vp_si_referencia"] = [k.get((p, s), np.nan) for p, s in zip(imp.pais, imp.setor)]
    imp["vp_si_concorrente"] = [k.get((o, s), np.nan) for o, s in zip(imp.origem, imp.setor)]
    imp["indice_paridade"] = imp.vp_si_referencia / imp.vp_si_concorrente
    imp["aliquota"] = (1 - imp.indice_paridade).clip(lower=0)
    imp["arrecadacao_usd"] = imp.aliquota * imp.valor_usd
    imp["status"] = np.where(imp.indice_paridade.notna(), "realizado", "n/d")
    return imp.rename(columns={"pais": "referencia", "origem": "concorrente"})


def registro() -> tuple[pd.DataFrame, pd.DataFrame]:
    v = vp_si()
    par = paridade(v)
    polos = pd.read_csv(PASTA / "polos_cadeias.csv", dtype=str)
    linhas = []
    for x in v.itertuples():
        linhas.append({"pais": x.pais, "setor": x.setor, "ano": x.ano, "VP_SI": x.VP_SI, "comparado": "", "indice_paridade": np.nan,
                       "polo": "", "fluxo_disponivel": "", "status_escala": "", "fonte": x.fonte, "data_acesso": "2026-12-22",
                       "status": x.status, "nota": x.nota, "papel": "referência" if x.pais in REFERENCIAS else "comparado"})
    for x in par.itertuples():
        linhas.append({"pais": x.referencia, "setor": x.setor, "ano": x.ano, "VP_SI": x.vp_si_referencia, "comparado": x.concorrente,
                       "indice_paridade": x.indice_paridade, "polo": "", "fluxo_disponivel": "", "status_escala": "",
                       "fonte": "importações por origem (importacoes_cadeias.csv)", "data_acesso": "", "status": x.status, "nota": "",
                       "papel": "paridade"})
    for x in polos.itertuples():
        linhas.append({"pais": x.pais, "setor": x.setor, "ano": np.nan, "VP_SI": np.nan, "comparado": "", "indice_paridade": np.nan,
                       "polo": x.polo, "fluxo_disponivel": x.volume_disponivel_raio, "status_escala": x.status_escala,
                       "fonte": x.fonte if isinstance(x.fonte, str) else "", "data_acesso": x.data_acesso, "status": "n/d" if x.polo == "n/d" else "realizado",
                       "nota": "", "papel": "polo"})
    return pd.DataFrame(linhas), par


def main() -> None:
    r, par = registro()
    r.to_csv(PASTA / "registro_cadeias.csv", index=False, lineterminator="\n")
    par.to_csv(PASTA / "paridade_cadeias.csv", index=False, lineterminator="\n")
    print(r[r.papel != "polo"].groupby(["setor", "status"]).size().to_string())


if __name__ == "__main__":
    main()
