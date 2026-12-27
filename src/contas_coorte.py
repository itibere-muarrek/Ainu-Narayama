"""
Contas por coorte e por casal para Itália, Coreia do Sul, Japão e Costa Rica: o que cada posição do ciclo recebe, entrega e conserva,
o investimento do casal com a fecundidade de cada país, o valor de simetria e as razões do Narayama Invertido.

Leitura complementar (não integra o working paper). Base: data/contas_coorte/base.json (gerado por scripts/gerar_contas_coorte.py;
fontes em docs/contas_coorte_fonte.md). Posições: D = Descendente; U = adulto em URSS com filhos; S = adulto sem filhos; A = Ascendente.

Suposições (o que não é observado):
- U e S dividem os Estruturadores pela parcela que teve filho (PARCELA_COM_FILHOS), com a mesma renda, tributos e recebimentos por pessoa.
- A transferência privada para os Descendentes e a transferência pública à família são atribuídas a U.
- Itália: horas de cuidado (ISTAT, 2014) valoradas a W_ITA. Coreia: saldo das contas de tempo do KOSIS (2024).
- Japão e Costa Rica: contas oficiais do cuidado dos filhos (CUIDADO), levadas ao ano do perfil pelo número de crianças e pelos preços, com as
  mesmas horas por criança; todo o cuidado é atribuído a U (a fonte não separa os avós). O cuidado a idosos não é medido (None).
- A Coreia publica as transferências em saldo; o que a fonte não separa fica como None (não disponível).
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from src.emprego_paper3 import PARAMETROS
from src.ficha_urss import JPN as JPN_EMPREGO

BASE = Path(__file__).resolve().parent.parent / "data" / "contas_coorte" / "base.json"

PAISES = ["ITA", "KOR", "JPN", "CRI"]
POSICOES = ["D", "U", "S", "A"]
TFT = {"ITA": 1.14, "KOR": 0.80, "JPN": 1.14, "CRI": 1.12}                    # 2025
PARCELA_COM_FILHOS = {"ITA": 0.77, "KOR": 0.87, "JPN": 0.72, "CRI": 0.86}     # coorte que teve filho (simulado)
RHO, RHO_MIN, RHO_MAX = 0.75, 0.65, 0.85
ANOS_FORMACAO = 23
W_ITA = 7.45                                 # EUR por hora (CCNL 2026, trabalho doméstico e de cuidado)
H_CRIANCA, H_ADULTO = 5.7e9, 0.815e9         # horas por ano de cuidado em famílias conviventes, ISTAT, 2014
COM_HORAS = ("ITA", "KOR", "JPN", "CRI")
SEM_IDOSOS = ("JPN", "CRI")                  # só o cuidado dos filhos é medido

# Cuidado dos filhos sem remuneração no Japão e na Costa Rica: valor na moeda local e horas, no ano da fonte.
# JPN: Cabinet Office, 2021, ¥ 14,418 trilhões, a ¥ 1.502 por hora (educadora infantil); horas = valor / hora.
# CRI: Banco Central, 2022, ₡ 9,6 billones de trabalho doméstico não remunerado x 13,3% (cuidado de menores), lido na imprensa; horas da
#      ENUT 2022 (INAMU): mulheres 30,5% x 11 h 56 e homens 20,0% x 7 h 19 por semana, pessoas de 12 anos ou mais (Banco Mundial:
#      total menos 12/15 da população de 0 a 14 anos).
# Ajuste ao ano do perfil (Banco Mundial): população de 0 a 14 anos e índice de preços ao consumidor, ano do perfil / ano da fonte.
_CRI_M = (2_569_726 - 0.8 * 493_319) * 0.305 * (11 + 56 / 60) * 365 / 7
_CRI_H = (2_512_039 - 0.8 * 514_885) * 0.200 * (7 + 19 / 60) * 365 / 7
_FONTE_CUIDADO = {                           # (valor, horas, crianças perfil / fonte, preços perfil / fonte)
    "JPN": (14.418e12, 14.418e12 / 1_502, 15_660_145 / 15_142_451, 105.484267885392 / 105.211812269291),
    "CRI": (9.6e12 * 0.133, _CRI_M + _CRI_H, 1_104_685 / 1_008_204, 115.325904176069 / 142.944768574546),
}
CUIDADO = {iso: {"valor": v * k * p, "horas": h * k} for iso, (v, h, k, p) in _FONTE_CUIDADO.items()}

# Salário-hora na moeda local: custo de contratação do cuidado e salário próprio da mulher e do homem.
# ITA: mínimo contratual da babá (CCNL, 2026) e salário-hora bruto (ISTAT, 2022, unidades com 10 ou mais empregados).
# KOR: tarifa do serviço público de cuidado infantil (2025) e salário-hora total (Ministério do Emprego e Trabalho, junho de 2024).
# JPN: valor por hora da conta oficial do cuidado (CUIDADO), nos preços de 2019, e ganho mensal regular de 2025 dividido por HORAS_MES_JPN (suposição).
# CRI: valor por hora da conta oficial do cuidado (CUIDADO), nos preços de 2013; o próprio é a renda NTA do adulto por HORAS_ANO_CRI,
#      igual para os dois (a fonte não separa por sexo). As duas divisões por horas são suposições.
HORAS_MES_JPN, HORAS_ANO_CRI = 165, 2000
SALARIO_HORA = {
    "ITA": {"contratacao": W_ITA, "mulher": 15.9, "homem": 16.8},
    "KOR": {"contratacao": 12_180.0, "mulher": 20_363.0, "homem": 28_734.0},
    "JPN": {"contratacao": CUIDADO["JPN"]["valor"] / CUIDADO["JPN"]["horas"], "mulher": 285_900 / HORAS_MES_JPN, "homem": 373_400 / HORAS_MES_JPN},
    "CRI": {"contratacao": CUIDADO["CRI"]["valor"] / CUIDADO["CRI"]["horas"], "mulher": None, "homem": None},
}
# Parte feminina das horas: ITA, ISTAT 2014 (crianças; adultos e dependentes). KOR, KOSTAT 2024, horas a mais com pré-escolar.
# JPN, valor do cuidado de filhos, 2021. CRI, horas de cuidado de menores, ENUT 2022.
PARTE_MULHER = {"ITA": (0.708, 0.574), "KOR": (0.72,), "JPN": (11_196 / 14_418,), "CRI": (_CRI_M / (_CRI_M + _CRI_H),)}
ORIGEM_HORAS = {"ITA": "observadas", "KOR": "derivadas", "JPN": "derivadas", "CRI": "derivadas"}
# unidade em que os valores por pessoa e por casal são devolvidos (na moeda local)
UNIDADE = {"ITA": 1e3, "KOR": 1e6, "JPN": 1e6, "CRI": 1e6}
_ESCALA = {"bilhoes": 1e9, "trilhoes": 1e12}

FONTES = {  # (nome em português, nome em inglês, endereço)
    "ITA": ("European National Transfer Accounts 2.0.1, Itália 2023 (Hammer et al., 2026; CC BY 4.0)",
            "European National Transfer Accounts 2.0.1, Italy 2023 (Hammer et al., 2026; CC BY 4.0)", "https://doi.org/10.5281/zenodo.24141615"),
    "KOR": ("KOSIS, contas de transferências e de transferências de tempo, 2024", "KOSIS, transfer accounts and time transfer accounts, 2024",
            "https://kosis.kr/eng/"),
    "JPN": ("IPSS (2025), The Japanese NTA Data Fiscal Year 2019, Version 3.0", "IPSS (2025), The Japanese NTA Data Fiscal Year 2019, Version 3.0",
            "https://www.ipss.go.jp/projects/NTA/index.html"),
    "CRI": ("CCP-UCR, Cuentas Nacionales de Transferencias 2013 (somente agregados derivados)",
            "CCP-UCR, Cuentas Nacionales de Transferencias 2013 (derived aggregates only)", "https://ccp.ucr.ac.cr/"),
    "horas_ita": ("ISTAT (2019), I tempi della vita quotidiana, cap. 1.3 (horas de 2014)", "ISTAT (2019), I tempi della vita quotidiana, ch. 1.3 (2014 hours)",
                  "https://www.istat.it/it/files/2019/05/ebook-I-tempi-della-vita-quotidiana.pdf"),
    "salario_ita": ("ISTAT, La struttura delle retribuzioni in Italia, 2022", "ISTAT, La struttura delle retribuzioni in Italia, 2022",
                    "https://www.istat.it/comunicato-stampa/la-struttura-delle-retribuzioni-in-italia-anno-2022/"),
    "salario_kor": ("Ministério do Emprego e Trabalho da Coreia, junho de 2024 (Asiae, 2025)", "Korea Ministry of Employment and Labor, June 2024 (Asiae, 2025)",
                    "https://www.asiae.co.kr/en/article/2025042915200220229"),
    "salario_jpn": ("Basic Survey on Wage Structure 2025 (JIL, 2026)", "Basic Survey on Wage Structure 2025 (JIL, 2026)",
                    "https://www.jil.go.jp/english/estatis/esaikin/2026/documents/e202603.pdf"),
    "cuidado_jpn": ("Cabinet Office do Japão, valoração do trabalho doméstico não remunerado, 2021 (cuidado de filhos)",
                    "Cabinet Office of Japan, valuation of unpaid household work, 2021 (childcare)", "https://www.esri.cao.go.jp/jp/sna/sonota/satellite/roudou/contents/pdf/2021musyou00.pdf"),
    "cuidado_cri": ("Banco Central da Costa Rica, valor do trabalho doméstico não remunerado, 2022 (Delfino.cr); horas: INAMU, ENUT 2022",
                    "Central Bank of Costa Rica, value of unpaid household work, 2022 (Delfino.cr); hours: INAMU, ENUT 2022", "https://delfino.cr/2024/05/bccr-estimo-valor-del-trabajo-domestico-no-remunerado-en-96-billones-de-colones-anuales"),
}


@lru_cache(maxsize=1)
def base() -> dict:
    return json.loads(BASE.read_text(encoding="utf-8"))


def cortes(iso: str) -> tuple:
    """(última idade dos Descendentes, primeira idade dos Ascendentes)."""
    return tuple(base()["cortes"][iso])


def parte_familia(iso: str) -> float:
    """Parte (0 a 1) do consumo dos Descendentes paga por transferências privadas da família, medida na própria base."""
    x = base()["paises"][iso]
    return x["familia_privada_saldo"]["D"] / x["consumo"]["D"]


def quem_paga(iso: str) -> list:
    """
    De cada 100 consumidos pelos Descendentes (privado e público): [família, Estado líquido de tributos, trabalho próprio, ativos e outros].
    A última parcela é o que falta para fechar 100. Na Coreia do Sul o Estado vem do saldo publicado (não há bruto por faixa).
    """
    x = base()["paises"][iso]
    c = x["consumo"]["D"]
    estado = x["estado_saldo"]["D"] if iso == "KOR" else x["estado_recebido"]["D"] - x["tributos"]["D"]
    fam, yl = x["familia_privada_saldo"]["D"], x["renda_trabalho"]["D"]
    return [100 * v / c for v in (fam, estado, yl, c - fam - estado - yl)]


def totais(iso: str) -> dict:
    """Totais anuais por posição, na escala da fonte (bilhões ou trilhões); população em milhares. None = não disponível."""
    x = base()["paises"][iso]
    s = PARCELA_COM_FILHOS[iso]
    pop, tf = x["pop_mil"], x["familia_privada_saldo"]

    def dividir(g):
        return {"D": g["D"], "U": g["E"] * s, "S": g["E"] * (1 - s), "A": g["A"]}

    t = {"pop": dividir(pop), "yl": dividir(x["renda_trabalho"]), "serv": dividir(x["servicos"])}
    if iso == "KOR":
        # dinheiro: só pensões e proteção social dos Ascendentes são mostradas; os tributos já estão no saldo
        t["din"] = {"D": None, "U": None, "S": None, "A": x["pensoes_protecao_social"]["A"]}
        t["imp"] = {p: None for p in POSICOES}
        t["estado"] = dividir(x["estado_saldo"])
        dos_pais, aos_asc = tf["D"], tf["A"]      # recebido pelos Descendentes; saldo recebido pelos Ascendentes
        t["fam"] = {"D": dos_pais, "U": -dos_pais - aos_asc * s, "S": -aos_asc * (1 - s), "A": aos_asc}
    else:
        din = {p: v for p, v in dividir({g: x["pensoes"][g] + x["outras_transferencias"][g] for g in "DEA"}).items()}
        fp = x["familia_publica"]
        if fp:                                    # transferência pública à família: toda aos adultos com filhos
            din = {"D": din["D"] + fp["D"], "U": din["U"] + fp["E"], "S": din["S"], "A": din["A"] + fp["A"]}
        t["din"] = din
        t["imp"] = dividir(x["tributos"])
        t["estado"] = {p: din[p] + t["serv"][p] - t["imp"][p] for p in POSICOES}
        t["fam"] = {"D": tf["D"], "U": -max(0.0, -tf["E"]), "S": 0.0, "A": -max(0.0, -tf["A"])}

    rec = {p: 0.0 for p in POSICOES}              # cuidado não remunerado recebido
    dado = {p: 0.0 for p in POSICOES}             # cuidado não remunerado dado
    if iso == "ITA":
        esc = _ESCALA[x["escala"]]
        crianca, adulto = H_CRIANCA * W_ITA / esc, H_ADULTO * W_ITA / esc
        n_adultos = sum(t["pop"][p] for p in "USA")
        rec["D"], rec["A"] = crianca, adulto
        dado = {"D": 0.0, "U": crianca + adulto * t["pop"]["U"] / n_adultos,
                "S": adulto * t["pop"]["S"] / n_adultos, "A": adulto * t["pop"]["A"] / n_adultos}
    elif iso == "KOR":
        tempo = x["tempo_saldo_dado"]
        rec["D"] = -tempo["D"]
        dado["U"], dado["A"] = tempo["E"], tempo["A"]       # o que os Estruturadores dão vai todo à URSS
    else:                                         # só o cuidado dos filhos; o de idosos não é medido
        v = CUIDADO[iso]["valor"] / _ESCALA[x["escala"]]
        rec = {"D": v, "U": 0.0, "S": 0.0, "A": None}
        dado = {"D": 0.0, "U": v, "S": None, "A": None}
    t["sp_rec"], t["sp_da"] = rec, dado
    return t


def _por_cabeca(iso: str, total: float, pop_mil: float) -> float:
    """Total na escala da fonte e população em milhares -> valor por pessoa na UNIDADE do país."""
    return total * _ESCALA[base()["paises"][iso]["escala"]] / (pop_mil * 1e3) / UNIDADE[iso]


def por_pessoa(iso: str) -> dict:
    """Por posição, por pessoa e por ano, na UNIDADE do país (ITA mil EUR; KOR, JPN, CRI milhões da moeda local)."""
    t = totais(iso)
    saida = {}
    for p in POSICOES:
        n = t["pop"][p]

        def v(chave, p=p, n=n):
            return None if t[chave][p] is None else _por_cabeca(iso, t[chave][p], n)

        din, serv, estado, fam = v("din"), v("serv"), v("estado"), v("fam")
        sp_rec, sp_da, imp, yl = v("sp_rec"), v("sp_da"), v("imp"), v("yl")
        fam_rec, fam_da = max(0.0, fam), max(0.0, -fam)
        recebe = (din or 0.0) + serv + fam_rec + (sp_rec or 0.0)
        entrega = None if imp is None else imp + fam_da + (sp_da or 0.0)
        saldo = estado + fam + (sp_rec or 0.0) - (sp_da or 0.0)
        saida[p] = dict(yl=yl, din=din, serv=serv, fam_rec=fam_rec, sp_rec=sp_rec, recebe=recebe, imp=imp, fam_da=fam_da,
                        sp_da=sp_da, entrega=entrega, estado=estado, saldo=saldo, conserva=yl + saldo)
    return saida


def casal(iso: str) -> dict:
    """Casal de dois Estruturadores médios com a TFT de 2025, por ano, na UNIDADE do país. None = não disponível."""
    x = base()["paises"][iso]
    t = totais(iso)
    esc = _ESCALA[x["escala"]]
    jovens = x["pop_mil"]["D"]
    estruturadores = x["pop_mil"]["E"]
    renda = t["yl"]["U"] + t["yl"]["S"]
    if iso != "KOR":
        renda += t["din"]["U"] + t["din"]["S"]
    renda = 2 * _por_cabeca(iso, renda, estruturadores)
    tf = x["familia_privada_saldo"]
    dinheiro_pais = tf["D"] if iso == "KOR" else max(0.0, -tf["E"])
    din = _por_cabeca(iso, dinheiro_pais, jovens) * TFT[iso]

    horas = idosos = h_filhos = h_idosos = None
    if iso == "ITA":
        n_adultos = sum(t["pop"][p] for p in "USA")
        h_filhos = H_CRIANCA / (jovens * 1e3) * TFT[iso]
        h_idosos = 2 * H_ADULTO / (n_adultos * 1e3)
        horas, idosos = h_filhos * W_ITA / UNIDADE[iso], h_idosos * W_ITA / UNIDADE[iso]
    elif iso == "KOR":
        horas = _por_cabeca(iso, x["tempo_saldo_dado"]["E"], jovens) * TFT[iso]
        idosos = 0.0                              # os Ascendentes dão mais tempo do que recebem
    else:
        h_filhos = CUIDADO[iso]["horas"] / (jovens * 1e3) * TFT[iso]
        horas = CUIDADO[iso]["valor"] / (jovens * 1e3) * TFT[iso] / UNIDADE[iso]
    hoje = None
    if x.get("familia_publica"):
        hoje = _por_cabeca(iso, x["familia_publica"]["E"], jovens) * TFT[iso]

    base_b = din + (horas or 0.0) + (idosos or 0.0)
    filhos_por_casal = max(1.0, TFT[iso] / PARCELA_COM_FILHOS[iso])
    com_filho = filhos_por_casal / TFT[iso] * (din + (horas or 0.0))
    return dict(renda=renda, din=din, horas=horas, idosos=idosos, h_filhos=h_filhos, h_idosos=h_idosos, base=base_b,
                sem_idosos=iso in SEM_IDOSOS, filhos_por_casal=filhos_por_casal, com_filho=com_filho, hoje=hoje,
                rho_hoje=None if hoje is None else hoje / base_b,
                simetria=RHO * base_b, simetria_min=RHO_MIN * base_b, simetria_max=RHO_MAX * base_b,
                simetria_mes=RHO * base_b / 12, simetria_23_anos=RHO * base_b * ANOS_FORMACAO)


def casal_salario_proprio(iso: str) -> dict:
    """
    As horas sem remuneração do casal a dois preços: custo de contratação e salário-hora próprio da mulher e do homem
    (nunca abaixo do custo de contratação). Horas por casal e por ano; valores na UNIDADE do país.
    Origem das horas: ITA observadas; KOR derivadas (saldo em won / tarifa de contratação, inclui trabalho doméstico);
    JPN e CRI das contas oficiais do cuidado dos filhos (CUIDADO), só filhos.
    """
    c = casal(iso)
    w = dict(SALARIO_HORA[iso])
    if w["mulher"] is None:
        w["mulher"] = w["homem"] = por_pessoa(iso)["U"]["yl"] * UNIDADE[iso] / HORAS_ANO_CRI
    if iso == "ITA":
        horas = (c["h_filhos"], c["h_idosos"])
    elif iso == "KOR":
        horas = (c["horas"] * UNIDADE[iso] / w["contratacao"],)
    else:
        horas = (c["h_filhos"],)
    piso = w["contratacao"]
    v_contratacao = sum(horas) * piso / UNIDADE[iso]
    v_proprio = sum(t * (f * max(piso, w["mulher"]) + (1 - f) * max(piso, w["homem"]))
                    for t, f in zip(horas, PARTE_MULHER[iso])) / UNIDADE[iso]

    def conta(valor: float) -> dict:
        b = c["din"] + valor
        return dict(valor=valor, base=b, pct=100 * b / c["renda"], simetria=RHO * b, simetria_mes=RHO * b / 12)

    return dict(horas=sum(horas), origem=ORIGEM_HORAS[iso], parte_mulher=PARTE_MULHER[iso], salario=w,
                contratacao=conta(v_contratacao), proprio=conta(v_proprio))


def restituicao_total(iso: str) -> float:
    """RHO x (dinheiro dos pais aos Descendentes + cuidado dado pela URSS), total do país por ano, na moeda local."""
    x = base()["paises"][iso]
    tf = x["familia_privada_saldo"]
    dinheiro = tf["D"] if iso == "KOR" else max(0.0, -tf["E"])
    horas = totais(iso)["sp_da"]["U"] or 0.0
    return RHO * (dinheiro + horas) * _ESCALA[x["escala"]]


def quem_poe(iso: str) -> dict:
    """Parcela (%) de cada posição no que é posto nos Descendentes: dinheiro da família, tributos e, onde medido, cuidado."""
    x = base()["paises"][iso]
    t = totais(iso)
    s = PARCELA_COM_FILHOS[iso]
    tf = x["familia_privada_saldo"]
    if iso == "KOR":
        publico = x["estado_saldo"]["D"]          # saldo público recebido pelos Descendentes
        v = {"D": 0.0, "U": tf["D"] + publico * s + t["sp_da"]["U"], "S": publico * (1 - s), "A": t["sp_da"]["A"]}
    else:
        tributos = x["tributos"]
        total = sum(tributos.values())
        recebido = x["estado_recebido"]["D"]      # o que os Descendentes recebem do Estado, financiado na proporção dos tributos
        v = {p: recebido * t["imp"][p] / total for p in POSICOES}
        v["U"] += max(0.0, -tf["E"])
        v["A"] += max(0.0, -tf["A"])
        v["U"] += t["sp_rec"]["D"]
    soma = sum(v.values())
    return {p: 100 * v[p] / soma for p in POSICOES}


def empregos(iso: str) -> dict:
    """
    Empregos que o consumo de cada posição sustenta em um ano (estimativa): consumo final por pessoa e intensidade de emprego da
    ICIO 2019 x população do ano do perfil, repartidos pela parcela de cada posição no consumo NTA. Valores em número de empregos.
    """
    x = base()["paises"][iso]
    p = JPN_EMPREGO if iso == "JPN" else PARAMETROS[iso]
    total = p["pc_medio_usd"] * p["inten"] / 1e6 * sum(x["pop_mil"].values()) * 1e3
    c, s = x["consumo"], PARCELA_COM_FILHOS[iso]
    soma = sum(c.values())
    parte = {"D": c["D"] / soma, "U": c["E"] * s / soma, "S": c["E"] * (1 - s) / soma, "A": c["A"] / soma}
    return {k: total * v for k, v in parte.items()}


FLUXOS = (("U", "D"), ("S", "D"), ("A", "D"), ("U", "A"), ("S", "A"))


def fluxos(iso: str) -> list:
    """
    O que cada posição entrega aos Descendentes e aos Ascendentes em um ano, na moeda local (unidades, não bilhões):
    dinheiro da família, parte paga por impostos (financiada na proporção dos tributos de cada posição; Coreia: saldo público) e
    cuidado sem remuneração (valor e horas). None = não disponível na fonte.
    """
    x = base()["paises"][iso]
    t = totais(iso)
    esc = _ESCALA[x["escala"]]
    s = PARCELA_COM_FILHOS[iso]
    tf = x["familia_privada_saldo"]
    saida = []
    for de, para in FLUXOS:
        parte = {"U": s, "S": 1 - s, "A": 0.0}[de]
        if iso == "KOR":
            imposto = x["estado_saldo"][para] * parte
            familia = {"D": tf["D"] if de == "U" else 0.0, "A": tf["A"] * parte}[para]
        else:
            imposto = x["estado_recebido"][para] * t["imp"][de] / sum(x["tributos"].values())
            familia = max(0.0, -tf["E"]) if (de, para) == ("U", "D") else (max(0.0, -tf["A"]) if (de, para) == ("A", "D") else 0.0)
        cuidado = horas = None
        if iso == "ITA":
            cuidado = {("U", "D"): t["sp_rec"]["D"], ("U", "A"): t["sp_da"]["U"] - t["sp_rec"]["D"], ("S", "A"): t["sp_da"]["S"]}.get((de, para), 0.0)
            horas = cuidado * esc / W_ITA
        elif iso == "KOR":
            cuidado = t["sp_da"][de] if para == "D" else 0.0
            horas = cuidado * esc / SALARIO_HORA["KOR"]["contratacao"]        # derivadas do saldo em won
        elif para == "D":                         # JPN e CRI: todo o cuidado dos filhos é de U; o dos avós não é separado (None)
            cuidado = {"U": t["sp_da"]["U"], "S": 0.0, "A": None}[de]
            horas = {"U": CUIDADO[iso]["horas"], "S": 0.0, "A": None}[de]
        saida.append(dict(de=de, para=para, familia=familia * esc, imposto=imposto * esc,
                          cuidado=None if cuidado is None else cuidado * esc, horas=horas))
    return saida


def ficha_publica(iso: str) -> dict:
    """
    Leitura agregada por posição para a página inicial: população, renda do trabalho, consumo, Estado, empregos, o que cada posição
    entrega aos Descendentes e aos Ascendentes e, por adulto, a comparação entre a URSS com filhos e o adulto sem filhos.
    Dinheiro na moeda local (unidades).
    """
    x = base()["paises"][iso]
    t = totais(iso)
    esc = _ESCALA[x["escala"]]
    emp = empregos(iso)
    s = PARCELA_COM_FILHOS[iso]
    consumo = {"D": x["consumo"]["D"], "U": x["consumo"]["E"] * s, "S": x["consumo"]["E"] * (1 - s), "A": x["consumo"]["A"]}
    total = {"pop": sum(t["pop"].values()), "yl": sum(t["yl"].values()), "c": sum(consumo.values())}
    kor = iso == "KOR"
    posicoes = {}
    for p in POSICOES:
        n = t["pop"][p] * 1e3
        posicoes[p] = dict(
            pessoas=n, pop_pct=100 * t["pop"][p] / total["pop"],
            renda=t["yl"][p] * esc, renda_pct=100 * t["yl"][p] / total["yl"],
            consumo_pct=100 * consumo[p] / total["c"],
            recebe_estado=None if kor else (t["din"][p] + t["serv"][p]) * esc,
            paga_estado=None if kor else t["imp"][p] * esc,
            saldo_estado=t["estado"][p] * esc,
            empregos=emp[p], empregos_por_pessoa=emp[p] / n,
        )
    fx = fluxos(iso)
    adulto = {}
    for p in ("U", "S"):
        meus = [f for f in fx if f["de"] == p]
        n = posicoes[p]["pessoas"]
        dinheiro = sum(f["familia"] + f["imposto"] for f in meus)
        adulto[p] = dict(
            dinheiro=dinheiro / n, de_cada_100=100 * dinheiro / posicoes[p]["renda"],
            cuidado=sum(f["cuidado"] or 0.0 for f in meus) / n,      # a parte não medida (idosos) fica fora
            horas=sum(f["horas"] or 0.0 for f in meus) / n,
        )
    return dict(ano=x["ano"], moeda=x["moeda"], posicoes=posicoes, fluxos=fx, adulto=adulto, parcela_com_filhos=s)


def razoes(iso: str) -> dict:
    """Quatro razões por pessoa. None quando a fonte não permite a conta."""
    p = por_pessoa(iso)
    kor = iso == "KOR"
    estado_bruto = None if kor else (p["A"]["din"] + p["A"]["serv"]) / (p["D"]["din"] + p["D"]["serv"])
    return dict(
        estado_recebido_a_d=estado_bruto,
        estado_saldo_a_d=p["A"]["estado"] / p["D"]["estado"],
        recebido_total_a_d=None if kor else p["A"]["recebe"] / p["D"]["recebe"],
        saldo_negativo_u_s=p["U"]["saldo"] / p["S"]["saldo"],
    )
