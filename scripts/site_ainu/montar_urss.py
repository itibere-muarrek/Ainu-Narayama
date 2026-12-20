"""Página interna da URSS (desenho do autor, 20/12/2026), no modelo da página da circularidade. Textos: glossário da tese (EcoPol v20.8),
Compêndio de Fundamento da URSS e src/i18n_urss.py, em trechos literais. Números lidos do cg-data da home publicada."""
import os, json, re
from pathlib import Path
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]; FONTE = RAIZ / 'site_ainu'; SAIDA = Path(os.environ['SITE_AINU_BUILD'])  # pasta temporária do montar_site.py
def gravar(p, txt, encoding='utf-8'):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding=encoding)
ler = lambda p: p.read_text(encoding='utf-8')
css = re.search(r'<style>(.*?)</style>', ler(SAIDA / 'circularidade' / 'index.html'), re.S).group(1)
fig = re.search(r"SVG_U = '''(.*?)'''", ler(AQUI / 'montar_home.py'), re.S).group(1).replace('<svg ', '<svg class="ciclo" ', 1)
C = json.loads(re.search(r'id="cg-data">(.*?)</script>', ler(FONTE / 'home_base.html'), re.S).group(1))
NOME = {'ITA': 'Itália', 'KOR': 'Coreia do Sul', 'JPN': 'Japão', 'CRI': 'Costa Rica'}
MOEDA = {'EUR': '€', 'KRW': '₩', 'JPY': '¥', 'CRC': '₡'}
pc = lambda v: f'{v:.0f}%'
def din(v, m):
    if v is None: return 'n/d'
    v = round(v, -2) if v < 1e6 else round(v, -4)
    return (f'{MOEDA[m]} {v/1e6:.2f} mi'.replace('.', ',') if v >= 1e6 else f'{MOEDA[m]} {v:,.0f}'.replace(',', '.'))
t1 = t2 = ''
for p in C['paises']:
    u, c, a = p['posicoes']['U'], p['casal'], p['adulto']
    t1 += f"<tr><td>{NOME[p['iso']]} ({p['ano']})</td><td class='num'>{pc(u['pop_pct'])}</td><td class='num'>{pc(u['renda_pct'])}</td><td class='num'>{pc(u['consumo_pct'])}</td><td class='num'>{a['U']['de_cada_100']:.0f}</td><td class='num'>{a['S']['de_cada_100']:.0f}</td></tr>"
    ast = '*' if c['cuidado'] is None else ''
    t2 += f"<tr><td>{NOME[p['iso']]} ({p['ano']})</td><td class='num'>{din(c['total'], p['moeda'])}{ast}</td><td class='num'>{pc(c['pct'])}</td><td class='num'>{din(c['hoje'], p['moeda'])}</td><td class='num'>{din(c['retorno'], p['moeda'])}{ast}</td></tr>"
rho = f"{C['rho']:.2f}".replace('.', ',')
fig = re.sub(r' data-(i18n|max)="[^"]*"', '', fig)
html = f'''<!DOCTYPE html>
<html lang="pt"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><meta name="robots" content="noindex">
<title>RASCUNHO · URSS: Unidade de Reprodução Social Sustentável | AINU.Systems</title>
<meta name="description" content="URSS, Unidade de Reprodução Social Sustentável: unidade econômica em si, que se autoalimenta perpetuando o ciclo geracional. Conceito, coortes, configurações e dados de quatro países.">
<style>{css}
.ciclo {{ max-width:480px; }}
.g {{ border-top:3px solid #1baf7a !important; }} .e {{ border-top:3px solid #2a78d6 !important; }} .i {{ border-top:3px solid #4a3aa7 !important; }}
.trio small {{ color:var(--ink-soft); font-weight:400; display:block; font-size:.8rem; }}
</style></head>
<body>
<nav><a class="nav-logo" href="../index.html">AINU.SYSTEMS</a><div class="nav-right"><a href="../indice-narayama/index.html">N*</a><a href="../circularidade/index.html">Circularidade</a><a href="en/index.html" hreflang="en" lang="en">Read in English</a></div></nav>
<main><article>
<p class="eyebrow">AINU.Systems · Conceito</p>
<h1>URSS</h1>
<p class="lead">Unidade de Reprodução Social Sustentável</p>
{fig}
<p class="destaque">Uma URSS é uma unidade econômica em si, que se autoalimenta perpetuando o ciclo geracional.</p>
<p class="sub">Filhos não são gastos, são um investimento que garante empregos correntes e o sustento dos futuros idosos e devem dar aos seus estruturadores retorno desse esforço.</p>

<h2>O que é</h2>
<p>Aliança funcional responsável pela formação de capital humano ao longo de aproximadamente cinquenta anos, por meio da reprodução biológica ou adotiva, educação, cuidado, transmissão cultural e preparação da próxima geração.</p>
<p>Não é instituição pública, não é delegável ao Estado e não é reproduzível por mercado — é a célula básica de formação humana que precede e sustenta todas as demais estruturas econômicas e políticas. Unidade econômica e ativo civilizacional primário — não beneficiária de política social.</p>

<h2>As três gerações do ciclo</h2>
<div class="trio"><div class="g"><h3>Descendentes<small>0 a 25 anos</small></h3><p>As futuras gerações, que recebem os investimentos educacionais, culturais e relacionais necessários à manutenção da civilização.</p></div>
<div class="e"><h3>Estruturadores<small>25 a 65 anos</small></h3><p>“Motor duplo”: produzem o presente (trabalho) e produzem o futuro (filhos).</p></div>
<div class="i"><h3>Ascendentes<small>65 anos ou mais</small></h3><p>A renda, a assistência e o cuidado do ascendente dependem do trabalho e da produção das gerações em atividade.</p></div></div>
<p class="nota">As idades são a referência da tese; os cortes exatos variam com o perfil de cada país.</p>

<h2>O que a URSS forma</h2>
<div class="par"><div class="e"><h3>Na família: Capital Humano Relacional</h3><p>Conjunto de competências sociais, emocionais, éticas, educacionais e culturais transmitidas ao longo das gerações. Essa formação só ocorre através do vínculo contínuo e próximo entre pai/mãe e filho. Remuneração zero.</p></div>
<div style="border-top:3px solid #b9c4ce"><h3>Na escola: Capital Humano Formal</h3><p>Capital humano produzido por instituições de ensino formal (escolas, universidades, cursos técnicos). Transmissão de conteúdo e habilidades técnicas por profissionais remunerados.</p></div></div>

<h2>As três configurações</h2>
<div class="trio"><div class="g"><h3>Padrão</h3><p>O casal que participa do ciclo reprodutivo e forma seus descendentes; há continuidade quando a geração formada ingressa no ciclo reprodutivo.</p></div>
<div class="e"><h3>Adaptada</h3><p>Desde a origem não reproduz integralmente o padrão biológico; acolhe, cuida, forma e transmite. Somente o ingresso dos descendentes formados no ciclo padrão retoma a continuidade.</p></div>
<div class="i"><h3>Recombinada</h3><p>Originalmente padrão, sofre ruptura e rearranja-se; recompõe cuidado, renda, formação e vínculos, mas a recomposição não restaura a reprodução.</p></div></div>

<h2>Quem cria filhos entrega mais. Quanto volta?</h2>
<p>Os Estruturadores que criam filhos suportam diretamente os custos de renda, tempo, cuidado e oportunidades; os descendentes formados integram a base produtiva e contributiva de toda a sociedade.</p>
<div class="tw"><table><thead><tr><th rowspan="2">País (ano)</th><th colspan="3">A URSS com filhos é, ganha e fica com</th><th colspan="2">De cada 100 que ganha, vai a filhos, jovens e idosos</th></tr><tr><th>das pessoas</th><th>da renda do trabalho</th><th>do consumo</th><th>URSS com filhos</th><th>adulto sem filhos</th></tr></thead><tbody>{t1}</tbody></table></div>
<p class="nota">Dinheiro da família e impostos. Divisão com e sem filhos simulada.</p>

<h2>O retorno devido a quem forma</h2>
<p>Sem compensação durante a vida produtiva, a sustentação de quem não formou descendentes recai sobre os descendentes formados por outras URSS: é transferência de encargo, que sobrecarrega e penaliza quem já pagou o custo de formar a geração seguinte.</p>
<div class="tw"><table><thead><tr><th>País (ano)</th><th>O casal põe nos filhos, por ano</th><th>Parte da renda do casal</th><th>Hoje recebe em dinheiro para a família</th><th>Retorno de simetria</th></tr></thead><tbody>{t2}</tbody></table></div>
<p class="nota">Casal de Estruturadores com a fecundidade do país, por ano. Retorno de simetria: {rho} do que o casal põe, a devolver pelo Estado. mi = milhões; n/d = não disponível. * Só o dinheiro; o cuidado sem pagamento não está disponível. <a href="../contribuicao/index.html">Ver a conta completa e as fontes</a></p>

<h2>Pacto Ético-Geracional</h2>
<p>Cada geração reconhece que recebeu investimento massivo da geração anterior e tem obrigação ética de:</p>
<ul><li>investir na próxima geração;</li><li>cuidar da geração que a precedeu;</li><li>transmitir saber e valores acumulados.</li></ul>
<p>O ciclo se completa com o nascimento, a formação e o ingresso dos descendentes no ciclo reprodutivo. É o critério de sustentabilidade geracional; a TFT de 2,1 é o parâmetro de reposição do conjunto das URSS.</p>

<h2>Para saber mais</h2>
<ul><li><a href="https://ainu.systems/papers/emprego-nascera/">Paper 3: O emprego que nascerá (URSS e retorno do investimento parental)</a></li>
<li><a href="../circularidade/index.html">Circularidade: economia e ecologia são um mesmo ciclo</a></li><li><a href="../indice-narayama/index.html">Índice de Narayama (N*)</a></li></ul>
</article></main>
<footer><p>Itiberê L. G. C. Muarrek · AINU.Systems Research (pesquisa independente) · 20/12/2026. <a href="../index.html">← Voltar à página inicial</a></p></footer>
</body></html>'''
gravar(SAIDA / 'urss' / 'index.html', html, encoding='utf-8'); print(len(html))
