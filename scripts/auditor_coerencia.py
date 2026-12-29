"""
Auditor de coerência do N*: compara cada lugar que mostra o N* com o registro único (data/publicado/n_estrela.json).

Confere: o cálculo (n_index_2024.csv), a home do ainu.systems (rank-data, na fonte e na página publicada), a página do
Índice de Narayama (pt e en), os cartões do narayama.live e, com --tese, as tabelas da EcoPol (N* dos 30 países e farol).
Não corrige nada: lista as divergências. Saída 0 = tudo coerente.

Uso: python scripts/auditor_coerencia.py
     python scripts/auditor_coerencia.py --tese "C:/.../EcoPol_...docx"
"""

import json
import re
import sys
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.registro_n import CSV_CALCULO, carregar, montar  # noqa: E402

virg = lambda x, c=2: f"{x:.{c}f}".replace(".", ",")


def auditar(tese: str | None = None) -> list[str]:
    reg = carregar(); P = {p["iso"]: p for p in reg["paises"]}; nome = {p["nome"]: p for p in reg["paises"]}; dif = []
    # 1. registro = cálculo
    novo = montar()
    if {k: v for k, v in reg.items() if k not in ("versao", "atualizado_em")} != novo:
        dif.append("registro desatualizado em relação ao cálculo: rode python scripts/publicar_registro_n.py")
    calc = pd.read_csv(CSV_CALCULO).set_index("codigo")
    for iso, p in P.items():
        if round(float(calc.loc[iso, "n_estrela"]), 4) != p["n_estrela"]:
            dif.append(f"cálculo × registro, {iso}: {calc.loc[iso, 'n_estrela']} × {p['n_estrela']}")
    # 2. home do ainu.systems (fonte e publicada)
    for f in ("site_ainu/home_base.html", "landing/ainu-systems/index.html"):
        m = re.search(r'id="rank-data">(.*?)</script>', (RAIZ / f).read_text(encoding="utf-8"), re.S)
        for q in json.loads(m.group(1))["paises"]:
            if q["n"] != P[q["iso"]]["n_estrela"] or q["z"] != P[q["iso"]]["zona_sigla"]:
                dif.append(f"{f}, {q['iso']}: {q['n']} {q['z']} × registro {P[q['iso']]['n_estrela']} {P[q['iso']]['zona_sigla']}")
    # 3. página do Índice de Narayama (tabela: país, N*, NGII_Obs, Fator_Geracional, farol)
    for f in ("landing/ainu-systems/indice-narayama/index.html",):
        tabs = [t for t in re.findall(r"<table.*?</table>", (RAIZ / f).read_text(encoding="utf-8"), re.S) if "N*_Obs</th>" in t]
        if len(tabs) != 1: dif.append(f"{f}: tabela do N* não encontrada"); continue
        for pais, n in re.findall(r'<tr><td>([^<]+)</td><td class="num">([\d,]+)</td>', tabs[0]):
            if pais in nome and n != virg(nome[pais]["n_estrela"]):
                dif.append(f"{f}, {pais}: {n} × registro {virg(nome[pais]['n_estrela'])}")
    # 4. narayama.live
    casa = json.loads((RAIZ / "landing/narayama-live/home/dados.js").read_text(encoding="utf-8").split("=", 1)[1].rstrip().rstrip(";"))["paises"]
    if set(casa) != set(P): dif.append("narayama.live: a home não tem os 30 países")
    for iso, q in casa.items():
        if (q["n"], q["z"]) != (P[iso]["n_estrela"], P[iso]["zona_sigla"]) or q["tend"][0] != P[iso]["n_estrela"]:
            dif.append(f"narayama.live, {iso}: {q['n']} {q['z']} × registro {P[iso]['n_estrela']} {P[iso]['zona_sigla']}")
    # 4b. páginas por país do narayama.live e página com todos
    for p in reg["paises"]:
        import unicodedata
        sl = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", p["nome"]).encode("ascii", "ignore").decode().lower()).strip("-")
        f = RAIZ / "landing" / "narayama-live" / "pais" / sl / "index.html"
        if not f.exists():
            dif.append(f"narayama.live, página de {p['iso']} ausente ({sl})"); continue
        m = re.search(r'<div class="big"><span class="num" data-n="([^"]+)"', f.read_text(encoding="utf-8"))
        if not m or round(float(m.group(1)), 4) != p["n_estrela"]:
            dif.append(f"narayama.live/pais/{sl}: {m and m.group(1)} × registro {p['n_estrela']}")
    s = (RAIZ / "landing/narayama-live/paises/index.html").read_text(encoding="utf-8")
    for iso, n in re.findall(r'data-i18n="p_(\w+)">[^<]*</a></td><td class="r"><span class="num" data-n="([^"]+)"', s):
        if round(float(n), 4) != P[iso]["n_estrela"]:
            dif.append(f"narayama.live/paises, {iso}: {n} × registro {P[iso]['n_estrela']}")
    if s.count('data-i18n="p_') != 30:
        dif.append("narayama.live/paises: a página não tem os 30 países")
    # 5. tese (opcional, arquivo local)
    if tese:
        import docx
        d = docx.Document(tese)
        for t in d.tables:
            cab = [c.text.strip() for c in t.rows[0].cells]
            if "N*_Obs" in cab and "Código" in cab:                      # Anexo 9: N* dos 30 países
                i, j = cab.index("Código"), cab.index("N*_Obs")
                for r in t.rows[1:]:
                    c = [x.text.strip() for x in r.cells]
                    if c[i] in P and c[j] != virg(P[c[i]]["n_estrela"], 4):
                        dif.append(f"tese (Anexo 9), {c[i]}: N* {c[j]} × registro {virg(P[c[i]]['n_estrela'], 4)}")
            if cab[:4] == ["País", "N*", "Fator Alocativo", "Farol"]:     # tabela do farol (anexo do aplicativo)
                for r in t.rows[1:]:
                    c = [x.text.strip() for x in r.cells]; p = nome.get(c[0])
                    if p and (c[1] != virg(p["n_estrela"]) or c[2] != ("s/d" if p["fator_alocativo"] is None else virg(p["fator_alocativo"]))):
                        dif.append(f"tese (farol), {c[0]}: {c[1]} / {c[2]} × registro {virg(p['n_estrela'])} / {p['fator_alocativo']}")
        texto = "\n".join(p.text for p in d.paragraphs)
        bra = P["BRA"]
        for m in re.finditer(r"Brasil[^\n]{0,80}?Fator_Alocativo[^\n\d]{0,10}(\d,\d\d)", texto):
            if m.group(1) != virg(bra["fator_alocativo"]):
                dif.append(f"tese, Fator_Alocativo do Brasil: {m.group(1)} × registro {virg(bra['fator_alocativo'])}")
    return dif


if __name__ == "__main__":
    tese = sys.argv[sys.argv.index("--tese") + 1] if "--tese" in sys.argv else None
    d = auditar(tese)
    print(f"Registro do N*: versão {carregar()['versao']} · " + ("tudo coerente" if not d else f"{len(d)} divergência(s):"))
    for x in d:
        print(" -", x)
    sys.exit(1 if d else 0)
