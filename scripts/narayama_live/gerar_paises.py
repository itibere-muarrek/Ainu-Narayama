"""
narayama.live: uma página por país (33) e a página com todos, geradas do registro único do N* (data/publicado/n_estrela.json).

Cada página: N* de 2024 e zona; série observada de 1990 a 2024 (data/processed/n_index_historico.csv; os quatro do Reino Unido, desde 2010); cenários a cada 25 anos
(tendência mantida × volta a 2,1 em 25 anos, regra do autor de 29/12/2026, os números da home: home/dados.json); como o N* se forma; farol institucional;
dados do país em CSV. Textos em 9 idiomas (troca no navegador, como na home); números no formato de cada idioma.

Grava também data/publicado/n_estrela_cenarios.csv (os cenários publicados). Idempotente.
Uso: python scripts/narayama_live/gerar_paises.py
"""

import csv
import html
import io
import json
import re
import sys
import unicodedata
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))
from src.i18n import NOMES_PAISES, ZONAS  # noqa: E402
from src.i18n_reino_unido import FONTES, marcado, nota  # noqa: E402
from src.registro_n import carregar, historico  # noqa: E402
sys.path.insert(0, str(Path(__file__).parent))
import tendencia_mantida as tm  # noqa: E402

SITE = RAIZ / "landing" / "narayama-live"
BASE_URL = "https://narayama.live"
CSV_TODOS = "https://github.com/itibere-muarrek/Ainu-Narayama/blob/main/data/publicado/n_estrela.csv"
CENARIOS = RAIZ / "data" / "publicado" / "n_estrela_cenarios.csv"
IDIOMAS = ["pt", "en", "es", "fr", "it", "zh", "ja", "ko", "fi"]
BANDEIRA = {"pt": "🇧🇷 PT", "en": "🇬🇧 EN", "es": "🇪🇸 ES", "fr": "🇫🇷 FR", "it": "🇮🇹 IT", "zh": "🇨🇳 ZH", "ja": "🇯🇵 JA", "ko": "🇰🇷 KO", "fi": "🇫🇮 FI"}
COR = {"PEEC": "#ffd60a", "TP": "#fff3cd", "PEA": "#cfe2ff", "TA": "#ffdba8", "PEC": "#f5c2c7"}
FAIXA = {"PEC": (0, 0.7071), "TA": (0.7071, 0.9), "PEA": (0.9, 1.4), "TP": (1.4, 2.0), "PEEC": (2.0, 99)}
ZKEY = {"PEEC": "zone_peec", "TP": "zone_tp", "PEA": "zone_pea", "TA": "zone_ta", "PEC": "zone_pec"}

# textos novos (os demais vêm do dicionário da home do narayama.live)
ONU = ["ONU, World Population Prospects 2024; National Transfer Accounts", "UN, World Population Prospects 2024; National Transfer Accounts", "ONU, World Population Prospects 2024; National Transfer Accounts",
       "ONU, World Population Prospects 2024 ; National Transfer Accounts", "ONU, World Population Prospects 2024; National Transfer Accounts", "联合国《世界人口展望2024》；国民转移账户", "国連「世界人口推計2024」、国民移転勘定",
       "유엔 세계인구전망 2024, 국민이전계정", "YK, World Population Prospects 2024; National Transfer Accounts"]  # trecho das fontes trocado nos quatro países do Reino Unido
T = {
    "todos": ["Todos os 33 países", "All 33 countries", "Los 33 países", "Les 33 pays", "Tutti i 33 paesi", "全部33个国家", "全33か国", "33개국 전체", "Kaikki 33 maata"],
    "inicio": ["Início", "Home", "Inicio", "Accueil", "Home", "首页", "ホーム", "홈", "Etusivu"],
    "zona_lbl": ["Zona em 2024", "Zone in 2024", "Zona en 2024", "Zone en 2024", "Zona nel 2024", "2024年所处区间", "2024年のゾーン", "2024년 구간", "Vyöhyke 2024"],
    "serie_t": ["O N* de 1990 a 2024", "N* from 1990 to 2024", "El N* de 1990 a 2024", "Le N* de 1990 à 2024", "Il N* dal 1990 al 2024",
                "1990—2024年的N*", "1990〜2024年のN*", "1990~2024년 N*", "N* vuosina 1990–2024"],
    "serie_n": ["Valores observados; ao fundo, as faixas das cinco zonas.", "Observed values; the five zone bands in the background.",
                "Valores observados; al fondo, las franjas de las cinco zonas.", "Valeurs observées ; en fond, les bandes des cinq zones.",
                "Valori osservati; sullo sfondo, le fasce delle cinque zone.", "观测值；背景为五个区间的范围。", "観測値。背景は5つのゾーンの範囲。",
                "관측값이며, 배경은 다섯 구간의 범위입니다.", "Havaitut arvot; taustalla viiden vyöhykkeen rajat."],
    "cen_t": ["E se a fecundidade chegar a 2,1?", "What if fertility reaches 2.1?", "¿Y si la fecundidad llega a 2,1?", "Et si la fécondité atteint 2,1 ?",
              "E se la fecondità arriva a 2,1?", "如果生育率达到2.1？", "出生率が2.1に達したら？", "출산율이 2.1에 도달하면?", "Entä jos hedelmällisyys nousee 2,1:een?"],
    "cen_sub": tm.CEN_SUB,
    "par": tm.PAR,
    "col_ano": ["Ano", "Year", "Año", "Année", "Anno", "年份", "年", "연도", "Vuosi"],
    "col_tend": tm.COL_TEND,
    "col_meta": ["Fecundidade a 2,1", "Fertility at 2.1", "Fecundidad a 2,1", "Fécondité à 2,1", "Fecondità a 2,1", "生育率2.1", "出生率2.1", "출산율 2.1", "Hedelmällisyys 2,1"],
    "lbl_tfr": ["Filhos por mulher", "Children per woman", "Hijos por mujer", "Enfants par femme", "Figli per donna", "每名妇女子女数", "女性1人あたりの子ども数", "여성 1인당 자녀 수", "Lapsia naista kohden"],
    "lbl_ae": ["Ascendentes por Estruturador", "Ascendants per Structurer", "Ascendentes por Estructurador", "Ascendants par Structurateur",
               "Ascendenti per Strutturatore", "长辈一代与育成一代之比", "高齢世代と形成世代の比", "윗세대 대 형성세대 비율", "Vanhempi sukupolvi rakentajaa kohden"],
    "comp_t": ["Como o N* se forma", "How N* is built", "Cómo se forma el N*", "Comment se forme le N*", "Come si forma il N*", "N*如何构成", "N*の構成", "N*의 구성", "Miten N* muodostuu"],
    "c_ngii": ["NGII_Obs: base ÷ topo × nascimentos ÷ óbitos", "NGII_Obs: base ÷ top × births ÷ deaths", "NGII_Obs: base ÷ cima × nacimientos ÷ defunciones",
               "NGII_Obs : base ÷ sommet × naissances ÷ décès", "NGII_Obs: base ÷ vertice × nascite ÷ decessi", "NGII_Obs：底部 ÷ 顶部 × 出生 ÷ 死亡",
               "NGII_Obs：底辺 ÷ 頂上 × 出生 ÷ 死亡", "NGII_Obs: 기저 ÷ 정점 × 출생 ÷ 사망", "NGII_Obs: pohja ÷ huippu × syntyneet ÷ kuolleet"],
    "c_fg": ["Fator Geracional: fecundidade de hoje ÷ de 25 anos atrás", "Generational Factor: fertility today ÷ 25 years ago", "Factor Generacional: fecundidad de hoy ÷ de hace 25 años",
             "Facteur générationnel : fécondité actuelle ÷ il y a 25 ans", "Fattore generazionale: fecondità di oggi ÷ di 25 anni fa", "代际因子：当前生育率 ÷ 25年前",
             "世代因子：現在の出生率 ÷ 25年前", "세대 계수: 현재 출산율 ÷ 25년 전", "Sukupolvikerroin: nykyinen hedelmällisyys ÷ 25 vuotta sitten"],
    "c_cortes": ["Cortes de idade: Descendentes de 0 a {a} anos; Ascendentes a partir de {b}", "Age cut-offs: Descendants 0 to {a}; Ascendants from {b}",
                 "Cortes de edad: Descendientes de 0 a {a} años; Ascendentes desde {b}", "Seuils d'âge : Descendants de 0 à {a} ans ; Ascendants à partir de {b}",
                 "Soglie d'età: Discendenti da 0 a {a} anni; Ascendenti da {b}", "年龄切分：后代 0—{a} 岁；长辈 {b} 岁及以上", "年齢区分：子孫世代 0〜{a}歳、高齢世代 {b}歳以上",
                 "연령 구분: 후손 세대 0~{a}세, 윗세대 {b}세 이상", "Ikärajat: jälkeläiset 0–{a} v.; vanhempi sukupolvi {b} v. alkaen"],
    "c_pop": ["População em 2024 (milhões)", "Population in 2024 (millions)", "Población en 2024 (millones)", "Population en 2024 (millions)", "Popolazione nel 2024 (milioni)",
              "2024年人口（百万）", "2024年の人口（百万人）", "2024년 인구(백만 명)", "Väkiluku 2024 (miljoonaa)"],
    "farol_t": ["Farol institucional", "Institutional beacon", "Faro institucional", "Phare institutionnel", "Faro istituzionale", "制度灯塔", "制度の灯台", "제도 등대", "Institutionaalinen majakka"],
    "farol_txt": ["Fator Alocativo = consumo de 0 a 25 anos ÷ consumo de 65 anos ou mais (NTA). + acima de 1,10; n de 0,90 a 1,10; − abaixo de 0,90.",
                  "Allocative Factor = consumption at ages 0–25 ÷ consumption at 65+ (NTA). + above 1.10; n from 0.90 to 1.10; − below 0.90.",
                  "Factor Asignativo = consumo de 0 a 25 años ÷ consumo de 65 o más (NTA). + por encima de 1,10; n de 0,90 a 1,10; − por debajo de 0,90.",
                  "Facteur allocatif = consommation de 0 à 25 ans ÷ consommation à 65 ans et plus (NTA). + au-dessus de 1,10 ; n de 0,90 à 1,10 ; − en dessous de 0,90.",
                  "Fattore allocativo = consumo da 0 a 25 anni ÷ consumo a 65 anni e oltre (NTA). + sopra 1,10; n da 0,90 a 1,10; − sotto 0,90.",
                  "配置因子 = 0—25岁消费 ÷ 65岁及以上消费（NTA）。高于1.10为 +；0.90—1.10为 n；低于0.90为 −。",
                  "配分因子 = 0〜25歳の消費 ÷ 65歳以上の消費（NTA）。1.10超は +、0.90〜1.10は n、0.90未満は −。",
                  "배분 계수 = 0~25세 소비 ÷ 65세 이상 소비(NTA). 1.10 초과 +, 0.90~1.10 n, 0.90 미만 −.",
                  "Allokaatiokerroin = kulutus 0–25 v. ÷ kulutus 65+ v. (NTA). + yli 1,10; n 0,90–1,10; − alle 0,90."],
    "farol_sd": ["Perfil de consumo por idade em levantamento para este país.", "Age profile of consumption being gathered for this country.",
                 "Perfil de consumo por edad en recopilación para este país.", "Profil de consommation par âge en cours de collecte pour ce pays.",
                 "Profilo di consumo per età in raccolta per questo paese.", "该国按年龄的消费概况正在收集中。", "この国の年齢別消費プロファイルは収集中です。",
                 "이 나라의 연령별 소비 프로필은 수집 중입니다.", "Maan ikäkohtaista kulutusprofiilia kerätään."],
    "dl_t": ["Dados", "Data", "Datos", "Données", "Dati", "数据", "データ", "데이터", "Tiedot"],
    "dl_pais": ["Baixar os dados deste país (CSV)", "Download this country's data (CSV)", "Descargar los datos de este país (CSV)", "Télécharger les données de ce pays (CSV)",
                "Scarica i dati di questo paese (CSV)", "下载该国数据（CSV）", "この国のデータをダウンロード（CSV）", "이 나라 데이터 다운로드(CSV)", "Lataa maan tiedot (CSV)"],
    "dl_todos": ["Todos os países (CSV)", "All countries (CSV)", "Todos los países (CSV)", "Tous les pays (CSV)", "Tutti i paesi (CSV)", "全部国家（CSV）", "全ての国（CSV）", "모든 나라(CSV)", "Kaikki maat (CSV)"],
    "fonte": ["Fontes: ONU, World Population Prospects 2024; National Transfer Accounts. Cálculo: AINU.Systems. Atualizado em {d}.",
              "Sources: UN, World Population Prospects 2024; National Transfer Accounts. Computation: AINU.Systems. Updated {d}.",
              "Fuentes: ONU, World Population Prospects 2024; National Transfer Accounts. Cálculo: AINU.Systems. Actualizado el {d}.",
              "Sources : ONU, World Population Prospects 2024 ; National Transfer Accounts. Calcul : AINU.Systems. Mis à jour le {d}.",
              "Fonti: ONU, World Population Prospects 2024; National Transfer Accounts. Calcolo: AINU.Systems. Aggiornato il {d}.",
              "来源：联合国《世界人口展望2024》；国民转移账户。计算：AINU.Systems。更新于{d}。",
              "出典：国連「世界人口推計2024」、国民移転勘定。計算：AINU.Systems。{d}更新。",
              "출처: 유엔 세계인구전망 2024, 국민이전계정. 계산: AINU.Systems. {d} 업데이트.",
              "Lähteet: YK, World Population Prospects 2024; National Transfer Accounts. Laskenta: AINU.Systems. Päivitetty {d}."],
    "idx_t": ["Os 33 países no Índice de Narayama", "The 33 countries in the Narayama Index", "Los 33 países en el Índice de Narayama", "Les 33 pays de l'Indice de Narayama",
              "I 33 paesi nell'Indice di Narayama", "楢山指数中的33个国家", "楢山指数の33か国", "나라야마 지수의 33개국", "Narayama-indeksin 33 maata"],
    "idx_sub": ["Em ordem do N* de 2024. Cada país tem a sua página: a série desde 1990, os cenários e os dados.",
                "Ordered by 2024 N*. Each country has its own page: the series since 1990, the scenarios and the data.",
                "En orden del N* de 2024. Cada país tiene su página: la serie desde 1990, los escenarios y los datos.",
                "Par ordre du N* de 2024. Chaque pays a sa page : la série depuis 1990, les scénarios et les données.",
                "In ordine di N* 2024. Ogni paese ha la sua pagina: la serie dal 1990, gli scenari e i dati.",
                "按2024年N*排序。每个国家都有自己的页面：1990年以来的序列、情景和数据。",
                "2024年のN*の順。各国のページに1990年以降の推移、シナリオ、データがあります。",
                "2024년 N* 순서입니다. 나라마다 1990년 이후 추이, 시나리오, 데이터를 담은 페이지가 있습니다.",
                "Vuoden 2024 N*:n mukaisessa järjestyksessä. Jokaisella maalla on oma sivunsa: sarja vuodesta 1990, skenaariot ja tiedot."],
    "col_pais": ["País", "Country", "País", "Pays", "Paese", "国家", "国", "나라", "Maa"],
    "col_zona": ["Zona", "Zone", "Zona", "Zone", "Zona", "区间", "ゾーン", "구간", "Vyöhyke"],
    "col_farol": ["Farol", "Beacon", "Faro", "Phare", "Faro", "灯塔", "灯台", "등대", "Majakka"],
    "ver_pais": ["Ver a página do país", "Country page", "Ver la página del país", "Voir la page du pays", "Pagina del paese", "查看国家页面", "国のページ", "나라 페이지", "Maan sivu"],
}
REUSO = ["hero_eyebrow", "n_read", "n_l1", "n_l2", "n_foot_desc", "n_foot_ainu", "review_invite", "ai_translation_note"] + list(ZKEY.values())


def slug(nome: str) -> str:
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def dicionario_home() -> dict:
    """Textos comuns do site nos 9 idiomas (desde 29/12/2026, em home/textos_base.json; antes, no dicionário da home)."""
    d = json.loads((Path(__file__).resolve().parent / "home" / "textos_base.json").read_text(encoding="utf-8"))
    return {l: {k: d[l][k] for k in REUSO} for l in IDIOMAS}


def data_fmt(iso: str, lang: str) -> str:
    a, m, d = (int(x) for x in iso.split("-"))
    mes = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m - 1]
    return {"en": f"{d} {mes} {a}", "fi": f"{d}.{m}.{a}", "ja": f"{a}年{m}月{d}日", "zh": f"{a}年{m}月{d}日", "ko": f"{a}년 {m}월 {d}일"}.get(lang, f"{d:02d}/{m:02d}/{a}")


def num(v: float, casas: int = 2, cls: str = "") -> str:
    """Número formatado no idioma pelo navegador; o texto inicial é o formato pt."""
    pt = f"{v:,.{casas}f}".translate(str.maketrans(",.", ".,"))
    return f'<span class="num{(" " + cls) if cls else ""}" data-n="{v}" data-d="{casas}">{pt}</span>'


def svg_serie(h: pd.DataFrame, lab: str) -> str:
    W, H, L, R, TP, B = 640, 250, 40, 16, 14, 28
    ymax = max(2.2, float(h.n_estrela.max()) * 1.1); anos = list(h.ano)
    x = lambda a: L + (a - anos[0]) / (anos[-1] - anos[0]) * (W - L - R); y = lambda v: TP + (1 - v / ymax) * (H - TP - B)
    g = []
    for z, (a, b) in FAIXA.items():
        if a >= ymax: continue
        g.append(f'<rect x="{L}" y="{y(min(b, ymax)):.1f}" width="{W - L - R}" height="{y(a) - y(min(b, ymax)):.1f}" fill="{COR[z]}" opacity=".55"/>')
    for t in [0, 0.5, 1, 1.5, 2] + ([3, 4, 5] if ymax > 3 else []):
        if t <= ymax: g.append(f'<text x="{L - 6}" y="{y(t) + 4:.1f}" class="ax" text-anchor="end" data-n="{t}" data-d="1">{str(t).replace(".", ",")}</text>')
    for a in anos: g.append(f'<text x="{x(a):.1f}" y="{H - 8}" class="ax" text-anchor="middle">{a}</text>')
    pts = " ".join(f"{x(a):.1f},{y(v):.1f}" for a, v in zip(anos, h.n_estrela))
    g.append(f'<polyline points="{pts}" fill="none" stroke="#0D1B2A" stroke-width="2.2"/>')
    for i, (a, v) in enumerate(zip(anos, h.n_estrela)):
        g.append(f'<circle cx="{x(a):.1f}" cy="{y(v):.1f}" r="4" fill="#1B6CA8" stroke="#fff" stroke-width="1.5"/>')
        if i in (0, len(anos) - 1) or i % 2 == 0:
            g.append(f'<text x="{x(a):.1f}" y="{y(v) - 9:.1f}" class="lb" text-anchor="middle" data-n="{v:.4f}" data-d="2">{f"{v:.2f}".replace(".", ",")}</text>')
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(lab)}">{"".join(g)}</svg>'


def svg_cenarios(c: pd.DataFrame, lab: str) -> str:
    W, H, L, R, TP, B = 640, 230, 40, 70, 14, 28
    t, m = c[c.cenario == "tendencia"].sort_values("ano"), c[c.cenario == "meta"].sort_values("ano")
    ymax = max(2.2, float(c.n_estrela.max()) * 1.12); anos = list(t.ano)
    x = lambda a: L + (a - anos[0]) / (anos[-1] - anos[0]) * (W - L - R); y = lambda v: TP + (1 - v / ymax) * (H - TP - B)
    g = [f'<rect x="{L}" y="{y(1.4):.1f}" width="{W - L - R}" height="{y(0.9) - y(1.4):.1f}" fill="{COR["PEA"]}" opacity=".6"/>']
    for v in [0, 0.5, 1, 1.5, 2] + ([3, 4, 5] if ymax > 3 else []):
        if v <= ymax: g.append(f'<text x="{L - 6}" y="{y(v) + 4:.1f}" class="ax" text-anchor="end" data-n="{v}" data-d="1">{str(v).replace(".", ",")}</text>')
    for a in anos: g.append(f'<text x="{x(a):.1f}" y="{H - 8}" class="ax" text-anchor="middle">{a}</text>')
    for d, cor, tr in ((t, "#8a96a3", "6 4"), (m, "#1B6CA8", "")):
        pts = " ".join(f"{x(a):.1f},{y(v):.1f}" for a, v in zip(d.ano, d.n_estrela))
        g.append(f'<polyline points="{pts}" fill="none" stroke="{cor}" stroke-width="2.4" stroke-dasharray="{tr}"/>')
        for a, v in zip(d.ano, d.n_estrela): g.append(f'<circle cx="{x(a):.1f}" cy="{y(v):.1f}" r="3.6" fill="{cor}"/>')
        v = float(d.n_estrela.iloc[-1]); g.append(f'<text x="{x(anos[-1]) + 8:.1f}" y="{y(v) + 4:.1f}" class="lb" fill="{cor}" data-n="{v:.4f}" data-d="2">{f"{v:.2f}".replace(".", ",")}</text>')
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(lab)}">{"".join(g)}</svg>'


CSS = """
:root{--ink:#0D1B2A;--ink-soft:#3D5166;--sky:#1B6CA8;--glow:#18C2ED;--paper:#F7F9FB;--divider:#D8E4EE;--white:#fff;
--f-display:'Cormorant Garamond',Georgia,serif;--f-body:'Inter',system-ui,sans-serif;--f-mono:'JetBrains Mono','Courier New',monospace}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--f-body);line-height:1.6}
nav{display:flex;justify-content:space-between;align-items:center;padding:.9rem 1.4rem;background:var(--white);border-bottom:1px solid var(--divider);position:sticky;top:0;z-index:5}
.nav-logo{font-family:var(--f-mono);letter-spacing:.18em;color:var(--ink);text-decoration:none;font-size:.85rem}
.nav-right{display:flex;gap:.9rem;align-items:center;font-size:.85rem}.nav-right a{color:var(--sky);text-decoration:none}
.lang-select{font:inherit;font-size:.8rem;border:1px solid var(--divider);border-radius:6px;padding:.25rem .4rem;background:var(--white)}
main{max-width:860px;margin:0 auto;padding:1.6rem 1.2rem 3rem}
.eyebrow{font-family:var(--f-mono);font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:var(--sky);margin:0}
h1{font-family:var(--f-display);font-weight:600;font-size:2.6rem;line-height:1.1;margin:.3rem 0 1rem}
h2{font-family:var(--f-display);font-weight:600;font-size:1.6rem;margin:2.2rem 0 .4rem}
.hero{display:flex;gap:1.4rem;align-items:center;flex-wrap:wrap}
.big{font-family:var(--f-mono);font-size:3.4rem;font-weight:500;line-height:1}
.badge{display:inline-block;padding:.45rem .9rem;border-radius:6px;font-weight:600;border:1px solid rgba(13,27,42,.15)}
.small{font-size:.82rem;color:var(--ink-soft)}.card{background:var(--white);border:1px solid var(--divider);border-radius:8px;padding:1rem 1.1rem;margin:.6rem 0}
svg{width:100%;height:auto;display:block}svg .ax{font:11px var(--f-body);fill:var(--ink-soft)}svg .lb{font:600 11px var(--f-mono);fill:var(--ink)}
table{border-collapse:collapse;width:100%;font-size:.9rem}th,td{padding:.45rem .5rem;border-bottom:1px solid var(--divider);text-align:left}
td.r,th.r{text-align:right}td.r{font-family:var(--f-mono)}th{font-size:.8rem;color:var(--ink-soft);font-weight:600}.leg{display:flex;gap:1.2rem;font-size:.82rem;color:var(--ink-soft);margin:.3rem 0}
.leg i{display:inline-block;width:22px;height:0;border-top:2.4px solid;vertical-align:middle;margin-right:.35rem}
.pn{display:flex;justify-content:space-between;gap:1rem;margin-top:2.4rem;font-size:.9rem}.pn a{color:var(--sky);text-decoration:none}
a{color:var(--sky)}footer{border-top:1px solid var(--divider);padding:1.4rem;text-align:center;font-size:.8rem;color:var(--ink-soft)}
.zdot{display:inline-block;width:.8rem;height:.8rem;border-radius:3px;margin-right:.45rem;vertical-align:-1px;border:1px solid rgba(13,27,42,.2)}
@media(max-width:600px){h1{font-size:2rem}.big{font-size:2.6rem}nav{padding:.7rem .9rem}.nav-right{gap:.6rem}.hide-m{display:none}}
"""

JS = """
function setLang(lang){document.documentElement.lang=lang;const t=TXT[lang]||TXT.en;
document.querySelectorAll('[data-i18n]').forEach(e=>{const k=e.getAttribute('data-i18n');if(t[k]!==undefined)e.innerHTML=t[k];});
document.querySelectorAll('[data-n]').forEach(e=>{const d=+e.dataset.d;e.textContent=new Intl.NumberFormat(lang,{minimumFractionDigits:d,maximumFractionDigits:d}).format(+e.dataset.n);});
localStorage.setItem('narayama_lang',lang);document.getElementById('langSelect').value=lang;}
(function(){const s=localStorage.getItem('narayama_lang'),b=navigator.language&&navigator.language.slice(0,2),q=new URLSearchParams(location.search).get('lang'),ok=Object.keys(TXT);
setLang(ok.includes(q)?q:ok.includes(s)?s:ok.includes(b)?b:'pt');})();
"""


def moldura(titulo, desc, canon, corpo, txt, ld=None):
    ops = "".join(f'<option value="{l}">{BANDEIRA[l]}</option>' for l in IDIOMAS)
    ldj = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    return f"""<!DOCTYPE html>
<html lang="pt">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}"><link rel="icon" type="image/png" href="/Narayama_icon.png">
<meta property="og:type" content="website"><meta property="og:url" content="{canon}"><meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(desc)}"><meta property="og:image" content="{BASE_URL}/og-image.jpg">
{ldj}
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Inter:wght@400;600&family=JetBrains+Mono:wght@500&display=swap" rel="stylesheet">
<style>{CSS}</style>
</head>
<body>
<nav><a class="nav-logo" href="/">NARAYAMA.LIVE</a><div class="nav-right"><a href="/paises/" data-i18n="todos">Todos os 33 países</a>
<select class="lang-select" id="langSelect" onchange="setLang(this.value)" aria-label="Select language">{ops}</select></div></nav>
<main>
{corpo}
</main>
<footer><p data-i18n="n_foot_desc">{html.escape(txt["pt"]["n_foot_desc"])}</p><p><a href="https://ainu.systems" data-i18n="n_foot_ainu">{html.escape(txt["pt"]["n_foot_ainu"])}</a></p>
<p class="small" data-i18n="review_invite">{txt["pt"]["review_invite"]}</p><p class="small" data-i18n="ai_translation_note">{html.escape(txt["pt"]["ai_translation_note"])}</p></footer>
<script>const TXT={json.dumps(txt, ensure_ascii=False)};{JS}</script>
<script data-goatcounter="https://narayama.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""


def main() -> None:
    reg = carregar(); P = reg["paises"]; home = dicionario_home(); atual = reg["atualizado_em"]
    hist = historico()
    casa = tm.dados()
    cen = pd.DataFrame([(i, c, l[0], *l[k:k + 3]) for i, q in casa.items() for c, k in (("tendencia", 1), ("meta", 4)) for l in q["ciclo"]], columns=["pais", "cenario", "ano", "tfr", "n_estrela", "A_E"])
    cen = cen.sort_values(["pais", "cenario", "ano"])
    CENARIOS.parent.mkdir(parents=True, exist_ok=True)
    cen.rename(columns={"pais": "iso"}).round(4).to_csv(CENARIOS, index=False)
    slugs = {p["iso"]: slug(p["nome"]) for p in P}
    base_txt = {l: {**home[l], **{k: v[i] for k, v in T.items()}} for i, l in enumerate(IDIOMAS)}
    zona_nome = {l: {z: ZONAS[next(k for k in ZONAS if f"({z})" in k or (z == "TA" and "Acelerada" in k) or (z == "TP" and "Populacional" in k))][l] for z in ZKEY} for l in IDIOMAS}
    paginas = []
    for i, p in enumerate(P):
        iso = p["iso"]; nomes = NOMES_PAISES[iso]; z = p["zona_sigla"]
        h = hist[hist.codigo == iso].sort_values("ano"); assert abs(float(h.n_estrela.iloc[-1]) - p["n_estrela"]) < 1e-4, iso
        c = cen[cen.pais == iso]; ct, cm = c[c.cenario == "tendencia"].set_index("ano"), c[c.cenario == "meta"].set_index("ano")
        de = int(h.ano.iloc[0]); ru = iso in FONTES; assert de == (2010 if ru else 1990), iso
        fonte = lambda k: T["fonte"][k].replace(ONU[k], FONTES[iso]) if ru else T["fonte"][k]; assert all(x in f for x, f in zip(ONU, T["fonte"]))
        txt = {l: {**base_txt[l], "nome": nomes[l], "zona": zona_nome[l][z],
                   "cen_sub": tm.CEN_SUB[k].format(r=(tm.EGITO if iso == "COD" else tm.RITMO)[k], a=casa[iso]["inicio"]),
                   "cortes": T["c_cortes"][k].format(a=p["cortes"]["descendentes_ate"], b=p["cortes"]["ascendentes_desde"]),
                   "serie_t": T["serie_t"][k].replace("1990", str(de)), "fonte": fonte(k).format(d=data_fmt(atual, l)), "nota_ru": nota(l) if ru else ""} for k, l in enumerate(IDIOMAS)}
        farol = (f'<p><span class="big" style="font-size:2rem">{p["farol"]}</span> &nbsp; Fator Alocativo {num(p["fator_alocativo"])}</p>'
                 f'<p class="small" data-i18n="farol_txt">{T["farol_txt"][0]}</p>') if p["farol"] else f'<p data-i18n="farol_sd">{T["farol_sd"][0]}</p>'
        anos = [2024, 2049, 2074, 2099]
        linhas_c = "".join(f'<tr><td>{a}</td><td class="r">{num(ct.loc[a, "n_estrela"])}</td><td class="r">{num(cm.loc[a, "n_estrela"])}</td>'
                           f'<td class="r hide-m">{num(ct.loc[a, "tfr"])} · {num(cm.loc[a, "tfr"])}</td><td class="r hide-m">{num(ct.loc[a, "A_E"])} · {num(cm.loc[a, "A_E"])}</td></tr>' for a in anos)
        ant, prox = P[i - 1] if i else None, P[i + 1] if i + 1 < len(P) else None
        lk = lambda q, s: f'<a href="/pais/{slugs[q["iso"]]}/">{s}<span data-i18n="pn_{q["iso"]}">{html.escape(q["nome"])}</span></a>' if q else "<span></span>"
        for k, l in enumerate(IDIOMAS):
            for q in (ant, prox):
                if q: txt[l][f"pn_{q['iso']}"] = NOMES_PAISES[q["iso"]][l]
        legenda = "".join(f'<span><span class="zdot" style="background:{COR[q]}"></span><span data-i18n="z_{q}">{html.escape(zona_nome["pt"][q])}</span></span>' for q in ("PEC", "TA", "PEA", "TP", "PEEC"))
        for l in IDIOMAS: txt[l].update({f"z_{q}": zona_nome[l][q] for q in ZKEY})
        corpo = f"""<p class="eyebrow" data-i18n="hero_eyebrow">{html.escape(home["pt"]["hero_eyebrow"])}</p>
<h1 data-i18n="nome">{html.escape(p["nome"])}</h1>
<div class="hero"><div class="big">{num(p["n_estrela"])}</div>
<div><div class="small"><span data-i18n="zona_lbl">Zona em 2024</span></div><span class="badge" style="background:{COR[z]}" data-i18n="zona">{html.escape(zona_nome["pt"][z])}</span></div></div>
<div class="card"><p class="small"><strong data-i18n="n_read">{html.escape(home["pt"]["n_read"])}</strong></p><p class="small" data-i18n="n_l1">{html.escape(home["pt"]["n_l1"])}</p><p class="small" data-i18n="n_l2">{html.escape(home["pt"]["n_l2"])}</p></div>
<h2 data-i18n="serie_t">{txt["pt"]["serie_t"]}</h2><p class="small" data-i18n="serie_n">{T["serie_n"][0]}</p>
<div class="card">{svg_serie(h, txt["pt"]["serie_t"])}<div class="leg" style="flex-wrap:wrap">{legenda}</div></div>
<h2 data-i18n="cen_t">{T["cen_t"][0]}</h2><p class="small" data-i18n="cen_sub">{html.escape(txt["pt"]["cen_sub"])}</p>
<div class="card"><div class="leg"><span><i style="border-color:#8a96a3;border-top-style:dashed"></i><span data-i18n="col_tend">{T["col_tend"][0]}</span></span><span><i style="border-color:#1B6CA8"></i><span data-i18n="col_meta">{T["col_meta"][0]}</span></span></div>
{svg_cenarios(c, T["cen_t"][0])}
<table><thead><tr><th data-i18n="col_ano">Ano</th><th class="r">N* · <span data-i18n="col_tend">{T["col_tend"][0]}</span></th><th class="r">N* · <span data-i18n="col_meta">{T["col_meta"][0]}</span></th>
<th class="r hide-m"><span data-i18n="lbl_tfr">{T["lbl_tfr"][0]}</span><br>(<span data-i18n="par">{T["par"][0]}</span>)</th><th class="r hide-m"><span data-i18n="lbl_ae">{T["lbl_ae"][0]}</span><br>(<span data-i18n="par">{T["par"][0]}</span>)</th></tr></thead><tbody>{linhas_c}</tbody></table></div>
<h2 data-i18n="comp_t">{T["comp_t"][0]}</h2>
<div class="card"><p class="small">N* = √(NGII_Obs × Fator_Geracional)</p><table>
<tr><td data-i18n="c_ngii">{T["c_ngii"][0]}</td><td class="r">{num(p["ngii_obs"])}</td></tr>
<tr><td data-i18n="c_fg">{T["c_fg"][0]}</td><td class="r">{num(p["fator_geracional"])}</td></tr>
<tr><td>N_Base = NGII_Obs × Fator_Geracional</td><td class="r">{num(p["n_base"])}</td></tr>
<tr><td data-i18n="c_pop">{T["c_pop"][0]}</td><td class="r">{num(p["populacao_milhoes"], 1)}</td></tr></table>
<p class="small" data-i18n="cortes">{html.escape(txt["pt"]["cortes"])}</p></div>
<h2 data-i18n="farol_t">{T["farol_t"][0]}</h2><div class="card">{farol}</div>
<h2 data-i18n="dl_t">{T["dl_t"][0]}</h2>
<p><a href="/pais/{slugs[iso]}/{iso.lower()}.csv" download data-i18n="dl_pais">{T["dl_pais"][0]}</a> · <a href="{CSV_TODOS}" data-i18n="dl_todos">{T["dl_todos"][0]}</a></p>
<p class="small" data-i18n="fonte">{html.escape(txt["pt"]["fonte"])}</p>{f'<p class="small" data-i18n="nota_ru">{html.escape(nota("pt"))}</p>' if ru else ""}
<div class="pn">{lk(ant, "← ")}{lk(prox, "")}{" →" if False else ""}</div>"""
        corpo = corpo.replace(f'<span data-i18n="pn_{prox["iso"]}">', f'<span data-i18n="pn_{prox["iso"]}">', 1) if prox else corpo
        if prox: corpo = corpo.replace(f'{html.escape(prox["nome"])}</span></a></div>', f'{html.escape(prox["nome"])}</span> →</a></div>', 1)
        canon = f"{BASE_URL}/pais/{slugs[iso]}/"
        titulo = f"N* {p['nome']}: {p['n_estrela']:.2f}".replace(".", ",") + f" — {zona_nome['pt'][z]} | Narayama.live"
        desc = (f"{p['nome']}: Índice de Narayama Sistêmico (N*) de " + f"{p['n_estrela']:.2f}".replace(".", ",") +
                f" em 2024, zona {zona_nome['pt'][z]}. Série desde {de}, cenários até 2099 e dados abertos.")
        ld = {"@context": "https://schema.org", "@type": "Dataset", "name": f"N* — {p['nome']}", "description": desc, "url": canon,
              "creator": {"@type": "Person", "name": "Itiberê L. G. C. Muarrek"}, "license": "https://creativecommons.org/licenses/by/4.0/",
              "temporalCoverage": f"{de}/2099", "dateModified": atual, "isAccessibleForFree": True,
              "distribution": {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{canon}{iso.lower()}.csv"}}
        pasta = SITE / "pais" / slugs[iso]; pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "index.html").write_bytes(moldura(titulo, desc, canon, corpo, txt, ld).encode("utf-8"))
        buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
        w.writerow(["iso", "pais", "indicador", "cenario", "ano", "valor"])
        for k in ("n_estrela", "n_base", "ngii_obs", "fator_geracional", "fator_alocativo", "populacao_milhoes"):
            if p[k] is not None: w.writerow([iso, p["nome"], k, "observado", 2024, p[k]])
        if p["farol"]: w.writerow([iso, p["nome"], "farol", "observado", 2024, p["farol"]])
        for a, v in zip(h.ano, h.n_estrela): w.writerow([iso, p["nome"], "n_estrela", "observado", a, v])
        for r in c.itertuples():
            for k in ("n_estrela", "tfr", "A_E"): w.writerow([iso, p["nome"], k, {"tendencia": "tendencia_mantida", "meta": "volta_a_2_1_em_25_anos"}[r.cenario], r.ano, round(getattr(r, k), 4)])
        (pasta / f"{iso.lower()}.csv").write_bytes(buf.getvalue().encode("utf-8"))
        paginas.append(canon)
    # página com todos
    txt = {l: {**base_txt[l], "nota_ru": nota(l), **{f"p_{p['iso']}": marcado(p["iso"], l) for p in P}, **{f"z_{z}": zona_nome[l][z] for z in ZKEY}} for l in IDIOMAS}
    linhas = "".join(f'<tr><td><span class="zdot" style="background:{COR[p["zona_sigla"]]}"></span><a href="/pais/{slugs[p["iso"]]}/" data-i18n="p_{p["iso"]}">{html.escape(marcado(p["iso"], "pt"))}</a></td>'
                     f'<td class="r">{num(p["n_estrela"])}</td><td data-i18n="z_{p["zona_sigla"]}">{html.escape(zona_nome["pt"][p["zona_sigla"]])}</td><td class="r">{p["farol"] or "–"}</td></tr>' for p in P)
    corpo = f"""<p class="eyebrow" data-i18n="hero_eyebrow">{html.escape(home["pt"]["hero_eyebrow"])}</p>
<h1 data-i18n="idx_t">{T["idx_t"][0]}</h1><p data-i18n="idx_sub">{T["idx_sub"][0]}</p>
<div class="card"><table><thead><tr><th data-i18n="col_pais">País</th><th class="r">N* 2024</th><th data-i18n="col_zona">Zona</th><th class="r" data-i18n="col_farol">Farol</th></tr></thead><tbody>{linhas}</tbody></table></div>
<p class="small" data-i18n="n_l2">{html.escape(home["pt"]["n_l2"])}</p><p class="small" data-i18n="nota_ru">{html.escape(nota("pt"))}</p>
<p><a href="{CSV_TODOS}" data-i18n="dl_todos">{T["dl_todos"][0]}</a></p>"""
    # endereço antigo do Reino Unido: leva à página com todos, onde estão os seus quatro países e a nota (*)
    antiga = SITE / "pais" / "reino-unido"; antiga.mkdir(exist_ok=True); (antiga / "gbr.csv").unlink(missing_ok=True)
    (antiga / "index.html").write_bytes(f'''<!DOCTYPE html>
<html lang="pt"><head><meta charset="UTF-8"><title>Reino Unido | Narayama.live</title><meta name="robots" content="noindex"><link rel="canonical" href="{BASE_URL}/paises/">
<script>location.replace('/paises/'+location.search)</script><meta http-equiv="refresh" content="0;url=/paises/"></head>
<body><p>{html.escape(nota("pt"))}</p><p><a href="/paises/">{T["todos"][0]}</a></p></body></html>
'''.encode("utf-8"))
    pasta = SITE / "paises"; pasta.mkdir(exist_ok=True)
    (pasta / "index.html").write_bytes(moldura("Os 33 países no Índice de Narayama (N*) | Narayama.live",
                                               "Os 33 países no Índice de Narayama Sistêmico (N*), em ordem do valor de 2024, com zona, farol e página de cada país.",
                                               f"{BASE_URL}/paises/", corpo, txt).encode("utf-8"))
    paginas.append(f"{BASE_URL}/paises/")
    # sitemap
    mapa = SITE / "sitemap.xml"; s = mapa.read_text(encoding="utf-8")
    s = re.sub(r"\s*<url>\s*<loc>https://narayama\.live/(pais|paises)/.*?</url>", "", s, flags=re.S)
    novos = "".join(f"\n  <url>\n    <loc>{u}</loc>\n    <lastmod>{atual}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>" for u in paginas)
    mapa.write_text(s.replace("\n</urlset>", novos + "\n</urlset>"), encoding="utf-8")
    print(f"narayama.live: {len(P)} páginas de país, página /paises/ e sitemap ({len(paginas)} endereços); cenários em {CENARIOS.name}")


if __name__ == "__main__":
    main()
