"""Página interna da circularidade (desenho do autor, 20/12/2026). Texto: Circularidade_Energias_Naturais_191226_v1.4 do autor, trechos literais.
Estilo da página /framework/; desenho do ciclo lido de montar_home.py."""
import os, re
from pathlib import Path
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]; FONTE = RAIZ / 'site_ainu'; SAIDA = Path(os.environ['SITE_AINU_BUILD'])  # pasta temporária do montar_site.py
def gravar(p, txt, encoding='utf-8'):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding=encoding)
css = re.search(r'<style>(.*?)</style>', (FONTE / 'framework_pt.html').read_text(encoding='utf-8'), re.S).group(1)
ciclo = re.search(r"SVG_C = '''(.*?)'''", (AQUI / 'montar_home.py').read_text(encoding='utf-8'), re.S).group(1)
dados = [('Brasil', 12.2, 17.7, 27.1), ('Costa Rica', 96.3, 96.8, 49.6), ('Itália', 91.9, 92.4, 202.0), ('Japão', 57.0, 87.6, 117.2), ('Coreia do Sul', 109.8, 147.3, 196.5)]
tab = ''.join(f'<tr><td>{p}</td>' + ''.join(f'<td class="num">{v:.0f}</td>' for v in vs) + '</tr>' for p, *vs in dados)
cx = lambda x, y, w, t, cor: f'<rect x="{x}" y="{y}" width="{w}" height="46" rx="6" fill="#fff" stroke="{cor}" stroke-width="2"/>' + ''.join(f'<text x="{x+w/2}" y="{y+(27 if len(t)==1 else 20+i*16)}">{l}</text>' for i, l in enumerate(t))
mk = '<defs><marker id="{0}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8Z" fill="{1}"/></marker></defs>'
hoje = '<svg viewBox="0 0 340 250" role="img" aria-label="Hoje: do solo à cidade, da cidade ao esgoto, aterro, rios e mares; o solo recebe fertilizante de fora">' + mk.format('mh', '#b3261e') + \
 cx(10, 80, 90, ['solo'], '#b3261e') + cx(125, 80, 90, ['cidades'], '#b3261e') + cx(240, 80, 90, ['esgoto', 'e aterro'], '#b3261e') + cx(240, 180, 90, ['rios', 'e mares'], '#b3261e') + cx(10, 5, 130, ['fertilizante', 'de fora'], '#8a8a8a') + \
 '<g stroke="#b3261e" stroke-width="2.2" fill="none" marker-end="url(#mh)"><path d="M100 103H122"/></g><g stroke="#b3261e" stroke-width="2.2" fill="none"><path d="M215 103H237" marker-end="url(#mh)"/><path d="M285 126V177" marker-end="url(#mh)"/><path d="M55 51V77" marker-end="url(#mh)"/></g><path d="M240 203H55V130" stroke="#b9c4ce" stroke-width="2" stroke-dasharray="5 5" fill="none"/><text x="140" y="222" class="s">não volta</text></svg>'
circ = '<svg viewBox="0 0 340 250" role="img" aria-label="Circularidade: a produção alimenta o consumo e os resíduos voltam como insumo ao solo de origem, gerando renda">' + mk.format('mc', '#168a5f') + \
 cx(10, 100, 100, ['produção'], '#168a5f') + cx(230, 100, 100, ['consumo'], '#168a5f') + \
 '<path d="M60 98C70 30 270 30 280 95" stroke="#1baf7a" stroke-width="3" fill="none" marker-end="url(#mc)"/><path d="M280 148C270 216 70 216 60 151" stroke="#1baf7a" stroke-width="3" fill="none" marker-end="url(#mc)"/><text x="170" y="30">alimentos</text><text x="170" y="222">resíduos voltam como insumo</text><text x="170" y="240" class="s">gerando renda</text><text x="170" y="128" class="o">oikos</text></svg>'
ciclo = re.sub(r' data-(i18n|max)="[^"]*"', '', ciclo)
html = f'''<!DOCTYPE html>
<html lang="pt"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><meta name="robots" content="noindex">
<title>RASCUNHO · Circularidade: economia e ecologia são um mesmo ciclo | AINU.Systems</title>
<meta name="description" content="Circularidade no Framework Narayama: o retorno do nutriente ao solo e dos filhos à casa, dois ciclos com o mesmo centro, o oikos.">
<style>{css}
nav .nav-right a {{ white-space: nowrap; }}
.ciclo {{ display:block; width:100%; max-width:560px; margin:1.2rem auto; }} .ciclo text {{ text-anchor:middle; font-size:12.5px; fill:var(--ink-soft); }} .ciclo text.t {{ font-weight:600; fill:var(--ink); }} .ciclo text.c {{ font-weight:700; fill:var(--ink); }}
.destaque {{ font-size:1.25rem; font-weight:600; line-height:1.4; color:var(--ink); text-align:center; max-width:36rem; margin:0 auto .5rem; }} .sub {{ text-align:center; max-width:36rem; margin:0 auto; }}
.par {{ display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin:1rem 0; }} .par > div, .trio > div {{ background:var(--white); border:1px solid var(--divider); border-radius:6px; padding:1rem; }}
.par h3, .trio h3 {{ margin:0 0 .4rem; font-size:1rem; }} .par svg {{ width:100%; }} .par svg text {{ text-anchor:middle; font-size:13px; fill:var(--ink); }} .par svg text.s {{ fill:var(--ink-soft); font-size:12px; }} .par svg text.o {{ font-weight:600; }}
.par p, .trio p {{ margin:.3rem 0 0; font-size:.9rem; line-height:1.5; }}
.trio {{ display:grid; grid-template-columns:repeat(3,1fr); gap:1rem; margin:1rem 0; }} .ruim {{ border-top:3px solid #b3261e !important; }} .meio {{ border-top:3px solid #eda100 !important; }} .bom {{ border-top:3px solid #1baf7a !important; }}
@media (max-width:640px) {{ nav {{ flex-wrap:wrap; gap:.3rem 1rem; }} .nav-right a:first-child {{ margin-left:0; }} .par, .trio {{ grid-template-columns:1fr; }} .nav-right a {{ margin-left:.7rem; font-size:.78rem; }} }}
</style></head>
<body>
<nav><a class="nav-logo" href="../index.html">AINU.SYSTEMS</a><div class="nav-right"><a href="../indice-narayama/index.html">N*</a><a href="../urss/index.html">URSS</a><a href="en/index.html" hreflang="en" lang="en">Read in English</a></div></nav>
<main><article>
<p class="eyebrow">AINU.Systems · Conceito</p>
<h1>Circularidade</h1>
<p class="lead">Economia e ecologia são um mesmo ciclo</p>
{ciclo}
<p class="destaque">As unidades de vida geradas retribuem para manter a fonte de criação fértil e promissora?</p>
<p class="sub">O não-retorno do filho à casa ou do nutriente ao solo são fenômenos de resultados similares.</p>

<h2>O retorno natural</h2>
<p>No ciclo natural da vida, o meio de vida consome o que é produzido no local. Os dejetos adubam de novo o solo; os corpos, depois da morte, voltam ao solo; os alimentos que caem voltam a alimentar o solo. Esse retorno é natural: é a circularidade.</p>
<p>Não retornar ao solo em forma de adubo — eliminar em aterros, ou lançar no esgoto, nos rios e nos mares — é anti-natural. Repor artificialmente o que foi retirado é uma artificialidade da mesma natureza da reposição demográfica artificial.</p>

<h2>Oikos: a mesma base humana e ambiental</h2>
<p>A mesma raiz está na ECOnomia (oikos + nomos) e na ECOlogia (oikos + logos): oikos é a mesma base humana e ambiental das duas. Os ciclos de vida são similares.</p>
<div class="par"><div class="bom"><h3>No ciclo ambiental</h3><p>O que é retirado do solo volta ao solo, no local de origem.</p></div>
<div style="border-top:3px solid #2a78d6"><h3>No ciclo civilizacional</h3><p>Cada geração reconhece que recebeu investimento massivo da geração anterior (20-25 anos de cuidado, educação, formação). Logo, tem obrigação ética de retribuir: investindo na próxima geração; cuidando da geração que a precedeu; transmitindo saber e valores acumulados.</p></div></div>

<h2>Os filhos que não retornam à casa: a morte das pequenas cidades</h2>
<p>Não foi a falta de vontade dos jovens de permanecer: foi a eliminação das condições mínimas de permanência. O desafio não é cortar a floresta — é construir as condições para que as pessoas queiram voltar a habitá-la.</p>
<p>A ausência do cuidador local — seja o filho que não retorna, seja o resíduo que não volta ao solo — quebra a circularidade. A ocupação só se converte em solução quando a presença humana se traduz em cuidado efetivo do local.</p>

<h2>Como é hoje e como é na circularidade</h2>
<div class="par"><div class="ruim"><h3>Hoje: gasto sem retorno</h3>{hoje}<p>As cidades médias, grandes e mega normalmente eliminam seus resíduos (sobras e excrementos) nos esgotos ou em aterros sanitários. Resultam altos gastos em tratar água e esgoto e riscos sanitários: gastos de recursos públicos sem retorno direto.</p></div>
<div class="bom"><h3>Circularidade: não é gasto, é investimento</h3>{circ}<p>O consumo retorna os resíduos dos alimentos em forma de insumos — adubos etc. — para o local de origem ou para ponto com capacidade de reuso, gerando renda.</p></div></div>

<h2>Glocalização: o cuidado local que beneficia o global</h2>
<p>Onde houver ser humano deverá haver um ser cuidando do local e se beneficiando disso. Cada cidade recebe uma de três respostas:</p>
<div class="trio"><div class="bom"><h3>Integrada</h3><p>Devolve ao local de origem ou a outro solo com capacidade de reuso.</p></div>
<div class="meio"><h3>Desconectada não agressiva</h3><p>Não devolve, mas elimina sem prejudicar o meio ambiente.</p></div>
<div class="ruim"><h3>Desconectada prejudicial</h3><p>Não devolve e prejudica o meio ambiente e o ser humano.</p></div></div>

<h2>O grau de circularidade de cada país</h2>
<p>Nenhum país coleta, trata e transforma em recursos energéticos 100% dos seus resíduos. O que importa é o grau de cada país, medido em três partes:</p>
<ul><li><strong>Retorno:</strong> quanto do nutriente retirado pela colheita volta ao solo como esterco, lodo ou composto.</li>
<li><strong>Reposição artificial:</strong> quanto da entrada de nutrientes é fertilizante mineral, e quanto desse fertilizante é importado.</li>
<li><strong>Transformação:</strong> quanto do lixo orgânico e do lodo vira insumo ou energia, e quanto vai para aterro, lixão, rio ou mar.</li></ul>
<p><strong>Quanto volta ao solo como esterco, para cada 100 retirados pela colheita (2024)</strong></p>
<div class="tw"><table><thead><tr><th>País</th><th>Nitrogênio</th><th>Fósforo</th><th>Potássio</th></tr></thead><tbody>{tab}</tbody></table></div>
<p class="nota">Fonte: FAOSTAT, Cropland Nutrient Budget (valores estimados pela FAO).</p>

<h2>Para saber mais</h2>
<ul><li><a href="https://ainu.systems/papers/floresta-italia/">Paper 1: a floresta como lápide demográfica nas cidades pequenas e médias da Itália</a></li>
<li><a href="../framework/index.html">Framework Narayama: os cinco pilares</a></li><li><a href="../indice-narayama/index.html">Índice de Narayama (N*)</a></li></ul>
</article></main>
<footer><p>Itiberê L. G. C. Muarrek · AINU.Systems Research (pesquisa independente) · 20/12/2026. <a href="../index.html">← Voltar à página inicial</a></p></footer>
</body></html>'''
gravar(SAIDA / 'circularidade' / 'index.html', html, encoding='utf-8'); print(len(html))
