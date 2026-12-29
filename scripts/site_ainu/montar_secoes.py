"""Páginas próprias das seções que saíram da home (desenho do autor, 20/12/2026): contribuicao, pressao, pesquisa, simulacoes e framework.
Conteúdo, gráficos e traduções vêm da home publicada, sem mudança de texto."""
import os, json, re
from pathlib import Path
from textos_home import textos, LIGA
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]; FONTE = RAIZ / 'site_ainu'; SAIDA = Path(os.environ['SITE_AINU_BUILD'])  # pasta temporária do montar_site.py
def gravar(p, txt, encoding='utf-8'):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding=encoding)
ler = lambda p: p.read_text(encoding='utf-8')
home = re.sub(r'<!-- Contador de visitas.*?</script>', '', ler(FONTE / 'home_base.html'), flags=re.S)
home = re.sub(r'<script type="application/ld\+json">.*?</script>', '', home, flags=re.S)
home = re.sub(r'<(link rel="(canonical|alternate)"|meta property="og:|meta name="(description|robots|twitter)[^>]*)[^>]*>', '', home)
sec = lambda i: re.search(rf'<section class="wrap[^"]*" id="{i}".*?</section>', home, re.S).group(0)
antes = home[:home.index('<!-- ─── HERO')]; depois = home[home.index('<footer class="foot">'):]
PAG = {'contribuicao': 'Contribuição entre gerações', 'pressao': 'Pressão entre gerações', 'pesquisa': 'Pesquisa', 'simulacoes': 'Simulações', 'framework': 'Framework'}
VEJA = {'contribuicao': ['pressao', 'urss', 'pesquisa'], 'pressao': ['contribuicao', 'indice-narayama', 'simulacoes'], 'pesquisa': ['contribuicao', 'pressao', 'simulacoes', 'framework'], 'simulacoes': ['pesquisa', 'pressao', 'contribuicao']}
NOMES = {**PAG, 'urss': 'URSS', 'indice-narayama': 'N*', 'circularidade': 'Circularidade'}

CHAVE = {'contribuicao': 'cg_eyebrow', 'pressao': 'pg_eyebrow', 'pesquisa': 'nav_pesquisa', 'simulacoes': 'nav_simulacoes', 'framework': 'nav_framework'}
def links(h):
    for x in ('pesquisa', 'simulacoes', 'framework', 'contribuicao', 'pressao'): h = re.sub(rf'(href=\\?["\'])#{x}(\\?["\'])', rf'\1../{x}/index.html\2', h)
    h = re.sub(r'(href=\\?["\'])#(inicio|publicacoes)(\\?["\'])', r'\1../index.html#\2\3', h)
    h = re.sub(r'(href=\\?["\'])(indice-narayama|framework|urss|circularidade)/(?:en/)?(\\?["\'])', r'\1../\2/index.html\3', h)
    h = re.sub(r'(href=\\?["\'])(papers|novidades|metodo-paper3|perfis-nta|ivat|contribuicao|pressao)/', r'\1https://ainu.systems/\2/', h)
    h = re.sub(r'(href=\\?["\'])#cg-quem', r'\1../contribuicao/index.html#cg-quem', h)
    return h.replace('href="Ainu.png"', 'href="https://ainu.systems/Ainu.png"')

CSS = '''
main.secao { display:block; padding-top: 1.5rem; } main.secao h1.cg-title, main.secao h1.section-title { margin-top: 0; }
.veja { max-width:1100px; margin:2.5rem auto 3rem; padding:1.2rem 2rem 0; font-size:.9rem; color:var(--ink-soft); } .veja div { border-top:1px solid var(--divider); padding-top:1.2rem; } .veja a { color:var(--sky); font-weight:600; margin-left:.9rem; }
'''
for nome in ('contribuicao', 'pressao', 'pesquisa', 'simulacoes'):
    corpo = sec(nome)
    if nome == 'pesquisa': assert 'id="cj-data"' in corpo
    corpo = re.sub(r'<h2([^>]*)>(.*?)</h2>', r'<h1\1>\2</h1>', corpo, count=1, flags=re.S)
    extra = ''
    if nome == 'pressao':  # o gráfico da pressão lê também o cg-data e preenche os quadros da home: ficam ocultos
        extra = '<div hidden>' + re.search(r'<script type="application/json" id="cg-data">.*?</script>', home, re.S).group(0) + ''.join(f'<div id="{i}"></div>' for i in ('n1-tabs', 'n1-body', 'n2-tabs', 'n2-body')) + '</div>'
    veja = '<div class="veja"><div><span data-i18n="nv_veja">Veja também:</span>' + ''.join(f'<a href="../{v}/index.html"' + (f' data-i18n="{CHAVE[v]}"' if v in CHAVE else '') + f'>{NOMES[v]}</a>' for v in VEJA[nome]) + '</div></div>'
    h = antes + f'<main class="secao">{corpo}{extra}{veja}</main>\n' + depois
    h = re.sub(r'<title>.*?</title>', f'<meta name="robots" content="noindex"><title>RASCUNHO · {PAG[nome]} | AINU.Systems</title>', h, flags=re.S)
    h = h.replace('</style>', CSS + '</style>', 1)
    nv = {l: {k: x[k] for k in ('nv_veja', 'nv_c_nome')} for l, x in textos(0, 0).items()}
    marca = '// Init\n(function() {'; assert h.count(marca) == 1
    h = h.replace(marca, 'const NV = ' + json.dumps(nv, ensure_ascii=False) + ';\nfor (const l in NV) Object.assign(i18n[l], NV[l]);\n' + LIGA + marca)
    h = h.replace('src="framework-icon.png"', 'src="@@framework-icon.png"')
    (SAIDA / nome).mkdir(exist_ok=True); gravar(SAIDA / nome / 'index.html', links(h), encoding='utf-8'); print(nome, len(h))

# framework (pt e en): página /framework/ que já existe + as três estruturas que estavam na home
def i18n(lang, k):
    base = home.index('const i18n'); bloco = home[base + re.search(rf'\n\s+{lang}: ?\{{', home[base:]).start():]
    return re.sub('<[^>]+>', '', json.loads('"' + re.search(rf'\b{k}:\s*"((?:[^"\\]|\\.)*)"', bloco).group(1) + '"'))
estilo = '<style>' + re.search(r'<style>(.*?)</style>', ler(SAIDA / 'circularidade' / 'index.html'), re.S).group(1) + '</style>'
for lang in ('pt', 'en'):
    en = lang == 'en'; f = ler(FONTE / f'framework_{lang}.html'); txt = lambda k: i18n(lang, k)
    mais = '<h2>Further reading</h2>' if en else '<h2>Para saber mais</h2>'
    f = re.sub(r'<script type="application/ld\+json">.*?</script>', '', f, flags=re.S)
    f = re.sub(r'<(link rel="(canonical|alternate)"|meta property="og:|meta name="robots)[^>]*>', '', f)
    cart = lambda t, ks: f'<div style="border-top:3px solid #1B6CA8"><h3>{t}</h3>' + ''.join(f'<p>{txt(k)}</p>' for k in ks) + '</div>'
    tres = f'''<h2>{txt('s5_title')}</h2>
<p>{txt('s5_sub')}</p>
<div class="trio">{cart('Narayama Framework' if en else 'Framework Narayama', ['fw_scheme_top_sub', 'b6_l3'])}{cart('AINU.Systems', ['b5_l1', 'b5_l2', 'b5_l3'])}{cart('Narayama.live', ['b_nar_l1', 'b_nar_l2', 'b_nar_l3'])}</div>
<p><a href="https://ainu-systems.onrender.com?lang={lang}">{txt('b5_btn')}</a> {txt('btn_access_caption')} · <a href="https://narayama.live?lang={lang}">{txt('b_nar_btn')}</a> {txt('btn_observatory_caption')}</p>

    {mais}'''
    assert f.count(mais) == 1
    f = f.replace(mais, tres).replace('<title>', '<meta name="robots" content="noindex"><title>' + ('DRAFT · ' if en else 'RASCUNHO · '), 1)
    f = re.sub(r'<style>.*?</style>', lambda m: estilo, f, flags=re.S)
    r = '../../' if en else '../'; e = 'en/' if en else ''
    nav = f'<div class="nav-right"><a href="{r}indice-narayama/{e}index.html">N*</a><a href="{r}urss/{e}index.html">URSS</a><a href="{r}circularidade/{e}index.html">{"Circularity" if en else "Circularidade"}</a>' \
        + ('<a href="../index.html" hreflang="pt" lang="pt">Ler em português</a></div>' if en else '<a href="en/index.html" hreflang="en" lang="en">Read in English</a></div>')
    f = re.sub(r'<div class="nav-right">.*?</div>', lambda m: nav, f, flags=re.S)
    f = re.sub(r'href="(\.\./)+(\?lang=en)?"', f'href="{r}index.html' + ('?lang=en"' if en else '"'), f)
    f = re.sub(r'href="(\.\./)+indice-narayama/(en/)?"', f'href="{r}indice-narayama/{e}index.html"', f)
    f = re.sub(r'href="(\.\./)+papers/', 'href="https://ainu.systems/papers/', f)
    f = re.sub(r'href="(\.\./)+Ainu.png"', 'href="https://ainu.systems/Ainu.png"', f)
    d = SAIDA / 'framework' / ('en' if en else ''); d.mkdir(parents=True, exist_ok=True)
    gravar(d / 'index.html', f, encoding='utf-8'); print('framework', lang, len(f))
