"""
Inglaterra, Escócia, País de Gales e Irlanda do Norte (ordem do autor, 31/12/2026): entradas e N* dos quatro, nas mesmas regras dos demais países.
Lê data/raw/reino_unido/ (fontes em LEIA.txt) e a terra cultivável; grava em data/processed/:
  projecao_inputs_reino_unido.npz      entradas de 2024 no formato de projecao_inputs.npz (src/projecao._insumos junta os dois)
  n_index_reino_unido_2024.csv         N* de 2024 dos quatro, mesmas colunas de n_index_2024.csv
  n_index_historico_reino_unido.csv    N* de 2010, 2015, 2020 e 2024 (a TRF por país começa em 1982 e o Fator_Geracional pede a de 25 anos antes)
  reino_unido_conjunto.json            N* e população do conjunto, para a nota *
O conjunto de 30 países da ONU (n_index_2024.csv, com GBR) não muda: segue em uso no IVAT e no NTA.
População 90+ repartida até 100+ pela tábua de vida; mortalidade por idade da tábua, com o nível ajustado às mortes registradas em 2024.
Uso: python scripts/build_reino_unido.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from src.config import COMPOSICAO_PERFIL_POR_PAIS, DATA_PROCESSED_DIR, DATA_RAW_DIR, PAISES_REINO_UNIDO, cortes_por_composicao  # noqa: E402
from src.indices import classificar_zona_5  # noqa: E402

B = DATA_RAW_DIR / "reino_unido"
ISOS = list(PAISES_REINO_UNIDO)


def populacao(pop, tab, iso):
    p, m = np.zeros((2, 101)), np.zeros((2, 101))
    for s, sx in enumerate("MF"):
        q = pop.loc[(iso, 2024, sx)].to_numpy(float); t = tab.loc[(iso, sx)]; l = t.lx.to_numpy(float)
        m[s] = t.mx; m[s, 100] = 1 / t.ex[100]                    # 100 ou mais: grupo aberto
        L = np.append((l[90:100] + l[91:101]) / 2, l[100] / m[s, 100]); p[s, :90] = q[:90]; p[s, 90:] = q[90] * L / L.sum()
    return p / 1000, m


def main():
    pop = pd.read_csv(B / "populacao_idade.csv").set_index(["iso", "ano", "sexo", "idade"]).pessoas
    tab = pd.read_csv(B / "tabua_vida_2023_2025.csv").set_index(["iso", "sexo", "idade"])
    mae = pd.read_csv(B / "nascimentos_idade_mae_2024.csv").set_index("iso"); tfr = pd.read_csv(B / "tfr_1982_2024.csv").set_index("ano")
    v = pd.read_csv(B / "nascimentos_obitos.csv").set_index(["iso", "ano"]); base = np.load(DATA_PROCESSED_DIR / "projecao_inputs.npz")
    n, a0, gr = len(base["anos"]), int(base["anos_indicadores"][0]), base["grupos_fecundidade"]; z = {}
    for i in ISOS:
        p, m = populacao(pop, tab, i); m = m * (v.obitos[i, 2024] / 1000 / (p * m).sum()); q = np.zeros(len(gr))
        for j, x in enumerate(mae.loc[i], 1): q[j] = x / p[1, gr[j]:gr[j] + 5].sum()
        q *= tfr[i][2024] / (5 * q.sum() / 1000); t = np.full(152, np.nan); t[2024 - a0:] = tfr[i][2024]
        for a in tfr.index: t[a - a0] = tfr[i][a]
        b = np.full(152, v.nascimentos[i, 2024] / 1000); b[2025 - a0] = v.nascimentos[i, 2023] / 1000   # idade 0 de 2024 ÷ média dos nascimentos de 2023 e 2024
        z |= {f"{i}_pop": np.repeat(p[:, :, None], n, 2), f"{i}_m": np.repeat(m[:, :, None], n, 2), f"{i}_asfr": np.repeat(q[:, None], n, 1), f"{i}_tfr_ind": t, f"{i}_births_ind": b}
    np.savez_compressed(DATA_PROCESSED_DIR / "projecao_inputs_reino_unido.npz", **z)

    d, topo = cortes_por_composicao(COMPOSICAO_PERFIL_POR_PAIS[ISOS[0]]); assert all(cortes_por_composicao(COMPOSICAO_PERFIL_POR_PAIS[i]) == (d, topo) for i in ISOS)

    def nstar(isos, a, col):
        g = pop[pop.index.get_level_values("iso").isin(isos) & (pop.index.get_level_values("ano") == a)]; id_ = g.index.get_level_values("idade")
        ng = g[id_ <= d].sum() / g[id_ >= topo].sum() * sum(v.nascimentos[i, a] for i in isos) / sum(v.obitos[i, a] for i in isos); f = tfr[col][a] / tfr[col][a - 25]
        return ng, f, ng * f, (ng * f) ** .5, g.sum() / 1e6

    L, H = [], []
    for i in ISOS:
        ng, f, nb, ns, mi = nstar([i], 2024, i)
        L.append({"codigo": i, "n_base": round(nb, 4), "n_estrela": round(ns, 4), "ngii_obs": round(ng, 4), "fator_geracional": round(f, 4), "status": classificar_zona_5(nb), "populacao": round(mi, 3)})
        for a in (2010, 2015, 2020, 2024): _, _, nb, ns, _ = nstar([i], a, i); H.append({"codigo": i, "ano": a, "n_base": round(nb, 4), "n_estrela": round(ns, 4)})
    cab = pd.read_csv(DATA_PROCESSED_DIR / "n_index_2024.csv", nrows=0).columns
    pd.DataFrame(L).reindex(columns=cab).to_csv(DATA_PROCESSED_DIR / "n_index_reino_unido_2024.csv", index=False)
    pd.DataFrame(H).to_csv(DATA_PROCESSED_DIR / "n_index_historico_reino_unido.csv", index=False)
    ng, f, nb, ns, mi = nstar(ISOS, 2024, "UK")
    (DATA_PROCESSED_DIR / "reino_unido_conjunto.json").write_text(json.dumps({"ano": 2024, "n_estrela": round(ns, 4), "ngii_obs": round(ng, 4), "fator_geracional": round(f, 4), "populacao_milhoes": round(mi, 3), "farol": "n", "farol_ano": 2012}) + "\n", encoding="utf-8")
    print(pd.DataFrame(L).to_string()); print("conjunto", round(ns, 4), round(mi, 3))


if __name__ == "__main__":
    main()
