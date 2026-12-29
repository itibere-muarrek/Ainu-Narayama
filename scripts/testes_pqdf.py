"""Testes F1–F9 do PQDF-N* (EcoPol V1_1, Anexo 9-B) que é possível executar com os dados do repositório.

Executa F1 (reprodutibilidade), F2 (validade convergente), F4 (robustez classificatória), F5 (peso de cada ajuste, limiar de 'extensas'
= 3 países, e redundância exploratória da inércia), F7 (Farol), F8 (parcial: EIS, sem o IES) e F10 (elasticidade em TFR muito baixa);
registra por que F3, F6 e F9 NÃO foram executados. Limiares aprovados pelo autor em 11/12/2026. Nada aqui foi pré-registrado no sentido
estrito: especificações e execução são do mesmo dia, e isso consta no resultado. Grava docs/testes_pqdf_n_estrela.json e .md.

Uso: python scripts/testes_pqdf.py
"""
from __future__ import annotations

import json
import math
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from src.config import (  # noqa: E402
    AJUSTES_FALSEABILIDADE_POR_PAIS as AJ,
    CENARIOS_PQDF,
    COMPOSICAO_PERFIL_POR_PAIS,
    cortes_por_composicao,
)
from src.data_pipeline import executar_pipeline_completo  # noqa: E402
from src.tendencia import projetar_tendencia  # noqa: E402
from src.indices import classificar_zona_5  # noqa: E402
from src.nta_transferencias import capital_humano_por_crianca, paises as paises_nta  # noqa: E402
import scripts.gerar_indices_sistemicos as _gis  # noqa: E402

ANO = 2024
raw = pd.read_csv(RAIZ / "data" / "raw" / "un_wpp.csv").set_index(["pais_codigo", "ano"])
snap = pd.read_csv(RAIZ / "data" / "processed" / "n_index_2024.csv").set_index("codigo")
paises = list(snap.index)
res: dict = {"data": date.today().isoformat(), "ano_referencia": ANO, "aviso": (
    "Sensibilidades, especificações e limiares (aprovados em 11/12/2026) definidos no mesmo dia da execução, não pré-registrados: valem como diagnóstico, "
    "não como confirmação nem refutação formal. Os testes não executados constam como tal.")}

# ---------------------------------------------------------------- F1 reprodutibilidade
# Recalculo independente (sem src.*) a partir da tabela data/raw/un_wpp.csv, comparado ao pipeline sem arredondamento e ao CSV.
maior_dif_pipeline, maior_dif_csv = 0.0, 0.0
for c in paises:
    a, b = raw.loc[(c, ANO)], raw.loc[(c, ANO - 25)]
    ngii = (a.pop_base / a.pop_topo) * (a.nascimentos / a.mortes)
    n_obs = math.sqrt(ngii * (a.tfr / b.tfr))
    maior_dif_csv = max(maior_dif_csv, abs(n_obs - snap.loc[c, "n_estrela"]))
n1 = executar_pipeline_completo(ANO).set_index("codigo")
n2 = executar_pipeline_completo(ANO).set_index("codigo")
maior_dif_pipeline = float((n1.n_estrela - n2.n_estrela).abs().max())
res["F1"] = {
    "teste": "Reprodutibilidade",
    "criterio": "diferença numérica > 1e-8 ou artefato não reconstruível",
    "dif_max_duas_execucoes": maior_dif_pipeline,
    "dif_max_recalculo_independente_vs_csv": maior_dif_csv,
    "tolerancia_do_csv": "5e-5 (o CSV publica 4 casas decimais)",
    "resultado": "passa" if maior_dif_pipeline <= 1e-8 and maior_dif_csv <= 5e-5 else "falha",
    "limite": "Parte da tabela data/raw/un_wpp.csv (derivada do WPP 2024); não refaz o download dos arquivos de ~200 MB da ONU.",
}

# ---------------------------------------------------------------- F4 robustez classificatória
z = np.load(RAIZ / "data" / "processed" / "projecao_inputs.npz", allow_pickle=True)
anos_npz = list(z["anos"])
codigos_npz = [str(x) for x in z["codigos"]]


def n_com_cortes(c: str, deslocamento: int) -> float | None:
    """N*_Obs com os cortes etários do país deslocados em `deslocamento` anos (Pop_Base e Pop_Topo)."""
    pop = z[f"{c}_pop"].sum(axis=0)  # [idade, ano]
    k = anos_npz.index(ANO)
    base_max, topo_min = cortes_por_composicao(COMPOSICAO_PERFIL_POR_PAIS[c])
    base = pop[0 : base_max + deslocamento + 1, k].sum()
    topo = pop[topo_min + deslocamento :, k].sum()
    a = raw.loc[(c, ANO)]
    return math.sqrt((base / topo) * (a.nascimentos / a.mortes) * snap.loc[c, "fator_geracional"])


sens: dict[str, dict] = {}
base_obs = snap["n_estrela"]
zona_obs = snap["status"]


def avaliar(nome: str, serie: pd.Series) -> None:
    zonas = serie.map(lambda n: classificar_zona_5(n * n))
    sens[nome] = {
        "spearman": round(float(base_obs.rank().corr(serie.rank())), 4),  # Spearman = Pearson dos postos
        "concordancia_de_zonas": round(float((zonas == zona_obs).mean()), 4),
        "paises_que_mudam_de_zona": sorted(zonas.index[zonas != zona_obs].tolist()),
    }


for d in (-1, 1):
    avaliar(f"cortes etários {d:+d} ano", pd.Series({c: n_com_cortes(c, d) for c in paises}))
for suf, chave in CENARIOS_PQDF.items():
    avaliar(f"cenário {chave} (N*_{suf})", snap[f"n_estrela_{suf}"])

fica_ok = {
    k: v["spearman"] >= 0.85 and v["concordancia_de_zonas"] >= 0.80 for k, v in sens.items()
}
res["F4"] = {
    "teste": "Robustez classificatória",
    "criterio": "Spearman < 0,85 ou concordância de zonas < 80% nas sensibilidades definidas",
    "sensibilidades": sens,
    "atende_o_criterio": fica_ok,
    "resultado": "passa em todas" if all(fica_ok.values()) else "falha em: " + "; ".join(k for k, v in fica_ok.items() if not v),
    "decisao_prevista_pelo_protocolo": "Publicar zonas como provisórias." if not all(fica_ok.values()) else "—",
}

# ---------------------------------------------------------------- dados externos comuns (UN WPP 2024, variante média)
LIMIAR_F5_PAISES = 3  # "extensas" = o ajuste muda a zona de 3 ou mais países (aprovado em 11/12/2026)
RNG_SEMENTE = 20261211
NB = 2000

_ui = pd.read_csv(RAIZ / "data" / "raw" / "un_indicadores_testes.csv")  # TFR e NRR da ONU (WPP 2024), 2000–2024; scripts/build_un_indicadores_testes.py
_ind = {(r.pais_codigo, int(r.ano)): (r.tfr, r.nrr) for r in _ui.itertuples()}
_up = pd.read_csv(RAIZ / "data" / "raw" / "un_projecao_testes.csv").set_index("pais_codigo")
alvo = np.log(_up.pop_2049 / _up.pop_2024).loc[paises]  # variação da população 2024→2049, UN WPP 2024 variante média
externos = pd.DataFrame({
    "TFR": [_ind[(c, ANO)][0] for c in paises],
    "NRR": [_ind[(c, ANO)][1] for c in paises],
    "OADR": list((_up.pop_65mais_2024 / _up.pop_20_64_2024).loc[paises]),  # população 65+ ÷ população 20–64
    "crescimento_2024_2049": list(alvo)}, index=paises)


def _rho(x, y) -> float:
    return float(pd.Series(x).rank().corr(pd.Series(y).rank()))


def _ic_rho(x, y, rng) -> tuple[float, float]:
    x, y = np.asarray(x, float), np.asarray(y, float)
    bs = []
    for _ in range(NB):
        k = rng.integers(0, len(x), len(x))
        if len(set(x[k])) > 1 and len(set(y[k])) > 1:
            bs.append(_rho(x[k], y[k]))
    return float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


# ---------------------------------------------------------------- F2 validade convergente
# Especificação (escrita antes de rodar, mas no mesmo dia: não é pré-registro externo). Medidas: TFR, NRR e crescimento populacional
# 2024–2049 esperados com sinal positivo em relação ao N*; razão de dependência dos idosos (65+ ÷ 20–64) com sinal negativo. Três
# especificações por medida (30 países; sem os 5 países de maior N*; só os países com perfil NTA), correlação de postos de Spearman,
# IC de 95% por bootstrap (2.000 reamostragens, semente fixa). 'Converge' = sinal esperado e IC sem o zero em pelo menos 2 das 3;
# 'contrário' = sinal oposto com IC sem o zero em pelo menos 2 das 3; senão, indeterminado. F2 falha se alguma medida for 'contrária'
# na maioria das especificações; passa só se todas convergirem. Limite estrutural: o N*_Obs usa nascimentos/óbitos e a razão
# Pop_Base/Pop_Topo, que se sobrepõem às medidas de comparação (a associação é em parte mecânica).
rng = np.random.default_rng(RNG_SEMENTE)
nta_21 = [c for c in paises if c in {"ARG", "AUS", "BRA", "CHL", "CHN", "CRI", "DEU", "FRA", "IDN", "IND", "ITA", "JPN", "KOR", "MEX", "POL",
                                      "RUS", "SWE", "THA", "USA", "ZAF", "NGA", "ETH", "PRY", "VNM"}]
topo5 = set(snap.n_estrela.sort_values(ascending=False).index[:5])
espec = {"30 países": paises, "sem os 5 de maior N*": [c for c in paises if c not in topo5],
         "só países com perfil NTA": [c for c in paises if c in set(paises_nta("C"))]}
sinal_esperado = {"TFR": +1, "NRR": +1, "crescimento_2024_2049": +1, "OADR": -1}
f2 = {}
for med, sg in sinal_esperado.items():
    linhas = {}
    for en, cs in espec.items():
        x, y = snap.loc[cs, "n_estrela"].values, externos.loc[cs, med].values
        r = _rho(x, y)
        lo, hi = _ic_rho(x, y, rng)
        linhas[en] = {"rho": round(r, 3), "ic95": [round(lo, 3), round(hi, 3)], "n": len(cs),
                      "esperado": "converge" if (r * sg > 0 and (lo > 0 or hi < 0)) else ("contrário" if (r * sg < 0 and (lo > 0 or hi < 0)) else "indeterminado")}
    n_conv = sum(v["esperado"] == "converge" for v in linhas.values())
    n_contr = sum(v["esperado"] == "contrário" for v in linhas.values())
    f2[med] = {"sinal_esperado_do_N*": "positivo" if sg > 0 else "negativo", "especificacoes": linhas,
               "veredito": "converge" if n_conv >= 2 else ("contrário" if n_contr >= 2 else "indeterminado")}
ver = [v["veredito"] for v in f2.values()]
res["F2"] = {
    "teste": "Validade convergente",
    "criterio": "sinal instável ou intervalo compatível apenas com efeito contrário na maioria das especificações",
    "alvo_e_benchmarks": "N*_Obs de 2024 × TFR 2024, NRR 2024, razão de dependência dos idosos 2024 e variação da população 2024→2049 (UN WPP 2024, variante média)",
    "por_medida": f2,
    "resultado": "falha" if "contrário" in ver else ("passa" if all(v == "converge" for v in ver) else "parcial: " + "; ".join(f"{m} {v['veredito']}" for m, v in f2.items())),
    "limite": "Especificação e execução no mesmo dia (11/12/2026); associação em parte mecânica (N* e as medidas partilham nascimentos, óbitos e estrutura etária).",
}

# ---------------------------------------------------------------- F5
_zona_cen = {chave: snap[f"n_estrela_{suf}"].map(lambda n: classificar_zona_5(n * n)) for suf, chave in CENARIOS_PQDF.items()}
reducao = {}
for suf, chave in CENARIOS_PQDF.items():
    mudam = int((_zona_cen[chave] != zona_obs).sum())
    reducao[chave] = {
        "paises_que_mudam_de_zona": mudam,
        "extensas_pelo_limiar": mudam >= LIMIAR_F5_PAISES,
        "reducao_mediana_do_N*_%": round(float(((1 - snap[f"n_estrela_{suf}"] / base_obs) * 100).median()), 2),
    }
# Redundância exploratória do ajuste de inércia com a estrutura etária: quanto do ajuste (valor dado por país) é explicado por
# log(Pop_Base/Pop_Topo) do mesmo ano. Sem veredito: o repositório não tem estimador do ajuste, só os valores dados pelo autor.
_com_aj = [c for c in paises if c in AJ]  # CRI e PRY entraram depois e não têm ajustes do autor
_inercia = pd.Series({c: AJ[c]["inercia"] for c in _com_aj})
_estr = np.log(raw.loc[[(c, ANO) for c in _com_aj]].pipe(lambda d: d.pop_base / d.pop_topo)).values
_r_in = _rho(_inercia.values, _estr)
_pearson = float(np.corrcoef(_inercia.values, _estr)[0, 1])
res["F5"] = {
    "teste": "Migração e inércia",
    "criterio": "mudanças extensas de zona (limiar aprovado: 3 ou mais países por ajuste), ou ajuste de inércia redundante com Pop_Base/Pop_Topo",
    "limiar_extensas_paises": LIMIAR_F5_PAISES,
    "por_ajuste_isolado": reducao,
    "inercia_vs_estrutura_etaria": {"spearman": round(_r_in, 3), "r2_linear": round(_pearson ** 2, 3), "n": len(_com_aj),
                                    "leitura": "exploratória, sem veredito: os ajustes são valores dados pelo autor, não estimados; o R² mede quanto da variação "
                                               "entre países desses valores acompanha log(Pop_Base/Pop_Topo)."},
    "resultado": "acionado pela parte de zonas: " + ", ".join(k for k, v in reducao.items() if v["extensas_pelo_limiar"]) +
                 " mudam a zona de 3 ou mais países",
    "decisao_prevista_pelo_protocolo": "Separar cenário; impedir incorporação automática. É o tratamento já adotado: os três ajustes são cenários, e o N* publicado é o N*_Obs.",
}

# ---------------------------------------------------------------- F7 Farol / Fator_Alocativo
# Autor, 29/12/2026: o resultado é o do alvo do AINU (tendência mantida, src/tendencia.py); o alvo da ONU fica ao lado, como referência ao modelo.
# Especificação (mesmo dia): alvo = variação da população 2024→2049. Modelo base: posto(alvo) ~ posto(N*). Modelo ampliado: + posto(FA).
# Direção esperada do coeficiente de FA: positiva (Farol '+' reforça o destino para cima). Estável = IC bootstrap sem o zero e sinal
# positivo em ≥ 95% das exclusões de um país. Ganho preditivo = RMSE de validação cruzada leave-one-out menor que o do modelo base,
# nos mesmos países. F7 falha só se não houver direção estável E nenhum ganho preditivo (critério do protocolo), para cada versão de FA.
ind = _gis.calcular()


def _ols_posto(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    A = np.column_stack([np.ones(len(y)), X])
    return np.linalg.lstsq(A, y, rcond=None)[0]


def _f7(coluna: str, alvo: pd.Series) -> dict:
    d = ind[["n_estrela", coluna]].join(alvo.rename("alvo")).dropna()
    d = d[np.isfinite(d[coluna])]
    if coluna == "fa_liquido":
        d = d[d[coluna] > 0]
    n = len(d)
    r = d.rank()
    X1, X2, y = r[["n_estrela"]].values, r[["n_estrela", coluna]].values, r["alvo"].values
    b = _ols_posto(X2, y)[2]
    bs = []
    for _ in range(NB):
        k = rng.integers(0, n, n)
        if len(set(X2[k, 1])) > 2 and len(set(X2[k, 0])) > 2:
            bs.append(_ols_posto(X2[k], y[k])[2])
    lo, hi = float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
    loo_sinal = np.mean([_ols_posto(np.delete(X2, i, 0), np.delete(y, i))[2] > 0 for i in range(n)])
    e1, e2 = [], []
    for i in range(n):
        keep = np.arange(n) != i
        c1, c2 = _ols_posto(X1[keep], y[keep]), _ols_posto(X2[keep], y[keep])
        e1.append(y[i] - (c1[0] + X1[i] @ c1[1:]))
        e2.append(y[i] - (c2[0] + X2[i] @ c2[1:]))
    rm1, rm2 = float(np.sqrt(np.mean(np.square(e1)))), float(np.sqrt(np.mean(np.square(e2))))
    estavel = b > 0 and lo > 0 and loo_sinal >= 0.95
    ganho = rm2 < rm1
    return {"n": n, "coef_posto": round(float(b), 3), "ic95": [round(lo, 3), round(hi, 3)], "sinal_positivo_em_loo": round(float(loo_sinal), 3),
            "rmse_loo_base": round(rm1, 3), "rmse_loo_ampliado": round(rm2, 3), "direcao_estavel": bool(estavel), "ganho_preditivo": bool(ganho),
            "falha": bool((not estavel) and (not ganho))}


_VERSOES = ("fa_farol", "fa_liquido", "fa_beneficios")  # fa_farol = Farol publicado C(0-25)/C(65+) (19/12/2026); líquido e benefícios = versões de referência


def _alvo_ainu(c: str) -> float:
    pop = projetar_tendencia(c, 2049).pop_total
    return float(np.log(pop[-1] / pop[0]))


_sorteio = rng.bit_generator.state  # os dois alvos usam os mesmos sorteios
f7_onu = {c: _f7(c, alvo) for c in _VERSOES}
rng.bit_generator.state = _sorteio
f7 = {c: _f7(c, pd.Series({p: _alvo_ainu(p) for p in paises})) for c in _VERSOES}
_f_pro, _f_liq = ind["farol"], ind["farol_liquido"]
_ambos = ind[_f_pro.notna() & _f_liq.notna()]
res["F7"] = {
    "teste": "NTAI/Farol",
    "criterio": "coeficiente sem direção estável e sem ganho preditivo em validação",
    "alvo": "variação da população 2024→2049 na tendência mantida do AINU (src/tendencia.py); referência: UN WPP 2024, variante média",
    "por_versao_do_fator_alocativo": f7,
    "referencia_onu_por_versao_do_fator_alocativo": f7_onu,
    "resultado": "falha em todas as versões" if all(v["falha"] for v in f7.values()) else
                 "falha em: " + ", ".join(k for k, v in f7.items() if v["falha"]) + "; não falha em: " + ", ".join(k for k, v in f7.items() if not v["falha"]),
    "leitura_prudente": ("O Farol publicado (fa_farol = C(0-25)/C(65+)) " + ("falha" if f7["fa_farol"]["falha"] else "não falha") +
                         " neste critério: coeficiente " + f"{f7['fa_farol']['coef_posto']:.2f}, IC95% ({f7['fa_farol']['ic95'][0]:.2f} a {f7['fa_farol']['ic95'][1]:.2f}), RMSE {f7['fa_farol']['rmse_loo_base']:.2f} → {f7['fa_farol']['rmse_loo_ampliado']:.2f}. "
                         "O Farol é um indicador interpretativo que não altera o N*; o teste mede se ele acrescenta informação sobre o crescimento populacional, e esse não é o seu papel declarado."),
    "farol_proxy_vs_liquido": {"paises_com_ambos": len(_ambos), "mesmo_farol": int((_ambos.farol == _ambos.farol_liquido).sum()),
                               "proxy_mais_e_liquido_menos": sorted(_ambos.index[(_ambos.farol == "+") & (_ambos.farol_liquido == "-")].tolist())},
    "limite": "Perfis NTA de anos diferentes (de 1997 a 2017) com a população de 2024; n pequeno; o Fator_Alocativo líquido tem denominador próximo de zero em alguns países "
              "(África do Sul, Indonésia): por isso o teste usa postos. O Fator_Alocativo líquido e o de benefícios são versões de referência (transferências públicas), não publicadas como Farol.",
}

# ---------------------------------------------------------------- F8 parcial (EIS; o teste do IES não foi executado)
_eis = ind.dropna(subset=["EIS"])
_comp = pd.DataFrame({"I_HC/C65": _eis.ihc_sobre_c65, "L": _eis.L, "1/(1+λ)": 1 / (1 + _eis["lambda"])})
_corr = _comp.rank().corr().round(3)
_pares = {f"{a} × {b}": float(_corr.loc[a, b]) for i_, a in enumerate(_comp.columns) for b in _comp.columns[i_ + 1:]}
_eis_alvo = externos.loc[_eis.index, "crescimento_2024_2049"]
res["F8"] = {
    "teste": "IES/EIS (parcial: só o EIS)",
    "criterio": "sinais contraditórios persistentes, alta redundância ou ausência de validade discriminante",
    "n_paises_com_EIS": len(_eis),
    "correlacao_de_postos_entre_componentes": _pares,
    "eis_vs_n_estrela_spearman": round(_rho(_eis.EIS, _eis.n_estrela), 3),
    "eis_vs_crescimento_2024_2049_spearman": round(_rho(_eis.EIS, _eis_alvo), 3),
    "distribuicao_por_regime": _eis.regime_EIS.value_counts().to_dict(),
    "resultado": "indeterminado: o teste do IES não foi executado; no EIS, " + ("há" if max(abs(v) for v in _pares.values()) >= 0.8 else "não há") +
                 " redundância forte entre componentes (Spearman em módulo ≥ 0,8) e os regimes do EIS na tese não discriminam os países "
                 f"({_eis.regime_EIS.value_counts().iloc[0]} de {len(_eis)} caem em '{_eis.regime_EIS.value_counts().index[0]}')",
    "limite": "Limiares 0,12 / 0,08 / 0,04 não calibrados para a escala de λ adotada (produtividade industrial relativa); I_HC sem as horas parentais (CHR); NGA sem L.",
}

# ---------------------------------------------------------------- F10 elasticidade do capital humano por criança
# Especificação: razão = gasto médio em educação e saúde por pessoa de 0 a 25 anos ÷ renda média do trabalho de 30 a 49 anos, mesmo ano e mesmo perfil NTA;
# regressão log–log da razão sobre a TFR do ano do perfil (UN). Subconjunto 'baixo' = TFR abaixo de 1,5 em cada um dos 5 anos até o ano do perfil.
f10_linhas = []
for c in paises_nta("IHC"):
    r = capital_humano_por_crianca(c)
    if r is None:
        continue
    t = [_ind[(c, r["ano"] - k)][0] for k in range(5)]
    f10_linhas.append({"pais": c, "ano": r["ano"], "razao": r["razao"], "tfr": t[0], "baixa": bool(all(x < 1.5 for x in t))})
d10 = pd.DataFrame(f10_linhas)


# quantil 97,5% da t de Student por graus de liberdade (sem scipy)
_T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160,
         14: 2.145, 15: 2.131, 16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086, 21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060,
         26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045, 30: 2.042}


def _elast(d: pd.DataFrame) -> dict:
    x, y = np.log(d.tfr.values), np.log(d.razao.values)
    n = len(d)
    b = float(np.cov(x, y, ddof=1)[0, 1] / np.var(x, ddof=1))
    a = y.mean() - b * x.mean()
    se = float(np.sqrt(((y - a - b * x) ** 2).sum() / (n - 2) / ((x - x.mean()) ** 2).sum()))
    tc = _T975.get(n - 2, 1.96)
    return {"n": n, "elasticidade": round(b, 3), "ep": round(se, 3), "ic95": [round(b - tc * se, 3), round(b + tc * se, 3)]}


e_baixo = _elast(d10[d10.baixa])
e_alto = _elast(d10[~d10.baixa])
e_todos = _elast(d10)
lo_b, hi_b = e_baixo["ic95"]
if e_baixo["elasticidade"] <= -0.5 and lo_b <= -0.9 <= hi_b:
    lit = "refutada pela regra literal (elasticidade ≤ −0,5 com IC que inclui −0,9)"
elif e_baixo["elasticidade"] > -0.5 and not (lo_b <= -0.9 <= hi_b):
    lit = "corroborada pela regra literal"
else:
    lit = "indeterminado pela regra literal"
res["F10"] = {
    "teste": "Elasticidade do capital humano por criança em TFR muito baixa",
    "criterio": "limiares do texto: ≤ −0,5 com IC que inclui −0,9 → refutada; > −0,5 com IC que exclui −0,9 → corroborada; demais → indeterminado",
    "todos": e_todos, "tfr_igual_ou_acima_de_1,5": e_alto, "tfr_abaixo_de_1,5_por_5_anos": e_baixo,
    "paises_do_subconjunto_baixo": d10[d10.baixa].pais.tolist(),
    "referencia_lee_mason_2010": -0.9,
    "resultado": lit,
    "leitura_prudente": f"o subconjunto tem {e_baixo['n']} países e o IC95% vai de {str(round(lo_b, 1)).replace('.', ',')} a {str(round(hi_b, 1)).replace('.', ',')}: inclui também valores acima de −0,5 e a variação da TFR dentro do subconjunto é pequena; "
                        "o teste praticamente não tem poder para distinguir as duas leituras.",
    "limite": "Seção transversal de perfis de anos distintos (2004–2018); gasto sem as horas parentais; descritivo, sem causalidade.",
}

# ---------------------------------------------------------------- não executados
res["nao_executados"] = {
    "F3": "Valor incremental: rodado de forma exploratória em 14/11/2026, fora deste script (Seção 9-B do EcoPol); aqui não é reexecutado porque o alvo disponível (projeção da ONU) não é desfecho observado.",
    "F6": "Políticas e conjuntura: exige desenho de efeito causal (diferença-em-diferenças etc.) por política; não há estimativas.",
    "F9": "Replicação externa: precisa de equipe independente; não é executável pelo autor nem por este sistema.",
}

(RAIZ / "docs" / "testes_pqdf_n_estrela.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

def _ic(v):
    return f"[{v[0]:.2f}; {v[1]:.2f}]".replace(".", ",")


md = [f"# Testes F1–F10 do PQDF-N* — execução de {res['data']}", "", f"> {res['aviso']}", "",
      "| Teste | Situação | Resultado |", "|---|---|---|",
      f"| F1 Reprodutibilidade | executado | {res['F1']['resultado']} (dif. entre execuções {maior_dif_pipeline:.1e}; recálculo independente × CSV {maior_dif_csv:.1e}) |",
      f"| F2 Validade convergente | executado | {res['F2']['resultado']} (associação em parte mecânica; ver abaixo) |",
      f"| F4 Robustez classificatória | executado | {res['F4']['resultado']} |",
      f"| F5 Migração e inércia | executado | {res['F5']['resultado']}; inércia × Pop_Base/Pop_Topo: R² {res['F5']['inercia_vs_estrutura_etaria']['r2_linear']:.2f} (exploratório) |",
      f"| F7 NTAI/Farol | executado | {res['F7']['resultado']} |",
      f"| F8 IES/EIS | parcial (só o EIS) | {res['F8']['resultado']} |",
      f"| F10 Elasticidade com TFR muito baixa | executado | {res['F10']['resultado']}; sem poder (n = {e_baixo['n']}) |"]
for k, v in res["nao_executados"].items():
    md.append(f"| {k} | {'fora deste script' if k == 'F3' else 'não executado'} | {v} |")
md += ["", "## F2 — Spearman (IC95% por bootstrap) entre o N*_Obs e cada medida", "",
       "| Medida (sinal esperado) | 30 países | Sem os 5 de maior N* | Só países com perfil NTA | Veredito |", "|---|---|---|---|---|"]
for m, v in f2.items():
    e = v["especificacoes"]
    cel = lambda k: f"{e[k]['rho']:.2f} {_ic(e[k]['ic95'])}".replace(".", ",")  # noqa: E731
    md.append(f"| {m} ({'+' if v['sinal_esperado_do_N*'] == 'positivo' else '−'}) | {cel('30 países')} | {cel('sem os 5 de maior N*')} | {cel('só países com perfil NTA')} | {v['veredito']} |")
md += ["", f"Alvo e benchmarks: {res['F2']['alvo_e_benchmarks']}. {res['F2']['limite']}", "",
       "## F4 — sensibilidades", "", "| Sensibilidade | Spearman | Concordância de zonas | Países que mudam de zona |", "|---|---|---|---|"]
for k, v in sens.items():
    md.append(f"| {k} | {v['spearman']:.3f} | {v['concordancia_de_zonas']*100:.0f}% | {', '.join(v['paises_que_mudam_de_zona']) or '—'} |")
md += ["", f"Decisão prevista pelo protocolo quando F4 falha: {res['F4']['decisao_prevista_pelo_protocolo']}", "",
       "## F5 — cada ajuste isolado (limiar aprovado: 3 ou mais países)", "", "| Ajuste | Países que mudam de zona | 'Extensas' | Redução mediana do N* |", "|---|---|---|---|"]
for k, v in reducao.items():
    md.append(f"| {k} | {v['paises_que_mudam_de_zona']} | {'sim' if v['extensas_pelo_limiar'] else 'não'} | {v['reducao_mediana_do_N*_%']}% |".replace(".", ",", 0))
iv = res["F5"]["inercia_vs_estrutura_etaria"]
md += ["", f"Decisão prevista: {res['F5']['decisao_prevista_pelo_protocolo']}", "",
       f"Inércia × log(Pop_Base/Pop_Topo), {iv['n']} países com ajustes do autor: Spearman {iv['spearman']:.2f}; R² {iv['r2_linear']:.2f}. {iv['leitura']}", "",
       "## F7 — Farol / Fator_Alocativo (alvo: variação da população 2024–2049, postos)", "",
       "Resultado: AINU, tendência mantida. A projeção da ONU (WPP 2024, variante média) aparece como referência.", "",
       "| Versão do Fator_Alocativo | Alvo | n | Coeficiente (posto) | IC95% | Sinal + nas exclusões | RMSE base → ampliado | Direção estável | Ganho | Falha |", "|---|---|---|---|---|---|---|---|---|---|"]
for k, rot, v in [(k, rot, f[k]) for k in _VERSOES for rot, f in (("AINU", f7), ("ONU (referência)", f7_onu))]:
    md.append(f"| {k} | {rot} | {v['n']} | {v['coef_posto']:.2f} | {_ic(v['ic95'])} | {v['sinal_positivo_em_loo']*100:.0f}% | {v['rmse_loo_base']:.2f} → {v['rmse_loo_ampliado']:.2f} | "
              f"{'sim' if v['direcao_estavel'] else 'não'} | {'sim' if v['ganho_preditivo'] else 'não'} | {'sim' if v['falha'] else 'não'} |")
fp = res["F7"]["farol_proxy_vs_liquido"]
md += ["", f"Farol publicado × Farol líquido (referência): {fp['mesmo_farol']} de {fp['paises_com_ambos']} países com o mesmo sinal; '+' no Farol e '−' no líquido: {', '.join(fp['proxy_mais_e_liquido_menos'])}.",
       res["F7"]["leitura_prudente"], res["F7"]["limite"], "",
       "## F8 — EIS (parcial)", "",
       f"{res['F8']['n_paises_com_EIS']} países com EIS. Spearman entre componentes: " + "; ".join(f"{k} {v:.2f}" for k, v in res["F8"]["correlacao_de_postos_entre_componentes"].items()) +
       f". EIS × N*: {res['F8']['eis_vs_n_estrela_spearman']:.2f}; EIS × crescimento 2024–2049: {res['F8']['eis_vs_crescimento_2024_2049_spearman']:.2f}. "
       f"Regimes: {', '.join(f'{k} {v}' for k, v in res['F8']['distribuicao_por_regime'].items())}. {res['F8']['limite']}", "",
       "## F10 — elasticidade do gasto por criança em relação à TFR", "",
       "| Subconjunto | n | Elasticidade | IC95% |", "|---|---|---|---|"]
for nome, e in (("Todos", e_todos), ("TFR ≥ 1,5", e_alto), ("TFR < 1,5 em 5 anos seguidos (" + ", ".join(res["F10"]["paises_do_subconjunto_baixo"]) + ")", e_baixo)):
    md.append(f"| {nome} | {e['n']} | {e['elasticidade']:.2f} | {_ic(e['ic95'])} |")
md += ["", f"Lee & Mason (2010): −0,9. Resultado: {res['F10']['resultado']}. Leitura prudente: {res['F10']['leitura_prudente']} {res['F10']['limite']}", ""]
import re  # noqa: E402

_txt = "\n".join(md)
_txt = re.sub(r"(?<=\d)\.(?=\d)", ",", _txt)        # decimal em português
_txt = re.sub(r"(?<![\w])-(?=\d)", "−", _txt)         # sinal de menos
(RAIZ / "docs" / "testes_pqdf_n_estrela.md").write_text(_txt, encoding="utf-8")
print(_txt)
