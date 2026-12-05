"""
Pressão entre gerações: Estruturadores (contribuintes) por Ascendente (aposentado) em ciclos de 25 anos, para Itália, Coreia do
Sul, Japão e Costa Rica, e o esquema de gerações com fecundidade 1,0.

Leitura complementar (não integra o working paper). Base: motor de coorte do AINU (src/projecao.py, ONU WPP 2024; mortalidade e
migração da ONU) e os totais por faixa de idade de data/contas_coorte/base.json.

O que a conta supõe:
- Os valores por pessoa são os do ano das contas de cada país e ficam constantes (sem ganho de produtividade).
- O que o idoso recebe é o saldo líquido com o Estado (dinheiro e serviços recebidos menos o que paga). Família, poupança e
  previdência privada ficam de fora.
- A carga é uma equivalência (saldo dos Ascendentes dividido pela renda do trabalho dos Estruturadores), não uma alíquota legal.
- Os ciclos de 25 anos acompanham as gerações de forma aproximada.
- A conta não mede se uma carga maior leva a menos filhos ou a deixar de pagar.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from src import contas_coorte as C
from src.projecao import projetar, tfr_onu, trajetoria_tfr

PAISES = C.PAISES
CICLOS = (2024, 2049, 2074, 2099)
REPOSICAO = 2.1
TFR_ESQUEMA = 1.0
BASE_ESQUEMA = 1000.0 / 3.0     # três coortes iguais somando 1.000


def esquema(tfr: float = TFR_ESQUEMA, impactos: int = 4) -> list:
    """Momentos separados por 25 anos. Cada linha traz [jovens, estruturadores, ascendentes], o total e os ascendentes por
    estruturador. A cada momento nasce uma coorte igual à anterior multiplicada por tfr / 2,1. Valores sem arredondar."""
    fator = tfr / REPOSICAO
    nascidas = [BASE_ESQUEMA] * 3                          # da mais velha para a mais nova
    saida = []
    for momento in range(impactos + 1):
        if momento:
            nascidas.append(nascidas[-1] * fator)
        velha, meio, jovem = nascidas[-3:]
        saida.append(dict(coortes=[jovem, meio, velha], total=jovem + meio + velha, asc_por_estr=velha / meio))
    return saida


def contas(iso: str) -> dict:
    """Valores por pessoa, na moeda do país: saldo líquido com o Estado, consumo do Ascendente e renda do trabalho do Estruturador."""
    x = C.base()["paises"][iso]
    escala = C._ESCALA[x["escala"]]
    n = {g: x["pop_mil"][g] * 1e3 for g in "DEA"}
    if "estado_saldo" in x:
        saldo = {g: x["estado_saldo"][g] for g in "DEA"}
    else:
        saldo = {g: x["estado_recebido"][g] - x["tributos"][g] for g in "DEA"}
    return dict(
        ano=x["ano"], moeda=x["moeda"],
        saldo_a=saldo["A"] * escala / n["A"],
        consumo_a=x["consumo"]["A"] * escala / n["A"],
        renda_e=x["renda_trabalho"]["E"] * escala / n["E"],
    )


def _coortes(res, iso: str) -> dict:
    """População (milhões) de Descendentes, Estruturadores e Ascendentes em cada ano de CICLOS."""
    ultimo_d, primeiro_a = C.cortes(iso)
    saida = {}
    for ano in CICLOS:
        p = res.pop[:, :, int(ano - res.anos[0])].sum(axis=0) / 1000.0
        saida[ano] = dict(D=float(p[: ultimo_d + 1].sum()), E=float(p[ultimo_d + 1: primeiro_a].sum()), A=float(p[primeiro_a:].sum()))
    return saida


def serie(iso: str, cenario: str = "hoje", migracao: str = "un") -> list:
    """Uma linha por ano de CICLOS. cenario: "hoje" (TFR de 2024 mantida) ou "reposicao" (chega a 2,1 em 25 anos).

    carga_pct: parte da renda do trabalho dos Estruturadores equivalente ao saldo dos Ascendentes, se o idoso continua a receber o mesmo.
    perda_saldo_pct e perda_consumo_pct: o que o idoso perde se os Estruturadores continuam a entregar a mesma parte da renda de 2024.
    """
    onu = tfr_onu(iso)
    if cenario == "hoje":
        tfr = np.full_like(onu, float(onu[0]))
    elif cenario == "reposicao":
        tfr = trajetoria_tfr(iso, REPOSICAO)
    else:
        raise ValueError(cenario)
    pop = _coortes(projetar(iso, tfr, migracao=migracao), iso)
    c = contas(iso)
    razao0 = pop[CICLOS[0]]["E"] / pop[CICLOS[0]]["A"]
    linhas = []
    for ano in CICLOS:
        p = pop[ano]
        razao = p["E"] / p["A"]
        perda = 1.0 - razao / razao0
        linhas.append(dict(
            ano=ano, D=p["D"], E=p["E"], A=p["A"], e_por_a=razao,
            carga_pct=100 * c["saldo_a"] * p["A"] / (c["renda_e"] * p["E"]),
            perda_saldo_pct=100 * perda,
            perda_consumo_pct=100 * c["saldo_a"] * perda / c["consumo_a"],
        ))
    return linhas


def descendente(iso: str) -> dict:
    """Quem é Descendente hoje: trabalha por volta de 2049 e se aposenta por volta de 2074 (ciclos aproximados)."""
    hoje, rep = serie(iso, "hoje"), serie(iso, "reposicao")
    return dict(
        carga_hoje_pct=hoje[0]["carga_pct"],
        carga_2049_pct=hoje[1]["carga_pct"],
        # aposentado em 2074: variação do que recebe se os filhos entregam a mesma parte da renda que ele entregou em 2049
        mesma_parte_pct=100 * (hoje[2]["e_por_a"] / hoje[1]["e_por_a"] - 1),
        # variação se os filhos entregam só a parte de 2024
        parte_de_hoje_pct=100 * (hoje[2]["e_por_a"] / hoje[0]["e_por_a"] - 1),
        reposicao_pct=100 * (rep[2]["e_por_a"] / rep[1]["e_por_a"] - 1),
    )


@lru_cache(maxsize=1)
def publica() -> dict:
    """Tudo o que a página inicial usa."""
    paises = []
    for iso in PAISES:
        paises.append(dict(
            iso=iso, ano_contas=contas(iso)["ano"], tfr=float(tfr_onu(iso)[0]), corte_d=C.cortes(iso)[0], corte_a=C.cortes(iso)[1],
            hoje=serie(iso, "hoje"), reposicao=serie(iso, "reposicao"), sem_migracao=serie(iso, "hoje", "zero"),
            descendente=descendente(iso),
        ))
    return dict(anos=list(CICLOS), esquema=dict(tfr=TFR_ESQUEMA, momentos=esquema()), paises=paises)
