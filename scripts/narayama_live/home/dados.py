"""Home do narayama.live: dados, todos do AINU, sem tendência da ONU (ordem do autor, 29/12/2026). Grava dados.json.
N*, zona e data: data/publicado/n_estrela.json. Série 1990-2024: data/processed/n_index_historico.csv. População 1950-2024: série medida.
Tendência (ordem do autor, 29/12/2026: "a tendência de TRF segundo seu movimento dos últimos 25 anos; sua tendência dará a sequência"): a TRF segue a queda medida
desde o seu ponto mais alto entre 1999 e 2024, no mesmo ritmo anual, a mesma regra em todos os países. O Fator_Geracional não entra: só lê a TRF dentro do N*. Teto (autor, 29/12/2026): 36,2 pessoas por hectare de terra arável (Egito, 2023); a população para de crescer ao chegar nele;
quem já está acima fica na população de 2024. RD Congo (autor, 29/12/2026): cai como o Egito caiu, pela série medida do Egito desde o último ano em que ele tinha a fecundidade atual da RD Congo;
depois de 2024 do Egito, a tendência do Egito. O N* segue a tendência da fecundidade. Idades e mortalidade de 2024, sem migração. Volta a 2,1 (autor, 29/12/2026): começa em cada país no ano em que o N* da tendência
cai abaixo de 0,71 e chega a 2,1 filhos em 25 anos; até lá, a tendência.
Uso: python scripts/narayama_live/home/dados.py"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]
sys.path.insert(0, str(RAIZ)); sys.path.insert(0, str(RAIZ / "scripts" / "narayama_live"))
from motor_mantido import n_estrela, rodar  # noqa: E402
from src.config import COMPOSICAO_PERFIL_POR_PAIS, PAISES_REINO_UNIDO, cortes_por_composicao  # noqa: E402
from src.projecao import tfr_historico, tfr_onu  # noqa: E402
from src.registro_n import carregar, historico  # noqa: E402
FIM, LONGE = 2250, 3200; ALT = {}
TETO_HA = 36.2; HA = pd.read_csv(AQUI / "fontes/terra_aravel_2023.csv").set_index("iso").aravel



def ritmo(i):
    """Ano e valor do ponto mais alto da TRF medida de 1999 a 2024 e a razão anual dele até 2024."""
    y = {a: tfr_historico(i, a) for a in range(1999, 2024)}; y[2024] = float(tfr_onu(i)[0]); a = max(y, key=y.get); assert a < 2024, i
    return a, y[a], (y[2024] / y[a]) ** (1 / (2024 - a))


def como_egito(t0, n):
    eg = {a: tfr_historico("EGY", a) for a in range(1950, 2024)}; eg[2024] = float(tfr_onu("EGY")[0])
    a0 = max(a for a, v in eg.items() if v >= t0); q = np.array([eg[a] for a in range(a0, 2025)]) / eg[a0] * t0; r = ritmo("EGY")[2]
    return a0, np.concatenate([q, q[-1] * r ** np.arange(1, n - len(q) + 1)])


def main():
    from gerar_paises import slug
    reg = carregar(); isos = [p["iso"] for p in reg["paises"]]; lim = {**reg["limiares"], "pec": 0.5 ** 0.5}  # a zona PEC é N_Base < 0,5
    w = pd.read_csv(RAIZ / "data/raw/_cache/demographic_indicators.csv.gz", usecols=["ISO3_code", "LocTypeName", "Time", "TPopulation1July"], low_memory=False)
    w = w[w.Time <= 2024]; serie = lambda d: [round(v / 1000, 3) for v in d.sort_values("Time").TPopulation1July]
    mundo = serie(w[w.LocTypeName == "World"]); med = {i: serie(w[w.ISO3_code == i]) for i in isos if i not in PAISES_REINO_UNIDO}
    # Reino Unido: os quatro países têm série anual própria (ONS) a partir de 1971; antes, só o total do Reino Unido, usado na soma dos países
    ru = pd.read_csv(RAIZ / "data/raw/reino_unido/populacao_total_1971_2024.csv").set_index("ano"); med |= {i: [None] * 21 + [round(v / 1e6, 3) for v in ru[i]] for i in PAISES_REINO_UNIDO}
    antes_ru = serie(w[w.ISO3_code == "GBR"])[:21]
    assert len(mundo) == 75 and all(len(v) == 75 for v in med.values())
    hist = historico(); P = {}; k = np.arange(LONGE - 2024 + 1)
    for p in reg["paises"]:
        i = p["iso"]; t0 = float(tfr_onu(i)[0]); fg = t0 / tfr_historico(i, 1999); assert abs(fg - p["fator_geracional"]) < 2e-3, i
        ap, vp, rt = ritmo(i); tt = t0 * rt ** k
        if i == "COD": a0, tt = como_egito(t0, len(k)); print("COD segue o Egito desde", a0, {2024 + j: round(float(tt[j]), 2) for j in (0, 25, 50, 53, 75, 100, 125, 176, 226)}, "<2,1 em", 2024 + int(np.argmax(tt < 2.1)))
        pt, bt, ot = rodar(i, tt); r = n_estrela(i, tt[:FIM - 2023], pt[:FIM - 2023], bt[:FIM - 2023], ot[:FIM - 2023]); r[0] = p["n_estrela"]
        c = next((j for j, v in enumerate(r) if v < lim["pec"]), None); tm = tt.copy()
        if c is not None: tm[c:] = tt[c] + (2.1 - tt[c]) * np.minimum(1, (k[c:] - c) / 25)
        tb = tt.copy()  # opção B (autor, 29/12/2026): a mesma volta a 2,1, em 50 anos
        if c is not None: tb[c:] = tt[c] + (2.1 - tt[c]) * np.minimum(1, (k[c:] - c) / 50)
        sb = rodar(i, tb[:FIM - 2023])[0].sum(1) / 1000; cd, ca = cortes_por_composicao(COMPOSICAO_PERFIL_POR_PAIS[i]); rz = pt[:, :cd + 1].sum(1) / pt[:, ca:].sum(1); ext = next((2024 + j for j, v in enumerate(rz) if v < .1), None)
        # extinção civilizacional (autor, 29/12/2026): total de crianças inferior a 10% dos idosos; idades do N* de cada país (Dependentes e Ascendentes)
        r2 = pt[:, :15].sum(1) / pt[:, 65:].sum(1); ALT[i] = next((2024 + j for j, v in enumerate(r2) if v < .1), None)
        pm, bm, om = rodar(i, tm[:FIM - 2023]); st, sm = pt.sum(1) / 1000, pm.sum(1) / 1000
        nt, nm = n_estrela(i, tt[:FIM - 2023], pt[:FIM - 2023], bt[:FIM - 2023], ot[:FIM - 2023]), n_estrela(i, tm[:FIM - 2023], pm, bm, om)
        assert abs(nt[0] - p["n_estrela"]) < .02 and abs(st[0] / med[i][-1] - 1) < 1e-3; nt[0] = nm[0] = p["n_estrela"]
        teto = max(TETO_HA * HA[i] / 1e6, st[0]); bate = next((2024 + j for j, v in enumerate(st[:FIM - 2023]) if j and v > teto), None); st, sm, sb = np.minimum(st, teto), np.minimum(sm, teto), np.minimum(sb, teto)
        cai = lambda L: next((2024 + j for j, v in enumerate(nt) if v < L), None)
        pop = med[i] + [round(float(v), 4) for v in st[1:FIM - 2023]]; tudo = np.concatenate([[v or 0 for v in med[i]], st[1:]])
        h = hist[hist.codigo == i].sort_values("ano")
        AE = lambda pp, j: round(float(pp[j, ca:].sum() / pp[j, cd + 1:ca].sum()), 4)  # Ascendentes por Estruturador
        ciclo = [[2024 + j, *(x for tf, nn, pp in ((tt, nt, pt), (tm, nm, pm)) for x in (round(float(tf[j]), 4), round(float(nn[j]), 4), AE(pp, j)))] for j in (0, 25, 50, 75)]  # páginas de país: ano, (TRF, N*, A/E) na tendência e na volta a 2,1
        P[i] = {"nome": p["nome"], "slug": slug(p["nome"]), "n": p["n_estrela"], "z": p["zona_sigla"], "tfr": [round(tfr_historico(i, 1999), 2), round(t0, 2), round(float(tt[76]), 2)],
                "alto": [ap, round(vp, 2)], "ritmo": round(100 * (rt - 1), 2), "teto": round(float(teto), 3), "bate": bate, "inicio": None if c is None else 2024 + c, "tfrini": None if c is None else round(float(tt[c]), 2), "hist": [[int(a), float(v)] for a, v in zip(h.ano, h.n_estrela)], "tend": [round(float(v), 4) for v in nt], "meta": [round(float(v), 4) for v in nm],
                "popb": [round(float(v), 4) for v in sb], "ext": ext, "ciclo": ciclo, "ida": [int(cd), int(ca)], "razao": round(float(rz[0]), 3), "popmeta": [round(float(v), 4) for v in sm], "pop": pop, "a140": cai(lim["pea"]), "a090": cai(lim["tensao_acelerada"]), "a071": cai(lim["pec"]),
                "volta": bool(cai(lim["pec"]) and max(nt[cai(lim["pec"]) - 2024:]) >= lim["pec"]), "pico": 1950 + int(tudo.argmax()),
                "fim": next((2024 + j for j, v in enumerate(st) if v < .01 * st[0]), None)}
    s30 = [round(sum(P[i]["pop"][j] or 0 for i in isos) + (antes_ru[j] if j < 21 else 0), 2) for j in range(151)]
    (AQUI / "dados.json").write_text(json.dumps({"atual": reg["atualizado_em"], "lim": lim, "mundo": mundo, "s30": s30, "antes_ru": antes_ru, "paises": P}, ensure_ascii=False), encoding="utf-8")
    for i, q in P.items(): print(i, q["alto"], q["ritmo"], q["tfr"], "2074:", round(q["pop"][124]), end=" | ")
    print("\nextinção:", {i: (q["ext"], q["ida"], q["razao"], "0-14/65+", ALT[i]) for i, q in P.items()})
    print("soma dos países", s30[74], s30[125], s30[150])
    for i, q in P.items(): print(i, q["n"], q["z"], q["tfr"], q["a140"], q["a090"], q["a071"], q["volta"], "pico", q["pico"], "teto", q["teto"], q["bate"], "pop2100", q["pop"][150], "2200", q["pop"][250], "<1%", q["fim"])


if __name__ == "__main__": main()
