"""Tendência mantida, sem projeção da ONU: população por idade, mortalidade e padrão de fecundidade por idade de 2024, sem migração.
Mesmo passo anual de src/projecao.projetar, com as entradas de 2024 fixas e horizonte livre. A TFR vem do cenário:
  mantida    = TFR de 2024 em todos os anos (o cenário "hoje" de src/pressao_geracional.py);
  a tendência em uso está em dados.py, função ritmo(); "progressao", abaixo, ficou só para comparação antiga."""
import sys
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from src.config import COMPOSICAO_PERFIL_POR_PAIS, cortes_por_composicao  # noqa: E402
from src.projecao import _fator_sobrevivencia, _insumos, calibracao, projetar, tfr_historico, tfr_onu  # noqa: E402


def tfr_cenario(iso, cenario, fim):
    k = np.arange(fim - 2024 + 1); t0 = float(tfr_onu(iso)[0])
    return np.full(len(k), t0) if cenario == "mantida" else t0 * (t0 / tfr_historico(iso, 1999)) ** (k / 25)


def rodar(iso, tfr, congela=True, ate=None):
    """congela=False usa as entradas ano a ano (até 2100): só para conferir com projetar(..., 'zero')."""
    ins = _insumos(); T = len(tfr); P0, m = ins[f"{iso}_pop"], ins[f"{iso}_m"]; ix = (lambda t: 0) if congela else (lambda t: t)
    mm = m[:, :, [0, 0]] if congela else m; S = _fator_sobrevivencia(mm)
    asfr, gr, cal = ins[f"{iso}_asfr"], ins["grupos_fecundidade"], calibracao(iso); base = tfr_onu(iso)
    i0 = 2024 - int(ins["anos_indicadores"][0]); b = ins[f"{iso}_births_ind"][i0:i0 + P0.shape[2]]; p0 = P0[:, 0].sum(0)
    fh, g = P0[0, 0] / p0, p0[1:] / (.5 * (b[:-1] + b[1:]))
    nasc = lambda t, F: float(cal[ix(t)] * sum(asfr[j, ix(t)] * tfr[t] / base[ix(t)] / 1000 * F[a:a + 5].sum() for j, a in enumerate(gr)))
    P = P0[:, :, 0].copy(); pop = [P]; B = [nasc(0, P[1])]; O = [(P * m[:, :, 0]).sum()]
    for t in range(T - 1):
        s = S[:, :, ix(t)]; N = np.zeros_like(P); N[:, 1:100] = P[:, :99] * s[:, :99]; N[:, 100] = P[:, 99] * s[:, 99] + P[:, 100] * s[:, 100]
        B.append(nasc(t + 1, N[1])); x = g[ix(t)] * .5 * (B[-2] + B[-1]); h = fh[ix(t + 1)] if not congela else fh[0]
        N[0, 0], N[1, 0] = x * h, x * (1 - h); P = N; pop.append(P); O.append((P * m[:, :, ix(t + 1)]).sum())
    return np.array(pop).sum(1), np.array(B), np.array(O)  # pop [ano, idade] em milhares


def n_estrela(iso, tfr, pop, B, O):
    d, a = cortes_por_composicao(COMPOSICAO_PERFIL_POR_PAIS[iso])
    ant = np.array([tfr[k - 25] if k >= 25 else tfr_historico(iso, 1999 + k) for k in range(len(tfr))])
    return np.sqrt(pop[:, :d + 1].sum(1) / pop[:, a:].sum(1) * B / O * tfr / ant)


if __name__ == "__main__":
    import json
    P = json.loads((Path(__file__).parent / "dados.json").read_text(encoding="utf-8"))["paises"]
    for iso in ("BRA", "KOR", "NGA"):  # confere o passo com o motor do AINU
        r = projetar(iso, np.full(77, 1.5), "zero"); q = rodar(iso, np.full(77, 1.5), congela=False)[0].sum(1); assert np.allclose(q, r.pop_total, rtol=1e-9), iso
    print("passo anual igual ao de projetar(): ok")
    print("ISO  TFR99 TFR24 fator | TFR ONU 2100 | MANTIDA: pop2024 2100 2200 2250 |  N* 2074 2100 | <1% da pop | PROGR: TFR2100 pop 2100 2200 2250 N*2074 | <1% | ult.nasc<1%")
    for iso, p in P.items():
        L = [f"{iso} {tfr_historico(iso,1999):5.2f} {tfr_onu(iso)[0]:5.2f} {tfr_onu(iso)[0]/tfr_historico(iso,1999):5.2f} | {tfr_onu(iso)[-1]:.2f}"]
        for c in ("mantida", "progressao"):
            t = tfr_cenario(iso, c, 2600); pop, B, O = rodar(iso, t); s = pop.sum(1) / 1000; n = n_estrela(iso, t, pop, B, O)
            assert abs(n[0] - p["n"]) < .02, (iso, n[0], p["n"])
            f = lambda v: next((2024 + k for k, x in enumerate(v) if x < .01 * v[0]), "-")
            L.append(f"{t[76]:.2f} {s[0]:8.1f} {s[76]:8.1f} {s[176]:8.2f} {s[226]:8.2f} N {n[50]:.2f} {n[76]:.2f} pop<1% {f(s)} nasc<1% {f(B)}")
        print(" | ".join(L))
