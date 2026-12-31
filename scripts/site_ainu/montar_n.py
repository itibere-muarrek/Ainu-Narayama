"""Página interna do N* (desenho do autor, 20/12/2026), no modelo das páginas da circularidade e da URSS. Textos: página /indice-narayama/ atual e
glossário da tese (EcoPol v20.8). Números: n_index_2024.csv, rank-data e pg-data da home publicada."""
import os, csv, json, re
from pathlib import Path
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[1]; FONTE = RAIZ / 'site_ainu'; SAIDA = Path(os.environ['SITE_AINU_BUILD'])  # pasta temporária do montar_site.py
def gravar(p, txt, encoding='utf-8'):
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(txt, encoding=encoding)
ler = lambda p: p.read_text(encoding='utf-8')
css = re.search(r'<style>(.*?)</style>', ler(SAIDA / 'circularidade' / 'index.html'), re.S).group(1)
fig = re.search(r"SVG_N = '''(.*?)'''", ler(AQUI / 'montar_home.py'), re.S).group(1).replace('<svg ', '<svg class="ciclo" ', 1)
home = ler(FONTE / 'home_base.html'); dado = lambda i: json.loads(re.search(rf'id="{i}">(.*?)</script>', home, re.S).group(1))
NOME = {p['iso']: p['nome'] for p in dado('rank-data')['paises']}
import sys; sys.path.insert(0, str(RAIZ)); from src.registro_n import como_linhas; from src.i18n_reino_unido import nota
L = sorted(como_linhas(), key=lambda r: -float(r['n_estrela']))  # registro único do N* (data/publicado/n_estrela.json)
assert len(L) == 33 and all(r['codigo'] in NOME for r in L)
v = lambda x, c=2: f'{float(x):.{c}f}'.replace('.', ',')
far = lambda x: x.replace('-', '−') if x and x.lower() != 'nan' else 's/d'
Z = [('Colapso de Narayama (PEC)', 'menos de 0,71', '#f5c2c7', 'Limite crítico a partir do qual o declínio demográfico, a pressão fiscal e a deterioração institucional passam a reforçar-se mutuamente.'),
 ('Tensão Acelerada', '0,71 a 0,90', '#ffdba8', 'Envelhecimento acelerado, com a janela de reversibilidade ainda aberta, mas com urgência crescente de intervenção.'),
 ('Ponto de Equilíbrio Autossustentável (PEA)', '0,90 a 1,40', '#cfe2ff', 'Faixa de estabilidade na qual a sociedade ainda mantém condições de adaptação e recuperação demográfica.'),
 ('Tensão Populacional', '1,40 a 2,00', '#fff3cd', 'Estrutura etária ainda jovem e crescimento populacional acelerado, mas dentro da capacidade de absorção do sistema.'),
 ('Saturação por Excesso de Contingente (PEEC)', '2,00 ou mais', '#ffd60a', 'Contingente juvenil crescendo mais rápido do que a capacidade do sistema de educá-lo e integrá-lo economicamente.')]
zonas = ''; soma = 0
for nome, faixa, cor, txt in Z:
    ps = [r for r in L if r['status'] == nome]; soma += len(ps)
    zonas += f'<div class="zona" style="border-left-color:{cor}"><h3>{nome}<small>{faixa}</small></h3><p>{txt}</p><p class="paises">' + ''.join(f'<span style="background:{cor}">{NOME[r["codigo"]]} <b>{v(r["n_estrela"])}</b></span>' for r in reversed(ps)) + '</p></div>'
assert soma == 33
tab = ''.join(f'<tr><td>{NOME[r["codigo"]]}</td><td class="num">{v(r["n_estrela"])}</td><td class="num">{v(r["ngii_obs"])}</td><td class="num">{v(r["fator_geracional"])}</td><td class="num">{far(r["farol"])}</td></tr>' for r in L)
sd = sum(far(r['farol']) == 's/d' for r in L)
P = dado('pg-data')['paises']; tempo = ''
for p in P:
    tempo += f'<tr><td>{NOME[p["iso"]]}</td><td class="num">{v(p["tfr"])}</td>' + ''.join(f'<td class="num">{v(r["E"],1)}</td>' for r in p['hoje']) + f'<td class="num">{v(p["hoje"][0]["e_por_a"])} → {v(p["hoje"][-1]["e_por_a"])}</td></tr>'
bra = next(r for r in L if r['codigo'] == 'BRA')
print('BRA', bra['ngii_obs'], bra['fator_geracional'], bra['n_estrela'], '| s/d', sd)
fig = re.sub(r' data-(i18n|max)="[^"]*"', '', fig)
html = f'''<!DOCTYPE html>
<html lang="pt"><head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><meta name="robots" content="noindex">
<title>RASCUNHO · Índice de Narayama (N*): 33 países | AINU.Systems</title>
<meta name="description" content="Índice de Narayama (N*): o que mede, como se lê, as cinco zonas e os valores de 33 países.">
<style>{css}
.ciclo {{ max-width:480px; margin-bottom:.4rem; }}
.zona {{ background:var(--white); border:1px solid var(--divider); border-left:8px solid; border-radius:6px; padding:.8rem 1rem; margin:.6rem 0; }}
.zona h3 {{ margin:0; font-size:1rem; }} .zona h3 small {{ font-weight:500; color:var(--ink-soft); margin-left:.6rem; white-space:nowrap; }} .zona p {{ margin:.3rem 0 0; font-size:.9rem; line-height:1.5; }}
.paises {{ display:flex; flex-wrap:wrap; gap:.35rem; }} .zona .paises {{ margin-top:.6rem; }} .paises span {{ font-size:.8rem; color:var(--ink); padding:.1rem .5rem; border-radius:4px; }}
details {{ margin:1rem 0; }} summary {{ cursor:pointer; color:var(--sky); font-weight:600; }}
</style></head>
<body>
<nav><a class="nav-logo" href="../index.html">AINU.SYSTEMS</a><div class="nav-right"><a href="../urss/index.html">URSS</a><a href="../circularidade/index.html">Circularidade</a><a href="en/index.html" hreflang="en" lang="en">Read in English</a></div></nav>
<main><article>
<p class="eyebrow">AINU.Systems · Conceito</p>
<h1>N*</h1>
<p class="lead">Índice de Narayama</p>
{fig}
<p class="destaque">Um país que não oferece condições de reprodução no nível mínimo de reposição sobreviverá por quanto tempo?</p>
<p class="sub">De 0,90 a 1,40 há equilíbrio. Abaixo, a base geracional encolhe; acima, cresce além do que a sociedade consegue absorver.</p>

<h2>O que é</h2>
<p>O N* mede se uma sociedade renova suas gerações. Combina a razão entre quem forma o futuro e quem já cumpriu o ciclo, os nascimentos frente às mortes e a variação da fecundidade em 25 anos.</p>
<p>O nome vem do Dilema de Narayama: processo civilizacional pelo qual uma sociedade passa a consumir recursos, atenção política e capacidade produtiva em ritmo superior à sua capacidade de formar as gerações responsáveis por sustentar seu futuro.</p>

<h2>Por quanto tempo?</h2>
<p>Com a tendência mantida, quantas pessoas em idade de contribuir restam em cada ciclo de 25 anos, em milhões:</p>
<div class="tw"><table><thead><tr><th>País</th><th>Filhos por mulher, 2024</th><th>2024</th><th>2049</th><th>2074</th><th>2099</th><th>Contribuintes por aposentado, 2024 → 2099</th></tr></thead><tbody>{tempo}</tbody></table></div>
<p class="nota">Reposição: 2,1 filhos por mulher. Tendência mantida: os filhos por mulher seguem a queda medida desde o ponto mais alto entre 1999 e 2024, no mesmo ritmo; idades e mortalidade de 2024, sem migração. Cenário simulado, não é previsão. <a href="../pressao/index.html">Ver a conta completa: pressão entre gerações</a></p>

<h2>As três perguntas do N*</h2>
<div class="trio"><div class="g"><h3>Quem forma o futuro?</h3><p>Quantos jovens (coorte formadora) existem para cada idoso (coorte do topo).</p></div>
<div class="g"><h3>Nasce mais do que morre?</h3><p>Quantos nascimentos ocorrem para cada morte.</p></div>
<div class="g"><h3>Melhora ou piora?</h3><p>Se a fecundidade de hoje está melhor ou pior do que a de uma geração atrás.</p></div></div>
<p class="formula">N* = √(NGII_Obs × Fator_Geracional)<br>NGII_Obs = (Pop_Base / Pop_Topo) × (Nascimentos / Óbitos)<br>Fator_Geracional = TFT(t) / TFT(t − 25)</p>
<p><strong>Exemplo, Brasil 2024:</strong> NGII_Obs {v(bra['ngii_obs'])} × Fator_Geracional {v(bra['fator_geracional'])}; a raiz quadrada do produto dá N* = {v(bra['n_estrela'])}. N* = 1 é o ponto fixo da reposição.</p>

<h2>As cinco zonas e os 33 países</h2>
{zonas}
<p class="nota">Valor observado em 2024 (N*_Obs), sem ajustes. As zonas são provisórias: a ordenação dos países é estável, mas a zona de vários deles muda com pequenas escolhas de especificação (teste F4).</p>

<h2>Farol: para onde vão os recursos</h2>
<p>O Farol informa se o presente institucional está reforçando (+) ou revertendo (−) o destino projetado pela demografia. Não altera o valor do N*.</p>
<div class="trio"><div class="bom"><h3>+</h3><p>A sociedade prioriza o investimento na coorte formadora.</p></div><div class="meio"><h3>n</h3><p>Equilíbrio entre a coorte formadora e a idosa.</p></div><div class="ruim"><h3>−</h3><p>Pressão gerontocrática predominante.</p></div></div>
<details><summary>Ver a tabela completa dos 33 países</summary>
<div class="tw"><table><thead><tr><th>País</th><th>N*_Obs</th><th>NGII_Obs</th><th>Fator_Geracional</th><th>Farol</th></tr></thead><tbody>{tab}</tbody></table></div>
<p class="nota">s/d: sem perfil NTA para o cálculo ({sd} países).</p></details>
<p class="nota">Fontes: UN World Population Prospects 2024, variante média; National Transfer Accounts. <a href="https://github.com/itibere-muarrek/Ainu-Narayama/blob/main/data/publicado/n_estrela.csv">Dados (CSV)</a> · <a href="https://github.com/itibere-muarrek/Ainu-Narayama/blob/main/docs/testes_pqdf_n_estrela.md">Testes do protocolo PQDF-N*</a></p>
<p class="nota">{nota('pt')}</p>

<h2>Para saber mais</h2>
<ul><li><a href="https://ainu.systems/papers/indice-narayama/">Paper 2: Por que o Índice Narayama?</a></li>
<li><a href="../urss/index.html">URSS: Unidade de Reprodução Social Sustentável</a></li><li><a href="../circularidade/index.html">Circularidade: economia e ecologia são um mesmo ciclo</a></li><li><a href="../framework/index.html">Framework Narayama: os cinco pilares</a></li></ul>
</article></main>
<footer><p>Itiberê L. G. C. Muarrek · AINU.Systems Research (pesquisa independente) · 31/12/2026. <a href="../index.html">← Voltar à página inicial</a></p></footer>
</body></html>'''
html = html.replace('class="g"', 'style="border-top:3px solid #1B6CA8"')
gravar(SAIDA / 'indice-narayama' / 'index.html', html, encoding='utf-8'); print(len(html))
