"""Tabela Geracional de Narayama como na Figura 5 do relatório de 29/12/2026, com os quadrados perto de onde o país fica no mapa-múndi (ordens do
autor, 29/12/2026): cor = zona, tamanho = população. Posições: WORLD_TILES, do mapa publicado; só se afasta o necessário para não se cobrirem.
Dados: N* e população do registro único do AINU; 2074, tendência e volta a 2,1 pela regra do autor (dados.json, as mesmas
da home; ordens de 29/12/2026). Ao passar o mouse ou clicar,
o quadrado abre com os dados completos das colunas da tese."""
import html, json, math, sys
from pathlib import Path
import numpy as np
RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from gerar_tabela_geracional import SERIES_1, SERIES_2, WORLD_TILES  # noqa: E402
from src.config import CODIGO_DDI_POR_PAIS  # noqa: E402
W, H = 1106, 1010
FAIXAS = [("PEC", "N* < 0,71"), ("TA", "0,71 ≤ N* < 0,90"), ("PEA", "0,90 ≤ N* < 1,40"), ("TP", "1,40 ≤ N* < 2,00"), ("PEEC", "N* ≥ 2,00")]
ILHAS = "JAM DOM CUB TTO BHS BRB ATG LCA VCT GRD KNA".split(); MICRO = "AND LIE SMR VAT MCO LUX MLT CYP BRN ISL".split()  # as duas fileiras da figura


TOPO, CZ = 172, 31  # faixa das legendas; lado do quadrado cinza (país sem N*)
ILHAS += [k for k in SERIES_2 if k not in ILHAS + MICRO]; MICRO += [k for k in SERIES_1 if k not in ILHAS + MICRO]  # todos os do mapa publicado


def posicoes(P):
    """Todos os países do mapa publicado: os 33 com N* e os demais em cinza. Ilhas e Microestados ficam nas fileiras."""
    al = {i: (W * (c - .5) / 26, TOPO + (H - TOPO) * (l - .5) / 12) for i, l, c in WORLD_TILES if i in P or i not in ILHAS + MICRO}; ks = sorted(al); assert set(P) <= set(ks)
    A = np.array([al[k] for k in ks]); s = np.array([43 + 2.3 * math.sqrt(P[k]["populacao_milhoes"]) if k in P else CZ for k in ks]); p = A.copy(); m = s ** 2
    M = (s[:, None] + s[None]) / 2 + 3; peso = m[None] / (m[:, None] + m[None]); dA = A[:, None] - A[None]
    for t in range(9000):
        if t < 7000: p += .02 * (A - p)
        d = p[:, None] - p[None]; o = M - np.abs(d[..., 0]), M - np.abs(d[..., 1]); toca = (o[0] > 0) & (o[1] > 0); np.fill_diagonal(toca, False)
        if t >= 7000 and not (toca & (np.minimum(*o) > .3)).any(): break
        for e in (0, 1):
            usa = toca & ((o[0] < o[1]) if e == 0 else (o[0] >= o[1])); sg = np.where(np.abs(dA[..., e]) > 1, np.sign(dA[..., e]), np.sign(d[..., e]))
            p[:, e] += (usa * sg * o[e] * peso * .45).sum(1)
        p[:, 0] = np.clip(p[:, 0], s / 2 + 4, W - s / 2 - 4); p[:, 1] = np.clip(p[:, 1], TOPO + s / 2 + 2, H - s / 2 - 4)
    d = np.abs(p[:, None] - p[None]).max(2) - (s[:, None] + s[None]) / 2; np.fill_diagonal(d, 9); assert d.min() > 1, (d.min(), ks[int(d.min(1).argmin())])
    dist = np.hypot(*(p - A).T); print(len(ks), "no mapa;", t, "passos; mais afastados (px):", {ks[q]: round(float(dist[q])) for q in np.argsort(-dist)[:12]})
    return {k: (float(p[q, 0]), float(p[q, 1]), float(s[q])) for q, k in enumerate(ks)}


def montar(paises, COR, pos, L):
    """L: textos do idioma (montar_home.py): tab, zn, nomes, v (número), mi (sufixo), sd, atual, tg, nota (*)."""
    v, T, mi = L["v"], L["tab"], L["mi"]; ZONAS = [(s, L["zn"][s], f if v(.5) == "0,50" else f.replace(",", ".")) for s, f in FAIXAS]
    casa = json.loads((Path(__file__).parent / "dados.json").read_text(encoding="utf-8"))["paises"]; P = {p["iso"]: p for p in paises}; assert len(P) == 33
    leg, ler = (10, 10, 400, 160), (412, 10, 668, 160)
    tx = lambda t, a, b, z, w=700: f'<text class="cc" text-anchor="middle" x="{a:.1f}" y="{b:.1f}" style="font-size:{z:.1f}px;font-weight:{w}">{t}</text>'
    cel = lambda i, n, m, a, b, s: tx(i, a, b - .17 * s, .235 * s) + tx(n, a, b + .1 * s, .235 * s) + tx(m, a, b + .32 * s, .165 * s, 600)
    g = f'<rect width="{W}" height="{H}" rx="10" fill="#E3E7EC"/>'
    g += f'<rect x="{leg[0]}" y="{leg[1]}" width="{leg[2]-leg[0]}" height="{leg[3]-leg[1]}" rx="9" fill="#fff" stroke="#B8C4D0"/><text class="fo" x="{leg[0]+12}" y="{leg[1]+24}" style="font-size:15px">{T["zonas"]}</text>'
    for j, (s, nome, f) in enumerate(ZONAS):
        q = leg[1] + 48 + 23 * j; g += f'<rect x="{leg[0]+12}" y="{q-12}" width="24" height="16" rx="3" fill="{COR[s]}"/><text class="fo" x="{leg[0]+46}" y="{q}">{s}</text><text class="zl" x="{leg[0]+86}" y="{q}">{nome}</text><text x="{leg[2]-10}" y="{q}" text-anchor="end">{f}</text>'
    b = P["BRA"]; q = ler[0] + 12; g += f'<rect x="{ler[0]}" y="{ler[1]}" width="{ler[2]-ler[0]}" height="{ler[3]-ler[1]}" rx="9" fill="#fff" stroke="#B8C4D0"/><text class="fo" x="{q}" y="{ler[1]+22}" style="font-size:15px">{T["ler"]}</text><rect x="{q}" y="{ler[1]+32}" width="66" height="66" rx="7" fill="{COR[b["zona_sigla"]]}"/>{cel("BRA", v(b["n_estrela"]), f"{b["populacao_milhoes"]:.0f} {mi}", q+33, ler[1]+65, 66)}'
    for j, t in enumerate(T["ler5"]): g += f'<text x="{q+78}" y="{ler[1]+42+14*j}">{t}</text>'
    D = {}
    q = ler[2] + 12; g += f'<rect x="{q}" y="10" width="{W-q-10}" height="54" rx="9" fill="#fff" stroke="#B8C4D0"/><rect class="cz" x="{q+12}" y="22" width="30" height="30" rx="5"/><text x="{q+54}" y="42">{T["sem_n"]}</text>'
    for i, (a, y, s) in pos.items():
        if i not in P: g += f'<g aria-disabled="true"><title>{i} — {T["sd"]}</title><rect class="cz" x="{a-s/2:.1f}" y="{y-s/2:.1f}" width="{s}" height="{s}" rx="5"/><text class="czt" x="{a:.1f}" y="{y+3.6:.1f}" text-anchor="middle">{i}</text></g>'; continue
        p, q = P[i], casa[i]; far = p["farol"] if isinstance(p["farol"], str) else L["sd"]
        D[i] = [f'{L["nomes"][i]} ({CODIGO_DDI_POR_PAIS[i]})', v(p["n_estrela"]), far, f'{L["atual"]}: {p["populacao_milhoes"]:.0f}{mi}', f'2074: {q["pop"][2074 - 1950]:.0f}{mi} → {q["popmeta"][2074 - 2024]:.0f}{mi}', COR[p["zona_sigla"]], next(z[1] for z in ZONAS if z[0] == p["zona_sigla"])]
        g += f'<g class="ce" tabindex="0" role="button" data-cel="{i}" data-x="{a:.0f}" data-y="{y:.0f}" aria-label="{html.escape(", ".join(D[i][:5]))}"><rect x="{a-s/2:.1f}" y="{y-s/2:.1f}" width="{s:.1f}" height="{s:.1f}" rx="7" fill="{COR[p["zona_sigla"]]}"/>{cel(i, v(p["n_estrela"]), f"{p["populacao_milhoes"]:.0f} {mi}", a, y, s)}</g>'
    fila = lambda t, cor, L_: f'<div class="fil"><b style="background:{cor}">{t}</b><div>{"".join(f"""<span title="{k} — {T["sd"]}">{k}</span>""" for k in L_)}</div></div>'
    return (f'<div class="celw" id="celw"><div class="cels"><svg class="g" viewBox="0 0 {W} {H}" style="width:{W}px;height:{H}px" role="group" aria-label="{L["tg"]}">{g}</svg><div id="aberto" hidden></div></div></div>'
            + fila(T["ilhas"], "#3B7F80", ILHAS) + fila(T["micro"], "#22404F", MICRO) + f'<p class="nota">{T["fnota"]}</p><p class="nota">{L["nota"]}</p>'), D
