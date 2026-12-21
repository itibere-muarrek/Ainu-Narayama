"""IVAT interno x interno por estado: calçados, vestuário e têxteis (CNAE 13, 14, 15).

Fonte: IBGE, Pesquisa Industrial Anual - Empresa, tabela 10457 (2024), unidades locais
de empresas com 5 ou mais pessoas ocupadas. Uma aba por estado de referência; cada aba
compara o estado de referência com os demais e com o Brasil.
Uso: python scripts/territorial/brasil/ivat_interno_estados.py
"""
import json
import urllib.request
from pathlib import Path

import pandas as pd

ANO = 2024
RAIZ = Path(__file__).resolve().parents[3]
RAW = RAIZ / "data/territorial/bra/raw"
OUT = RAIZ / "data/ivat/processed/planilhas"
URL = ("https://apisidra.ibge.gov.br/values/t/10457/n3/all/v/631,673,834,835,839,810,811"
       f"/p/{ANO}/c12762/116965,116985,116994")
VARS = {"631": "pessoal", "673": "salarios", "834": "encargos", "835": "receita_liquida",
        "839": "custos_industriais", "810": "vbpi", "811": "vti"}
SIGLA = {"Rondônia": "RO", "Acre": "AC", "Amazonas": "AM", "Roraima": "RR", "Pará": "PA",
         "Amapá": "AP", "Tocantins": "TO", "Maranhão": "MA", "Piauí": "PI", "Ceará": "CE",
         "Rio Grande do Norte": "RN", "Paraíba": "PB", "Pernambuco": "PE", "Alagoas": "AL",
         "Sergipe": "SE", "Bahia": "BA", "Minas Gerais": "MG", "Espírito Santo": "ES",
         "Rio de Janeiro": "RJ", "São Paulo": "SP", "Paraná": "PR", "Santa Catarina": "SC",
         "Rio Grande do Sul": "RS", "Mato Grosso do Sul": "MS", "Mato Grosso": "MT",
         "Goiás": "GO", "Distrito Federal": "DF", "Brasil": "BR"}

COLUNAS = {
    "estado": "Estado",
    "pessoal": "Pessoas ocupadas",
    "salario_por_pessoa": "Salário por pessoa (R$ mil/ano)",
    "encargos_sobre_salario": "Encargos sobre o salário",
    "custo_trabalho_por_pessoa": "Custo do trabalho por pessoa (R$ mil/ano)",
    "parte_trabalho_vti": "Parte do trabalho no valor da transformação",
    "parte_trabalho_vp": "Parte do trabalho no valor da produção (w)",
    "sp_vp": "sp/vp (salários ÷ valor da produção)",
    "vti_por_pessoa": "Valor da transformação por pessoa (R$ mil)",
    "falta_encargos": "Falta de encargos diante da referência",
    "B2": "B2 trabalho (falta de encargos × w do estado)",
    "falta_custo_trabalho": "Falta de custo do trabalho diante da referência",
    "S": "S (parte do trabalho ref. ÷ estado)",
    "vti_relativo": "Valor da transformação por pessoa ÷ referência",
}
PCT = {"encargos_sobre_salario", "parte_trabalho_vti", "parte_trabalho_vp", "sp_vp", "falta_encargos", "B2",
       "falta_custo_trabalho"}


def coletar() -> pd.DataFrame:
    RAW.mkdir(parents=True, exist_ok=True)
    arq = RAW / f"pia_10457_cnae13_15_{ANO}.json"
    if not arq.exists():
        with urllib.request.urlopen(URL, timeout=300) as r:
            arq.write_bytes(r.read())
    r = json.loads(arq.read_text(encoding="utf-8"))
    k = {v: c for c, v in r[0].items()}
    d = pd.DataFrame([{"estado": x[k["Unidade da Federação"]], "var": x[k["Variável (Código)"]],
                       "v": x["V"]} for x in r[1:]])
    d["v"] = pd.to_numeric(d.v, errors="coerce")  # mil reais; "X"/"-" ficam vazios
    p = d.pivot_table(index="estado", columns="var", values="v", aggfunc="sum",
                      dropna=False).rename(columns=VARS)
    p.loc["Brasil"] = p.sum()
    return p


def indicadores(p: pd.DataFrame) -> pd.DataFrame:
    q = pd.DataFrame(index=p.index)
    q["pessoal"] = p.pessoal
    q["salario_por_pessoa"] = p.salarios / p.pessoal
    q["encargos_sobre_salario"] = p.encargos / p.salarios
    q["custo_trabalho_por_pessoa"] = (p.salarios + p.encargos) / p.pessoal
    q["parte_trabalho_vti"] = (p.salarios + p.encargos) / p.vti
    q["parte_trabalho_vp"] = (p.salarios + p.encargos) / p.vbpi
    q["sp_vp"] = p.salarios / p.vbpi
    q["vti_por_pessoa"] = p.vti / p.pessoal
    return q


def aba(q: pd.DataFrame, ref: str) -> pd.DataFrame:
    r = q.loc[ref]
    a = q.copy()
    a["falta_encargos"] = (1 + r.encargos_sobre_salario) / (1 + a.encargos_sobre_salario) - 1
    a["B2"] = a.falta_encargos * a.parte_trabalho_vp
    a["falta_custo_trabalho"] = r.custo_trabalho_por_pessoa / a.custo_trabalho_por_pessoa - 1
    a["S"] = r.parte_trabalho_vti / a.parte_trabalho_vti
    a["vti_relativo"] = a.vti_por_pessoa / r.vti_por_pessoa
    outros = a.drop(index=[ref]).sort_values("pessoal", ascending=False)
    if ref != "Brasil":
        outros = pd.concat([outros.loc[["Brasil"]], outros.drop(index="Brasil")])
    a = pd.concat([a.loc[[ref]], outros]).reset_index(names="estado")
    return a[list(COLUNAS)]


NOTAS = [
    ("IVAT interno × interno por estado", "Calçados, vestuário e têxteis (CNAE 2.0, divisões 13, 14 e 15)"),
    ("Fonte", f"IBGE, Pesquisa Industrial Anual - Empresa, tabela 10457, {ANO}; unidades locais de empresas com 5 ou mais pessoas ocupadas; valores em mil reais"),
    ("Aplicação", "Referência para a comparação indústria × indústria (CNPJ × CNPJ)"),
    ("Abas", "Uma aba por estado de referência (sigla); a primeira linha é o estado de referência"),
    ("Salário por pessoa", "salários, retiradas e outras remunerações ÷ pessoas ocupadas"),
    ("Encargos sobre o salário", "encargos sociais e trabalhistas, indenizações e benefícios ÷ salários"),
    ("Custo do trabalho por pessoa", "(salários + encargos) ÷ pessoas ocupadas"),
    ("Parte do trabalho no valor da transformação", "(salários + encargos) ÷ valor da transformação industrial"),
    ("Parte do trabalho no valor da produção (w)", "(salários + encargos) ÷ valor bruto da produção industrial"),
    ("sp/vp", "salários ÷ valor bruto da produção industrial"),
    ("Valor da transformação por pessoa", "valor da transformação industrial ÷ pessoas ocupadas"),
    ("Falta de encargos", "(1 + encargos ref.) ÷ (1 + encargos estado) − 1"),
    ("B2 trabalho", "falta de encargos × parte do trabalho no valor da produção do estado comparado (w); horas entram quando houver RAIS"),
    ("Falta de custo do trabalho", "custo do trabalho por pessoa ref. ÷ estado − 1"),
    ("S", "parte do trabalho ref. ÷ parte do trabalho estado (coeficiente de substituição, imputado ao final)"),
    ("Valor da transformação relativo", "valor da transformação por pessoa estado ÷ ref."),
    ("Blocos ainda sem dado por estado", "B1 carga tributária, B4 juros, B5 regimes especiais, B6 obrigações"),
    ("Células vazias", "dado não publicado pelo IBGE (sigilo ou inexistente)"),
]


def main() -> Path:
    q = indicadores(coletar())
    ordem = ["Brasil"] + list(q.drop(index="Brasil").sort_values("pessoal", ascending=False).index)
    OUT.mkdir(parents=True, exist_ok=True)
    arq = OUT / f"IVAT_interno_BRA_G2_estados_{ANO}.xlsx"
    with pd.ExcelWriter(arq, engine="openpyxl") as w:
        pd.DataFrame(NOTAS, columns=["Item", "Descrição"]).to_excel(w, sheet_name="Notas", index=False)
        for ref in ordem:
            t = aba(q, ref)
            t.columns = [COLUNAS[c] for c in t.columns]
            t.to_excel(w, sheet_name=SIGLA[ref], index=False)
            ws = w.sheets[SIGLA[ref]]
            for j, c in enumerate(COLUNAS, start=1):
                ws.column_dimensions[ws.cell(1, j).column_letter].width = 16 if j > 1 else 22
                fmt = "0.0%" if c in PCT else ("#,##0" if c == "pessoal" else "0.000" if c in ("S", "vti_relativo") else "#,##0.0")
                for i in range(2, ws.max_row + 1):
                    ws.cell(i, j).number_format = fmt
            ws.freeze_panes = "B2"
        w.sheets["Notas"].column_dimensions["A"].width = 42
        w.sheets["Notas"].column_dimensions["B"].width = 110
    return arq


if __name__ == "__main__":
    print(main())
