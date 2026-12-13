"""
Resumo de impacto para o pedido de autorização do robô (protocolo em docs/protocolo_atualizacao.md).

Compara o resultado publicado (a versão do arquivo no último commit, HEAD) com o recalculado pelo robô (o arquivo no
disco) e classifica a mudança:
  🟢 rotina    nenhuma mudança de zona/regime e nenhuma variação acima do limite
  🟡 revisar   algum valor varia mais que o limite (LIMITE, em %)
  🔴 atenção   algum país muda de zona (N*) ou de regime (EIS), entra ou sai da amostra

Tipos:
  n    data/processed/n_index_2024.csv          valor: n_estrela (N*_Obs)   classe: status (zona)
  eis  data/processed/indices_sistemicos_2024.csv  valor: EIS (e L, lambda)  classe: regime_EIS
  ivat data/ivat/processed/painel_pais.csv      valor: NSII (e NCII, ano do WGI)  sem classe; o painel setorial
       (data/ivat/processed/painel_setor.csv) entra no pedido só como lista de arquivos alterados

Saídas: --relatorio CAMINHO (Markdown) e, se existir, GITHUB_OUTPUT com mudou=true|false e nivel=verde|amarelo|vermelho.
Uso:  python scripts/robo_resumo.py --tipo n --relatorio /tmp/resumo.md [--antes CAMINHO_CSV]
"""

from __future__ import annotations

import argparse
import io
import os
import subprocess
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
LIMITE = 2.0  # % de variação a partir da qual o pedido vira 🟡

TIPOS = {
    "n": {"arquivo": "data/processed/n_index_2024.csv", "valor": "n_estrela", "classe": "status",
          "extras": [], "rotulo": "N*_Obs", "rotulo_classe": "zona"},
    "eis": {"arquivo": "data/processed/indices_sistemicos_2024.csv", "valor": "EIS", "classe": "regime_EIS",
            "extras": ["L", "lambda"], "rotulo": "EIS", "rotulo_classe": "regime"},
    "ivat": {"arquivo": "data/ivat/processed/painel_pais.csv", "valor": "nsii", "classe": None,
             "extras": ["ncii", "ano_wgi"], "rotulo": "NSII", "rotulo_classe": "ano WGI"},
}
ICONE = {"verde": "🟢 rotina", "amarelo": "🟡 revisar", "vermelho": "🔴 atenção"}


def antes_do_git(rel: str) -> pd.DataFrame | None:
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=RAIZ, capture_output=True)
    return pd.read_csv(io.BytesIO(r.stdout)) if r.returncode == 0 else None


def igual(a, b) -> bool:
    """Dois vazios (NaN) contam como iguais; números com diferença de arredondamento (1e-9) também."""
    if pd.isna(a) and pd.isna(b):
        return True
    if pd.isna(a) or pd.isna(b):
        return False
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-9
    return a == b


def txt_classe(v) -> str:
    return "s/d" if pd.isna(v) else str(v)


def fmt(v) -> str:
    return "—" if pd.isna(v) else f"{v:.4f}".rstrip("0").rstrip(".")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tipo", choices=sorted(TIPOS), required=True)
    ap.add_argument("--relatorio", required=True)
    ap.add_argument("--antes", help="CSV de comparação (padrão: o arquivo no HEAD do git)")
    a = ap.parse_args()
    t = TIPOS[a.tipo]

    depois = pd.read_csv(RAIZ / t["arquivo"]).set_index("codigo")
    antes = pd.read_csv(a.antes) if a.antes else antes_do_git(t["arquivo"])
    if antes is None:
        raise SystemExit(f"sem versão anterior de {t['arquivo']} para comparar")
    antes = antes.set_index("codigo")

    entraram = sorted(set(depois.index) - set(antes.index))
    sairam = sorted(set(antes.index) - set(depois.index))
    linhas, mudou_classe, maior = [], [], 0.0
    for c in sorted(set(antes.index) & set(depois.index)):
        va, vd = antes.at[c, t["valor"]], depois.at[c, t["valor"]]
        ca, cd = (antes.at[c, t["classe"]], depois.at[c, t["classe"]]) if t["classe"] else ("", "")
        extras_mudaram = any(not igual(antes.at[c, e], depois.at[c, e])
                             for e in t["extras"] if e in antes.columns and e in depois.columns)
        classe_mudou = not igual(ca, cd)
        if igual(va, vd) and not classe_mudou and not extras_mudaram:
            continue
        var = 0.0 if pd.isna(va) or pd.isna(vd) or va == 0 else (vd - va) / abs(va) * 100
        maior = max(maior, abs(var))
        if pd.isna(va) != pd.isna(vd):  # país ganhou ou perdeu o valor: tratar como mudança de classe
            classe_mudou = True
        classe = f"{txt_classe(ca)} → **{txt_classe(cd)}**" if classe_mudou else txt_classe(cd)
        if classe_mudou:
            mudou_classe.append(c)
        col_classe = f" {classe} |" if t["classe"] else ""
        ext = "".join(f" {fmt(antes.at[c, e])} → {fmt(depois.at[c, e])} |" for e in t["extras"])
        linhas.append(f"| {c} | {fmt(va)} | {fmt(vd)} | {var:+.2f}% |{col_classe}{ext}")

    mudou = bool(linhas or entraram or sairam)
    if mudou_classe or entraram or sairam:
        nivel = "vermelho"
    elif maior > LIMITE:
        nivel = "amarelo"
    else:
        nivel = "verde"

    if not mudou:
        txt = f"Nenhum valor de {t['rotulo']} mudou em `{t['arquivo']}`.\n"
    else:
        cab_ext = "".join(f" {e} (antes → depois) |" for e in t["extras"])
        sep_ext = "---|" * len(t["extras"])
        cab_classe = f" {t['rotulo_classe'].capitalize()} |" if t["classe"] else ""
        sep_classe = "---|" if t["classe"] else ""
        txt = (f"**Classificação: {ICONE[nivel]}** · maior variação {maior:.2f}% (limite para 🟡: {LIMITE:.0f}%)"
               + (f" · **mudança de {t['rotulo_classe']}:** {', '.join(mudou_classe)}" if mudou_classe else "")
               + (f" · **entraram:** {', '.join(entraram)}" if entraram else "")
               + (f" · **saíram:** {', '.join(sairam)}" if sairam else "") + "\n\n")
        if linhas:
            txt += (f"| País | {t['rotulo']} antes | {t['rotulo']} depois | Variação |{cab_classe}{cab_ext}\n"
                    f"|---|---|---|---|{sep_classe}{sep_ext}\n" + "\n".join(linhas) + "\n")
    Path(a.relatorio).write_text(txt, encoding="utf-8")
    print(txt)
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"mudou={'true' if mudou else 'false'}\nnivel={nivel}\n")


if __name__ == "__main__":
    main()
