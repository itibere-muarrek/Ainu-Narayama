"""
narayama.live: os valores do N* nos cartões da grade de zonas vêm do registro único (data/publicado/n_estrela.json).

Só troca o número de cada cartão (span.country-nstar). Se um país estiver na coluna de outra zona, para com erro:
mudar um país de coluna é decisão a conferir, não troca automática. Idempotente.
Uso: python scripts/atualizar_narayama_live.py
"""

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from src.registro_n import carregar  # noqa: E402
sys.path.insert(0, str(RAIZ / "scripts" / "narayama_live"))
from gerar_paises import T as TXT_PAISES, slug  # noqa: E402

PAGINA = RAIZ / "landing" / "narayama-live" / "index.html"
COLUNA = {"zone_peec": "PEEC", "zone_tp": "TP", "zone_pea": "PEA", "zone_ta": "TA", "zone_pec": "PEC"}


def cartoes(s: str):
    """(zona da coluna, iso, posição do número) de cada cartão, na ordem da página."""
    grade = re.search(r'<div class="zgrid">.*?</div></div></div>', s, re.S)
    assert grade, "grade de zonas não encontrada"
    zona = None
    for m in re.finditer(r'data-i18n="(zone_\w+)"|data-i18n="country_(\w+)".*?<span class="country-nstar">([^<]*)</span>', grade.group(0)):
        if m.group(1):
            zona = COLUNA[m.group(1)]
        else:
            yield zona, m.group(2).upper(), grade.start() + m.start(3), grade.start() + m.end(3)


CSV_URL = "https://github.com/itibere-muarrek/Ainu-Narayama/blob/main/data/publicado/n_estrela.csv"
IDIOMAS = ["pt", "en", "es", "fr", "ko", "it", "zh", "ja", "fi"]
LINHA = {  # linha de dados sob a grade: ano do dado, fonte, data do registro e o CSV
    "pt": ("N*: dados de 2024 (ONU, WPP 2024) · atualizado em {d} ·", "baixar os dados (CSV)"),
    "en": ("N*: 2024 data (UN, WPP 2024) · updated {d} ·", "download the data (CSV)"),
    "es": ("N*: datos de 2024 (ONU, WPP 2024) · actualizado el {d} ·", "descargar los datos (CSV)"),
    "fr": ("N* : données 2024 (ONU, WPP 2024) · mis à jour le {d} ·", "télécharger les données (CSV)"),
    "ko": ("N*: 2024년 데이터 (UN, WPP 2024) · {d} 업데이트 ·", "데이터 다운로드 (CSV)"),
    "it": ("N*: dati 2024 (ONU, WPP 2024) · aggiornato il {d} ·", "scarica i dati (CSV)"),
    "zh": ("N*：2024年数据（联合国，WPP 2024）· {d}更新 ·", "下载数据（CSV）"),
    "ja": ("N*：2024年データ（国連、WPP 2024）· {d}更新 ·", "データをダウンロード（CSV）"),
    "fi": ("N*: vuoden 2024 tiedot (YK, WPP 2024) · päivitetty {d} ·", "lataa tiedot (CSV)"),
}


def data_fmt(iso: str, lang: str) -> str:
    a, m, d = (int(x) for x in iso.split("-"))
    mes = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m - 1]
    return {"en": f"{d} {mes} {a}", "fi": f"{d}.{m}.{a}", "ja": f"{a}年{m}月{d}日", "zh": f"{a}年{m}月{d}日",
            "ko": f"{a}년 {m}월 {d}일"}.get(lang, f"{d:02d}/{m:02d}/{a}")


def linha_de_dados(s: str, atualizado: str) -> str:
    """Bloco REGN sob a grade (HTML, CSS e chaves de idioma). Idempotente."""
    nl = "\r\n" if "\r\n" in s else "\n"; s = s.replace("\r\n", "\n")
    s = re.sub(r"\n?<!-- REGN-BEGIN -->.*?<!-- REGN-END -->", "", s, flags=re.S)
    s = re.sub(r"^[ \t]*\.reg-n.*/\* REGN \*/\n", "", s, flags=re.M)
    s = re.sub(r"^[ \t]*reg_n\w*: .*// REGN\n", "", s, flags=re.M)
    t, l = LINHA["pt"]
    html = (f'\n<!-- REGN-BEGIN --><p class="reg-n"><span data-i18n="reg_n">{t.format(d=data_fmt(atualizado, "pt"))}</span> '
            f'<a href="{CSV_URL}" target="_blank" rel="noopener" data-i18n="reg_n_csv">{l}</a> · '
            f'<a href="/paises/" data-i18n="reg_n_todos">{TXT_PAISES["todos"][0]}</a></p><!-- REGN-END -->')
    fim = re.search(r'<div class="zgrid">.*?</div></div></div>', s, re.S); s = s[:fim.end()] + html + s[fim.end():]
    css = "    .reg-n { margin: 0.9rem 0 0; font-size: 0.8rem; color: var(--muted, #667); text-align: center; } /* REGN */\n"
    i = s.index("    .zgrid {"); s = s[:i] + css + s[i:]
    for lang in IDIOMAS:
        m = re.search(rf"^(\s*){lang}: \{{\n", s, flags=re.M); assert m, lang
        t, l = LINHA[lang]; ind = m.group(1) + "  "
        chaves = (f'{ind}reg_n: {json.dumps(t.format(d=data_fmt(atualizado, lang)), ensure_ascii=False)}, // REGN\n'
                  f'{ind}reg_n_csv: {json.dumps(l, ensure_ascii=False)}, // REGN\n'
                  f'{ind}reg_n_todos: {json.dumps(TXT_PAISES["todos"][["pt", "en", "es", "fr", "it", "zh", "ja", "ko", "fi"].index(lang)], ensure_ascii=False)}, // REGN\n')
        s = s[:m.end()] + chaves + s[m.end():]
    return s.replace("\n", nl)


def main() -> None:
    registro = carregar()
    reg = {p["iso"]: p for p in registro["paises"]}
    bruto = PAGINA.read_bytes().decode("utf-8"); s = bruto
    lista = list(cartoes(s)); assert len(lista) >= 10, f"poucos cartões: {len(lista)}"
    erros = [f"{iso}: coluna {z}, registro {reg[iso]['zona_sigla']}" for z, iso, _, _ in lista if reg[iso]["zona_sigla"] != z]
    assert not erros, "países em coluna de outra zona: " + "; ".join(erros)
    for _, iso, a, b in reversed(lista):
        s = s[:a] + f"{reg[iso]['n_estrela']:.2f}" + s[b:]
    s = linha_de_dados(s, registro["atualizado_em"])
    # nome de cada cartão leva à página do país (/pais/<slug>/)
    s = re.sub(r'<(?:span|a) class="country-name"(?: href="[^"]*")? data-i18n="country_(\w+)">([^<]*)</(?:span|a)>',
               lambda m: f'<a class="country-name" href="/pais/{slug(reg[m.group(1).upper()]["nome"])}/" data-i18n="country_{m.group(1)}">{m.group(2)}</a>', s)
    if "a.country-name" not in s:
        s = s.replace("    .zgrid {", "    a.country-name { color: inherit; text-decoration: underline; text-decoration-color: rgba(13,27,42,.35); text-underline-offset: 2px; }\n    .zgrid {", 1)
    if s != bruto:
        PAGINA.write_bytes(s.encode("utf-8"))
    print(f"narayama.live: {len(lista)} cartões conferidos" + (", valores atualizados" if s != bruto else ", sem mudança"))


if __name__ == "__main__":
    main()
