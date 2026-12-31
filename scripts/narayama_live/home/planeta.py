"""O planeta pelo mesmo cálculo do AINU usado em cada país (motor_mantido.rodar), com os dados medidos do mundo. Grava planeta.json."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]; C = RAIZ / "data/raw/_cache"
sys.path.insert(0, str(RAIZ))
from src.config import PAISES_REINO_UNIDO  # noqa: E402
FIM = 2250


def ler(a):
    nome, cols = a; out = []
    for c in pd.read_csv(C / nome, usecols=["LocID", "LocTypeName", "ISO3_code", "Variant", "Time", *cols], chunksize=400_000, low_memory=False):
        c = c[(c.Variant == "Medium") & c.LocTypeName.isin(["World", "Country/Area"]) & c.Time.isin([1999, 2024, 2025])]
        if len(c): out.append(c)
    d = pd.concat(out); d["k"] = d.ISO3_code.where(d.LocTypeName != "World", "WLD"); return nome, d


def passo(P, m, asfr, gr, cal, g, fh, tfr):
    S = np.empty_like(P); S[:, :100] = np.exp(-.5 * (m[:, :100] + m[:, 1:])); S[:, 100] = np.exp(-m[:, 100]); S[:, 0] = np.exp(-.25 * m[:, 0])
    b = lambda x, F: cal * x * sum(asfr[j] * F[a:a + 5].sum() for j, a in enumerate(gr)) / 1000
    tot = [P.sum()]; B = b(tfr[0] / tfr[0], P[1])
    for t in range(1, len(tfr)):
        N = np.zeros_like(P); N[:, 1:100] = P[:, :99] * S[:, :99]; N[:, 100] = P[:, 99] * S[:, 99] + P[:, 100] * S[:, 100]
        Bn = b(tfr[t] / tfr[0], N[1]); x = g * .5 * (B + Bn); N[0, 0], N[1, 0] = x * fh, x * (1 - fh); P, B = N, Bn; tot.append(P.sum())
    return np.array(tot) / 1000


def main():
    pk = C / "mundo_2024.pkl"
    if not pk.exists():
        with ProcessPoolExecutor(4) as ex:
            pd.to_pickle(dict(ex.map(ler, [("proj.csv.gz", ["AgeGrpStart", "PopMale", "PopFemale"]), ("deaths_proj.csv.gz", ["AgeGrpStart", "DeathMale", "DeathFemale"]),
                                           ("fertility_age5.csv.gz", ["AgeGrpStart", "ASFR"]), ("demographic_indicators.csv.gz", ["TFR", "Births", "TPopulation1July"])])), pk)
    d = pd.read_pickle(pk); pop, ob, fe, ind = (d[n] for n in ("proj.csv.gz", "deaths_proj.csv.gz", "fertility_age5.csv.gz", "demographic_indicators.csv.gz"))
    G = {n: dict(tuple(x.groupby("k"))) for n, x in (("p", pop), ("o", ob), ("f", fe), ("i", ind))}; res = {}; tf = {}
    z = pd.read_csv(C / "demographic_indicators.csv.gz", usecols=["LocTypeName", "ISO3_code", "Variant", "Time", "TFR"], low_memory=False)
    z = z[(z.Variant == "Medium") & z.Time.between(1999, 2024) & z.LocTypeName.isin(["World", "Country/Area"])]; serie = {k: x.set_index("Time").TFR for k, x in z.groupby(z.ISO3_code.where(z.LocTypeName != "World", "WLD"))}
    for k in ["WLD", *(i for i in json.loads((AQUI / "dados.json").read_text(encoding="utf-8"))["paises"] if i not in PAISES_REINO_UNIDO)]:
        p, o, f, i = (G[n][k] for n in "pofi"); i = i.set_index("Time")
        p24, p25 = (p[p.Time == a].sort_values("AgeGrpStart")[["PopMale", "PopFemale"]].to_numpy().T for a in (2024, 2025))
        q = o[o.Time == 2024].sort_values("AgeGrpStart")[["DeathMale", "DeathFemale"]].to_numpy().T; f = f[f.Time == 2024].sort_values("AgeGrpStart")
        assert p24.shape == q.shape == (2, 101), k
        m = np.where(p24 > 0, q / np.where(p24 > 0, p24, 1), 0); asfr, gr = f.ASFR.to_numpy(), f.AgeGrpStart.to_numpy(int)
        mod = sum(asfr[j] * p24[1][a:a + 5].sum() for j, a in enumerate(gr)) / 1000
        y = serie[k]; a = int(y.idxmax()); t0 = y[2024]; assert abs(t0 - i.TFR[2024]) < 1e-9 and a < 2024, k; tfr = t0 * (t0 / y[a]) ** (np.arange(FIM - 2023) / (2024 - a)); tf[k] = (a, y[a], t0)  # a mesma regra de dados.py, ritmo()
        res[k] = passo(p24, m, asfr, gr, i.Births[2024] / mod if mod else 1, p25[:, 0].sum() / (.5 * (i.Births[2024] + i.Births[2025])), p24[0, 0] / p24[:, 0].sum(), tfr)
    ref = json.loads((AQUI / "dados.json").read_text(encoding="utf-8"))["paises"]
    for k, x in ((k, x) for k, x in ref.items() if k != "COD" and k not in PAISES_REINO_UNIDO):  # os países da ONU têm de dar o mesmo que motor_mantido
        assert np.allclose(np.minimum(res[k][1:], x["teto"]), x["pop"][75:], rtol=2e-3, atol=2e-4), k
    (AQUI / "planeta.json").write_text(json.dumps({"planeta": [round(float(v), 3) for v in res["WLD"]]}), encoding="utf-8")
    print("mundo, ponto mais alto e 2024:", tf["WLD"]); print({a: round(float(res["WLD"][a - 2024])) for a in (2024, 2050, 2100, 2150, 2200, 2250)})


if __name__ == "__main__": main()
