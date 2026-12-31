"""Home do ainu.systems (desenho do autor, 20/12/2026), a partir de site_ainu/home_base.html. Usado por montar_site.py."""
import os, re
from pathlib import Path
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]; FONTE = RAIZ / 'site_ainu'; SAIDA = Path(os.environ['SITE_AINU_BUILD'])  # pasta temporária do montar_site.py
def gravar(p, txt, encoding='utf-8'):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding=encoding)
s = (FONTE / 'home_base.html').read_text(encoding='utf-8')

def troca(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:80]
    s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def corta(ini, fim):
    """Retira e devolve o trecho de ini até fim (inclusive)."""
    global s
    i = s.index(ini); j = s.index(fim, i) + len(fim)
    t = s[i:j]; s = s[:i] + s[j:]; return t

s = re.sub(r'<!-- Contador de visitas.*?</script>', '', s, flags=re.S)
troca('<title>', '<meta name="robots" content="noindex"><title>RASCUNHO · ')
strip = corta('<div class="stats-strip">', '9</span><span class="stat-label" data-i18n="stat_langs">idiomas</span></div>\n  </div>')
rank = corta('<figure class="rank" id="rank">', '</figure>')
noticia = corta('<article class="news" aria-labelledby="n1-titulo">', '</article>')
pubs = corta('<section class="wrap" id="publicacoes">', '</section>')
resto = corta('<div class="hero-grid">', '<!-- PG-NEWS-END -->')
troca('href="#contribuicao"', 'href="https://ainu.systems/#contribuicao"') if 'href="#contribuicao"' in s else None
noticia = noticia.replace('href="#contribuicao"', 'href="https://ainu.systems/#contribuicao"')

SVG_N = '''<svg viewBox="0 0 300 120">
<rect x="20" y="52" width="97" height="16" rx="3" fill="#f5c2c7"/><rect x="119" y="46" width="64" height="28" rx="3" fill="#1B6CA8"/><rect x="185" y="52" width="95" height="16" rx="3" fill="#ffe9a8"/>
<text x="118" y="92" class="r" data-i18n="nv_f_090">0,90</text><text x="184" y="92" class="r" data-i18n="nv_f_140">1,40</text><text x="151" y="34" class="t" data-max="74" data-i18n="nv_f_eq">equilíbrio</text><text x="66" y="34" class="r" data-max="92" data-i18n="nv_f_enc">encolhe</text><text x="234" y="34" class="r" data-max="90" data-i18n="nv_f_cre">cresce</text></svg>'''
SVG_U = '''<svg viewBox="0 0 300 150">
<defs><marker id="sa" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#3D5166"/></marker><marker id="sv" viewBox="0 0 8 8" refX="6" refY="4" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#1baf7a"/></marker></defs>
<circle cx="52" cy="90" r="20" fill="#1baf7a"/><circle cx="150" cy="90" r="30" fill="#2a78d6"/><circle cx="248" cy="90" r="20" fill="#4a3aa7"/>
<path d="M116 90H78" stroke="#3D5166" stroke-width="1.8" fill="none" marker-end="url(#sa)"/><path d="M222 90H186" stroke="#3D5166" stroke-width="1.8" fill="none" marker-end="url(#sa)"/>
<path d="M64 70C78 54 108 52 126 66" stroke="#1baf7a" stroke-width="2.6" fill="none" marker-end="url(#sv)"/><path d="M46 68C50 4 250 4 252 67" stroke="#1baf7a" stroke-width="2.6" fill="none" marker-end="url(#sv)"/>
<text x="150" y="14" class="t" data-i18n="nv_f_sus">sustento</text><text x="98" y="50" class="t" data-max="76" data-i18n="nv_f_ret">retorno</text>
<text x="52" y="138" class="r" data-max="92" data-i18n="nv_f_fil">filhos crescem</text><text x="150" y="138" class="t" data-max="94" data-i18n="nv_f_pai">pais educam</text><text x="248" y="138" class="r" data-max="94" data-i18n="nv_f_ido">idosos transmitem</text></svg>'''
SVG_C = '''<svg class="ciclo" viewBox="-10 0 380 150">
<path d="M180 75C150 22 62 22 62 75S150 128 180 75Z" stroke="#1baf7a" stroke-width="5" fill="#e6f6ef"/><path d="M180 75C210 22 298 22 298 75S210 128 180 75Z" stroke="#2a78d6" stroke-width="5" fill="#e7f0fb"/>
<path d="M54 69L62 83L70 69Z" fill="#1baf7a"/><path d="M290 69L298 83L306 69Z" fill="#2a78d6"/>
<circle cx="180" cy="75" r="21" fill="#fff" stroke="#0D1B2A" stroke-width="1.6"/><text x="180" y="79" class="t">oikos</text>
<text x="113" y="79" class="c" data-max="84" data-i18n="nv_f_fert">Fertilização</text><text x="246" y="79" class="c" data-max="80" data-i18n="nv_f_repo">Reposição</text>
<text x="110" y="23" class="r" data-max="150" data-i18n="nv_f_casa">voltam à casa</text><text x="21" y="79" class="t" data-max="62" data-i18n="nv_f_form">Formação</text><text x="110" y="137" class="r" data-max="150" data-i18n="nv_f_solo">volta ao solo</text>
<text x="250" y="23" class="t" data-max="130" data-i18n="nv_f_repr">reprodução</text><text x="339" y="79" class="t" data-max="62" data-i18n="nv_f_inst">Instrução</text><text x="250" y="137" class="t" data-max="130" data-i18n="nv_f_real">realização</text></svg>'''

# linha de tempo do N*: contribuintes da Coreia com a fecundidade de hoje, lidos do pg-data da própria home
import json
KOR = next(x for x in json.loads(re.search(r'id="pg-data">(.*?)</script>', s, re.S).group(1))['paises'] if x['iso'] == 'KOR')['hoje']
KE = {r['ano']: r['E'] for r in KOR}
from textos_home import textos, LIGA
NV = textos(KE[2024], KE[2099])
LINHA_N = f'<p class="tema-dado" data-i18n="nv_dado">{NV["pt"]["nv_dado"]}</p>'

novo = f'''
<div class="tres tres-topo">
  <article class="tema"><h2>N*</h2><p class="tema-sub" data-i18n="nv_n_sub">Índice de Narayama</p><div class="tema-fig">{SVG_N}{LINHA_N}</div>
    <p class="tema-q" data-i18n="nv_n_q">Um país que não oferece condições de reprodução no nível mínimo de reposição sobreviverá por quanto tempo?</p>
    <p data-i18n="nv_n_p">De 0,90 a 1,40 há equilíbrio. Abaixo, a base geracional encolhe; acima, cresce além do que a sociedade consegue absorver.</p>
    <a class="news-link" href="./indice-narayama/index.html" data-i18n="nv_l_ind">O índice →</a></article>
  <article class="tema"><h2>URSS</h2><p class="tema-sub" data-i18n="nv_u_sub">Unidade de Reprodução Social Sustentável</p>{SVG_U}
    <p class="tema-q" data-i18n="nv_u_q">Uma URSS é uma unidade econômica em si, que se autoalimenta perpetuando o ciclo geracional.</p>
    <p data-i18n="nv_u_p">Filhos não são gastos, são um investimento que garante empregos correntes e o sustento dos futuros idosos e devem dar aos seus estruturadores retorno desse esforço.</p>
    <a class="news-link" href="urss/index.html" data-i18n="nv_l_con">O conceito →</a></article>
  <article class="tema"><h2 data-i18n="nv_c_nome">Circularidade</h2><p class="tema-sub" data-i18n="nv_c_sub">Economia e ecologia são um mesmo ciclo</p>{SVG_C}
    <p class="tema-q" data-i18n="nv_c_q">As unidades de vida geradas retribuem para manter a fonte de criação fértil e promissora?</p>
    <p data-i18n="nv_c_p">O não-retorno do filho à casa ou do nutriente ao solo são fenômenos de resultados similares.</p>
    <a class="news-link" href="circularidade/index.html" data-i18n="nv_l_con">O conceito →</a></article>
</div>
</div>
{strip}
<div class="hero-body"><div class="tres tres-dados">
{rank}
{noticia}
<article class="news" aria-labelledby="n3-titulo">
  <p class="news-eyebrow" data-i18n="nv_d_eye">Glocalização e circularidade</p>
  <h2 class="news-title" id="n3-titulo" data-i18n="nv_d_tit">O retorno: nutrientes, filhos, empregos</h2>
  <div class="cg-tabs" id="n3-tabs" role="tablist" aria-label="País"></div>
  <div id="n3-body"></div>
</article>
</div>'''
troca('<!-- NOV-END -->', '<!-- NOV-END -->' + novo)
# sobra do grid antigo + seções longas: ocultas
fim_hero = s.index('</section>', s.index('id="n3-body"'))
sobra_ini = s.index('</article>\n</div>', s.index('id="n3-body"')) + len('</article>\n</div>')
sobra = s[sobra_ini:fim_hero]
s = s[:sobra_ini] + '\n</div>\n' + s[fim_hero:]
a = s.index('<!-- CG-HTML-BEGIN -->'); b = s.index('<section class="wrap" id="aberta"')
longas = s[a:b]
s = s[:a] + pubs + '\n' + s[b:]
troca('<footer class="foot">', '<div hidden>' + resto + '</div>' * (resto.count('<div') - resto.count('</div>')) + longas + '</div>\n<footer class="foot">')

css = '''
/* ─── home de 20/12/2026 ─── */
.hero { min-height: 0; padding-bottom: 0; }
.hero .stats-strip { width: 100%; }
.tres { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1.3rem; align-items: stretch; }
.tema { background: var(--white); border: 1px solid var(--divider); border-top: 3px solid var(--sky); border-radius: var(--radius); padding: 1.3rem 1.2rem; display: grid; grid-template-rows: subgrid; grid-row: span 6; text-align: center; }
.tres-topo { row-gap: 0; }
.tema p.tema-sub { font-size: 1.02rem; font-weight: 600; line-height: 1.35; color: var(--ink); margin-top: 0.15rem; }
.tema h2 { font-size: 1.9rem; font-weight: 600; line-height: 1.2; color: var(--ink); }
.tema svg { width: 100%; max-width: 320px; margin: 0.6rem auto; align-self: center; } .tema svg.ciclo { width: calc(100% + 1.2rem); max-width: 400px; margin-left: -0.6rem; margin-right: -0.6rem; justify-self: center; } .tema svg.ciclo text { font-size: 12.5px !important; } @media (max-width: 640px) { .tema svg.ciclo { width: 100%; margin-left: 0; margin-right: 0; } .tema svg.ciclo text { font-size: 0 !important; } }
.tema svg text.c { font-weight: 700; font-size: 13px; fill: var(--ink); }
.tema svg text { text-anchor: middle; font-size: 11.5px; fill: var(--ink-soft); } .tema svg text.t { font-weight: 600; fill: var(--ink); }
.tema p { font-size: 0.9rem; line-height: 1.55; color: var(--ink-soft); } .tema p.tema-q { font-size: 1.02rem; font-weight: 600; color: var(--ink); margin-bottom: 0.4rem; }
.tema-fig { align-self: center; } .tema-fig svg { display: block; margin-top: 0; margin-bottom: 0; } .tema p.tema-dado { margin-bottom: 0.8rem; font-size: 0.8rem; line-height: 1.4; color: var(--ink); }
@media (max-width: 640px) { .tema p.tema-dado { font-size: 0.64rem; } }
.tema .news-link { margin-top: auto; padding-top: 0.8rem; } .news-link.falta { color: var(--ink-soft); font-weight: 400; font-style: italic; }
.tres-dados .news + .news { margin-top: 0; } .tres-dados .news { border-top-width: 1px; border-top-color: var(--divider); display: flex; flex-direction: column; }
.tres-dados .rank { --rk-name: 7.3rem; }
.tres-dados .news-link { margin-top: auto; padding-top: 0.8rem; }
#n1-body .news-text + .news-text { display: none; } /* a segunda frase fica na página completa */
#n1-body .news-tab { font-size: 0.76rem; } #n1-body .news-tab thead small { min-height: 3.9em; font-size: 0.66rem; }
.passo { padding: 0.85rem 0; border-top: 1px solid var(--divider); } .passo:first-child { border-top: 0; padding-top: 0.2rem; }
.passo h3 { font-size: 0.92rem; font-weight: 600; color: var(--ink); display: flex; gap: 0.5rem; align-items: center; }
.passo h3 i { width: 0.7rem; height: 0.7rem; border-radius: 50%; flex: none; }
.passo p { font-size: 0.8rem; line-height: 1.5; color: var(--ink-soft); margin-top: 0.3rem; }
.passo .de-para { font-size: 1.5rem; font-weight: 600; color: var(--ink); margin-top: 0.2rem; } .de-para span { color: var(--ink-soft); font-weight: 400; } .de-para small { font-size: 0.8rem; font-weight: 400; color: var(--ink-soft); }
.bar { display: grid; grid-template-columns: 6.6rem minmax(0,1fr) 3.9rem; gap: 0.5rem; align-items: center; font-size: 0.76rem; color: var(--ink-soft); margin-top: 0.4rem; }
.bar b { color: var(--ink); text-align: right; font-size: 0.86rem; white-space: nowrap; } .bar div { height: 0.8rem; background: var(--paper); border-radius: 3px; position: relative; }
.bar div i { display: block; height: 100%; border-radius: 3px; } .bar div u { position: absolute; top: -3px; bottom: -3px; border-left: 2px dashed var(--ink); }
#n1-body, #n3-body { flex: 1; display: flex; flex-direction: column; justify-content: space-between; }
#n1-body .news-tab th, #n1-body .news-tab td { padding-top: 0.7rem; padding-bottom: 0.7rem; }
#n3-body .passo { flex: 1; display: flex; flex-direction: column; justify-content: center; }
#publicacoes { padding-top: 2.5rem; padding-bottom: 1rem; max-width: 1180px; }
#publicacoes .box > :not(.paper-top):not(.paper-t):not(.paper-m) { display: none; } /* só título e data; resumo e PDFs na página de cada paper */
#publicacoes .trio { gap: 1.3rem; }
/* 3 colunas sempre: os três conceitos lidos em paralelo */
@media (max-width: 1080px) {
  .hero-body { padding-left: 1rem; padding-right: 1rem; } .tres { gap: 0.7rem; }
  .tema { padding: 1rem 0.8rem; } .tema h2 { font-size: 1.45rem; } .tema p { font-size: 0.82rem; } .tema p.tema-q { font-size: 0.92rem; } .tema p.tema-sub { font-size: 0.86rem; } .tema svg text { font-size: 11.5px; }
  .tres-dados .rank { --rk-name: 6.5rem; --rk-val: 2.1rem; padding: 0.9rem 0.6rem; } .tres-dados .rk-row { font-size: 0.68rem; } .tres-dados .rk-val { font-size: 0.64rem; }
  .tres-dados .news { padding: 0.9rem 0.7rem; } .tres-dados .news-title { font-size: 1rem; } .tres-dados .news-eyebrow { font-size: 0.62rem; letter-spacing: 0.06em; }
  .tres-dados .cg-tab { font-size: 0.68rem; padding: 0.2rem 0.5rem; }
  #n1-body .news-tab { font-size: 0.68rem; } #n1-body .news-tab thead small { font-size: 0.58rem; } #n1-body .news-text { font-size: 0.8rem; }
  #n1-body .news-tab col.news-nome { width: 37%; } #n1-body .news-tab tbody th { font-size: 0.62rem; overflow-wrap: normal; } #n1-body .news-tab i { display: block; margin-bottom: 0.15rem; }
  #publicacoes { padding-left: 1rem; padding-right: 1rem; } #publicacoes .trio { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.7rem; } #publicacoes .box { padding: 1rem 0.9rem; } #publicacoes .paper-t { font-size: 0.86rem; }
  .bar { grid-template-columns: minmax(0,1fr) auto; } .bar span { grid-column: 1 / 3; margin-bottom: -0.35rem; }
}
@media (max-width: 640px) {
  .hero-body { padding-left: 0.6rem; padding-right: 0.6rem; }
  .tres { gap: 0.35rem; } .tema { padding: 0.7rem 0.3rem; } .tema h2 { font-size: 0.95rem; } .tema svg text, .tema svg text.c { font-size: 0; } .tema p.tema-sub { font-size: 0.68rem; } .tres-topo { row-gap: 0; } .tema p.tema-q { font-size: 0.74rem; line-height: 1.35; } .tema p { font-size: 0.68rem; line-height: 1.4; } .tema .news-link { font-size: 0.7rem; }
  #publicacoes .trio { grid-template-columns: minmax(0, 1fr); }
  .tres-dados { min-width: 0; width: 100%; max-width: calc(100vw - 1.2rem); grid-template-columns: repeat(3, 86%); overflow-x: auto; scroll-snap-type: x mandatory; gap: 0.7rem; padding-bottom: 0.6rem; } .tres-dados > * { scroll-snap-align: start; }
}
@media (max-width: 640px) { .stats-strip { flex-wrap: nowrap; } .stat-item { min-width: 0; padding: 1rem 0.4rem; } .stat-label { font-size: 0.6rem; letter-spacing: 0.05em; } }
'''
i = s.index('</style>'); s = s[:i] + css + s[i:]

js = '''
// Coluna da circularidade. n = esterco devolvido / N removido pela colheita, % (FAOSTAT 2024); tft = ONU 2024 (pg-data);
// emp = pessoas ocupadas em 2099, milhões [tendência mantida, volta a 2,1]: scripts/site_ainu/calcular_empregos_2099.py (src/tendencia.py x taxa de emprego por idade da OIT, 2025).
const N3 = { ITA: {n: 91.9, emp: [5.401, 14.266]}, KOR: {n: 109.8, emp: [4.17, 14.493]}, JPN: {n: 57.0, emp: [15.394, 40.475]}, CRI: {n: 96.3, emp: [0.552, 1.402]} };
function renderCirc(lang) {
  const t = i18n[lang];
  const D = JSON.parse(document.getElementById('pg-data').textContent), C = JSON.parse(document.getElementById('cg-data').textContent);
  const P = D.paises.find(p => p.iso === cgPais) || D.paises[0], d = N3[P.iso], f = (v, c) => v.toLocaleString(lang, {minimumFractionDigits: c, maximumFractionDigits: c});
  const mi = v => t.pg_mi.replace('{v}', f(v, 1));
  const reg = new Intl.DisplayNames([lang], {type: 'region'});
  abasPais(document.getElementById('n3-tabs'), D.paises, P.iso, p => reg.of(C.paises.find(x => x.iso === p.iso).iso2));
  const bar = (r, v, max, cor, txt, marca) => '<div class="bar"><span>' + r + '</span><div><i style="width:' + (100 * v / max) + '%;background:' + cor + '"></i>' + (marca ? '<u style="left:' + (100 * marca / max) + '%"></u>' : '') + '</div><b>' + txt + '</b></div>';
  const cab = (cor, t) => '<h3><i style="background:' + cor + '"></i>' + t + '</h3>';
  document.getElementById('n3-body').innerHTML =
    '<div class="passo">' + cab('#1baf7a', t.nv_d_1) + bar(t.nv_d_1h, d.n, 125, '#1baf7a', f(d.n, 0) + '%', 100)
    + '<p>' + t.nv_d_1p + '</p></div>'
    + '<div class="passo">' + cab('#2a78d6', t.nv_d_2) + '<p class="de-para">' + f(2.1, 1) + ' <small>' + t.nv_d_2m + '</small> <span>–</span> ' + f(P.tfr, 2) + ' <small>' + t.nv_d_2a + '</small></p><p>' + t.nv_d_2p + '</p></div>'
    + '<div class="passo">' + cab('#eda100', t.nv_d_3)
    + bar(t.nv_d_3h, d.emp[0], d.emp[1], '#b9c4ce', mi(d.emp[0])) + bar(t.nv_d_3r, d.emp[1], d.emp[1], '#eda100', mi(d.emp[1])) + '<p>' + t.nv_d_3p + '</p>' + '</div>'
    + '<p class="news-sim">' + t.nv_d_src + '</p>';
}
const renderPressaoBase = renderPressao;
renderPressao = function (lang) { renderPressaoBase(lang); renderCirc(lang); ajustaRotulos(); };
// rótulo comprido demais no desenho: diminui a letra até caber
function ajustaRotulos() {
  document.querySelectorAll('.tema svg text[data-max]').forEach(e => { e.style.removeProperty('font-size'); const w = e.getComputedTextLength(), m = +e.dataset.max; if (w > m) e.style.setProperty('font-size', (parseFloat(getComputedStyle(e).fontSize) * m / w).toFixed(2) + 'px', 'important'); });
}
window.addEventListener('resize', ajustaRotulos);
for (const l in NV) Object.assign(i18n[l], NV[l]);
'''
troca('// Init\n(function() {', '\nconst NV = ' + json.dumps(NV, ensure_ascii=False) + ';' + js + LIGA + '\n// Init\n(function() {')
for x in ('pesquisa', 'simulacoes', 'framework'): s = s.replace(f'href="#{x}"', f'href="./{x}/index.html"')
s = re.sub(r'(href=\\?["\'])(papers|novidades|indice-narayama|framework|metodo-paper3|perfis-nta|ivat)/', r'\1https://ainu.systems/\2/', s)
s = re.sub(r'(href=\\?["\'])#cg-quem', r'\1https://ainu.systems/#cg-quem', s)
for img in ('Ainu-transparente.png', 'framework-icon.png'):
    s = s.replace(f'src="{img}"', f'src="@@{img}"')
s = s.replace('https://ainu.systems/#cg-quem', './contribuicao/index.html#cg-quem').replace('https://ainu.systems/#contribuicao', './contribuicao/index.html')
s = s.replace('href="Ainu.png"', 'href="https://ainu.systems/Ainu.png"')
gravar(SAIDA / 'index.html', s, encoding='utf-8'); print(len(s))
