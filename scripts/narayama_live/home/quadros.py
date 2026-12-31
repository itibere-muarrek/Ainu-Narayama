"""Imagens fixas dos dois quadros da home (desenho do autor, 29/12/2026): a Tabela Geracional com o Brasil em destaque e o gráfico da população com o miolo
(todos os países) ampliado. SVG pronto na página, sem depender de script. Mesmos dados e cores da página do gráfico (dados.js)."""
import re


def mini(tabela, br):
    """Miniatura do mapa da Tabela (sem as legendas) e o quadrado do Brasil aberto, com os textos da própria tabela."""
    svg = re.search(r'<svg class="g" viewBox.*?</svg>', tabela, re.S)[0]; y = int(re.search(r'data-cel="BRA" data-x="\d+" data-y="(\d+)"', svg)[1])
    cel = re.sub(r' tabindex="0" role="button"| aria-label="[^"]*"| data-(?:cel|x|y)="[^"]*"|<title>.*?</title>', "", svg[svg.index("<g aria-disabled"):])
    return (f'<svg class="g" viewBox="0 172 1106 838" aria-hidden="true">{re.search(r"<rect [^>]*?/>", svg)[0]}{cel}<span id="jp" style="left:3%;top:{(y-172)/838*100:.1f}%;background:{br[5]}">'
            f"<b>{br[0]}</b>{br[6]}<strong>{br[1]}</strong>{br[3]}<br>{br[4]}</span>")


def explicacao(s_all, nota1):
    """Frases já publicadas na página do gráfico: s_all sem o convite ao toque; nota1 até antes da exceção da RD do Congo."""
    fr = lambda s: re.findall(r".+?(?:。|\.(?=\s|$))\s*", s); a, b = fr(s_all), fr(nota1); n = next(i for i, x in enumerate(b) if re.search("Congo|Kongo|刚果|コンゴ|콩고", x))
    assert len(a) == 3 and n in (2, 3), (len(a), n); return "".join(a[:2]).strip(), "".join(b[:n]).strip()


def grafico(g, qual, l):
    js, P, COR, v = g["js"], g["js"]["paises"], g["js"]["cor"], g["v"]; m = 66 if l in ("fi", "es", "it") else 54
    if qual == "fundo": W, H, a0, a1, mx, passo, w, R, T, B, anos = 553, 450, 1800, 2250, 9500, 2000, 1.6, 10, 14, 30, (1800, 1900, 2024, 2150, 2250)
    else: W, H, a0, a1, mx, passo, w, R, T, B, anos = 400, 250, 1950, 2150, 1700, 500, 3, 14, 14, 28, (1950, 2024, 2100, 2150)
    zona = lambda x: "PEC" if x < js["lim"]["pec"] else "TA" if x < .9 else "PEA" if x < 1.4 else "TP" if x < 2 else "PEEC"
    z_ano = lambda p, a: None if a < p["hist"][0][0] else zona(p["tend"][a - 2024]) if a >= 2024 else zona([x for h, x in p["hist"] if h <= a][-1])
    X = lambda a: m + (a - a0) / (a1 - a0) * (W - m - R); Y = lambda q: H - B - q / mx * (H - T - B)
    pt = 5 if qual == "fundo" else 2  # um ponto a cada 5 ou 2 anos: mesmo traço, página leve
    casas = lambda x: 0 if x == int(x) else 1
    eixo = lambda q: "0" if not q else f"{v(q/100, casas(q/100))}{g['u'][0]}" if g["e"] is None else f"{v(q/1000, casas(q/1000))}{g['e'][0]}" if q >= 1000 else f"{q}{g['e'][1]}"
    cam = lambda f, c, d: "M" + "L".join(f"{X(a):.1f} {Y(f[a-1800]):.1f}" for a in range(c, d + 1) if (a in (c, d) or a % pt == 0) and f[a-1800] is not None); lin = lambda d, c, e: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{e}" stroke-linejoin="round"/>'
    s = f'<svg class="g {"tudo" if qual == "fundo" else "miolo"}" viewBox="0 0 {W} {H}" ' + ('aria-hidden="true"' if qual == "fundo" else f'role="img" aria-label="{g["titulo"]}"') + f'><rect width="{W}" height="{H}" fill="#fff"/><rect x="{X(2024):.1f}" y="{T}" width="{X(a1)-X(2024):.1f}" height="{H-B-T}" fill="#F1F5F9"/>'
    for q in range(0, mx + 1, passo): s += f'<line x1="{m}" x2="{W-R}" y1="{Y(q):.1f}" y2="{Y(q):.1f}" stroke="#D8E4EE"/><text x="{m-6}" y="{Y(q)+4:.1f}" text-anchor="end">{eixo(q)}</text>'
    for a in anos: s += f'<text class="{"fo" if a == 2024 else ""}" x="{X(a):.1f}" y="{H-B+18}" text-anchor="{"start" if a == a0 else "end" if a == a1 else "middle"}">{a}</text>'
    s += f'<line x1="{X(2024):.1f}" x2="{X(2024):.1f}" y1="{T}" y2="{H-B}" stroke="#0D1B2A"/>'
    for i in sorted(P, key=lambda i: -P[i]["milhoes"]):
        p = P[i]; s += lin(cam(p["pop"], a0, a1), "#4A5A69", w + 1.5); a = max(a0, 1800 + next(j for j, q in enumerate(p["pop"]) if q is not None))
        while a < a1:
            z = z_ano(p, a); e = a + 1
            while e < a1 and z_ano(p, e) == z: e += 1
            s += lin(cam(p["pop"], a, e), COR[z] if z else "#C3CED9", w); a = e
    if qual == "fundo":
        for k, c, t in (("mundo", "#0D1B2A", "plan"), ("s30", "#1B6CA8", "s30")): s += lin(cam(js[k], a0, a1), c, 3) + f'<text class="fo" style="fill:{c}" x="{X(1960):.1f}" y="{Y(js[k][160])-9:.1f}" text-anchor="end">{g["t"][t]}</text>'
    else:
        for i, a, an, dy in (("IND", 2064, "start", -6), ("CHN", 1988, "end", -8), ("NGA", 2098, "start", -8)): s += f'<text class="fo" x="{X(a):.1f}" y="{Y(P[i]["pop"][a-1800])+dy:.1f}" text-anchor="{an}">{g["nomes"][i]}</text>'
    return s + "</svg>"
