"""
Vigia das fontes do robô de atualização (protocolo em docs/protocolo_atualizacao.md).

Não baixa dados: só verifica se as fontes mudaram desde a última verificação aprovada, comparando com
data/robo/estado_dia1.json e estado_dia2.json (versionados). O estado novo é gravado no mesmo arquivo; ele só entra no main quando
o autor aprova (merge) o Pull Request do robô, e é isso que registra "ciente" de cada mudança.

Grupos (um por dia do calendário do robô):
  dia1  N* e NTA: revisão nova do UN WPP (2026, 2028, 2030), correção dos arquivos WPP 2024 em uso
        (Last-Modified/tamanho), revisão nova do UN Migrant Stock, lista de países e variáveis do portal NTA,
        e lembretes de conferência manual (IPSS/Japão, KOSIS/Coreia do Sul).
  dia2  Índices sistêmicos: data da última atualização do World Development Indicators (Banco Mundial).
  dia6  Base do IVAT: data da última atualização do WGI (Banco Mundial) e edição nova do TiVA e do TiM (OCDE);
        lembrete manual do World Values Survey (NCII).

Saídas:
  --relatorio CAMINHO   relatório em Markdown (uma linha por fonte, com o nível 🟢/🟡/🔴)
  GITHUB_OUTPUT         alerta=true|false e nivel=verde|amarelo|vermelho (se a variável existir)

Primeira execução (sem estado anterior): registra o estado e não dá alerta.
Falha de rede numa fonte: vira 🟡 "não foi possível consultar", sem mudar o estado dessa fonte.

Uso:  python scripts/robo_vigia_fontes.py --grupo dia1 --relatorio /tmp/vigia.md
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PASTA_ESTADO = RAIZ / "data" / "robo"  # um arquivo por grupo (estado_dia1.json, estado_dia2.json): os PRs dos dois dias não conflitam
UA = "Mozilla/5.0 (compatible; AINU.Systems-robo/1.0; +https://ainu.systems)"
TIMEOUT = 60

WPP_BASE = "https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/"
WPP_EM_USO = [
    "WPP2024_Demographic_Indicators_Medium.csv.gz",
    "WPP2024_PopulationBySingleAgeSex_Medium_1950-2023.csv.gz",
    "WPP2024_PopulationBySingleAgeSex_Medium_2024-2100.csv.gz",
]
WPP_PROXIMAS = [2026, 2028, 2030]
IMS_BASE = "https://www.un.org/development/desa/pd/sites/www.un.org.development.desa.pd/files/"
IMS_EM_USO = "undesa_pd_2024_ims_stock_by_sex_and_destination.xlsx"
IMS_PROXIMAS = [2026, 2028]
NTA_BROWSE = "https://www.ntaccounts.org/web/nta/show/Browse%20database"
WDI_FONTE = "https://api.worldbank.org/v2/sources/2?format=json"
MANUAIS = [
    ("IPSS (Japão, NTA nacional)", "https://www.ipss.go.jp/"),
    ("KOSIS (Coreia do Sul, NTA oficial)", "https://kosis.kr/"),
]
# Base do IVAT (dia 6)
WGI_FONTE = "https://api.worldbank.org/v2/sources/3?format=json"
OECD_FLUXOS = "https://sdmx.oecd.org/public/rest/dataflow/OECD.STI.PIE?detail=allstubs"
OECD_EM_USO = {"TiVA": 2026, "TiM": 2025}  # edições usadas em scripts/ivat/coletar_oecd.py (EDICOES)
MANUAIS_DIA6 = [("World Values Survey (NCII)", "https://www.worldvaluessurvey.org/")]

ORDEM = {"verde": 0, "amarelo": 1, "vermelho": 2}
ICONE = {"verde": "🟢", "amarelo": "🟡", "vermelho": "🔴"}


def _req(url: str, metodo: str = "GET"):
    return urllib.request.urlopen(urllib.request.Request(url, method=metodo, headers={"User-Agent": UA}), timeout=TIMEOUT)


def cabecalho(url: str) -> dict | None:
    """Last-Modified e Content-Length de um arquivo; None se não existe (404)."""
    try:
        with _req(url, "HEAD") as r:
            return {"last_modified": r.headers.get("Last-Modified"), "tamanho": r.headers.get("Content-Length")}
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def existe(url: str) -> bool:
    return cabecalho(url) is not None


def opcoes_nta() -> dict:
    with _req(NTA_BROWSE) as r:
        s = r.read().decode("utf-8", errors="replace")
    def lista(nome: str) -> list[str]:
        m = re.search(rf"<select name='{nome}'.*?</select", s, flags=re.S | re.I)
        if not m:
            raise RuntimeError(f"portal NTA: não achei a lista '{nome}' (a página mudou de formato)")
        return sorted(set(v.strip() for v in re.findall(r"<option[^>]*>([^<]+)", m.group(0)) if v.strip()))
    return {"paises": lista("countries"), "variaveis": lista("var-names")}


def wdi_atualizado() -> str:
    with _req(WDI_FONTE) as r:
        return json.loads(r.read().decode("utf-8"))[1][0]["lastupdated"]


# Cada verificação devolve (chave, novo_estado, linha_do_relatorio, nivel), comparando com o estado anterior.

def verifica_wpp(ant: dict | None):
    novas = [a for a in WPP_PROXIMAS if existe(f"{WPP_BASE}WPP{a}_Demographic_Indicators_Medium.csv.gz")]
    em_uso = {n: cabecalho(WPP_BASE + n) for n in WPP_EM_USO}
    novo = {"revisoes_novas": novas, "arquivos_em_uso": em_uso}
    if novas:
        return novo, f"Saiu revisão nova do UN WPP ({', '.join(map(str, novas))}). Os scripts usam a de 2024: é preciso adaptá-los e recalibrar.", "vermelho"
    if any(v is None for v in em_uso.values()):
        return novo, "Algum arquivo do WPP 2024 em uso sumiu do site da ONU (404). Conferir os endereços nos scripts.", "vermelho"
    if ant and ant.get("arquivos_em_uso") and ant["arquivos_em_uso"] != em_uso:
        mud = [n for n in WPP_EM_USO if ant["arquivos_em_uso"].get(n) != em_uso[n]]
        return novo, f"A ONU republicou arquivo(s) do WPP 2024: {', '.join(mud)}. A coleta deste mês já usa a versão nova.", "amarelo"
    return novo, "Sem revisão nova (2026/2028/2030 ainda não publicadas); arquivos do WPP 2024 iguais.", "verde"


def verifica_ims(ant: dict | None):
    novas = [a for a in IMS_PROXIMAS if existe(f"{IMS_BASE}undesa_pd_{a}_ims_stock_by_sex_and_destination.xlsx")]
    em_uso = cabecalho(IMS_BASE + IMS_EM_USO)
    novo = {"revisoes_novas": novas, "arquivo_em_uso": em_uso}
    if novas:
        return novo, f"Saiu revisão nova do UN Migrant Stock ({', '.join(map(str, novas))}). O script usa a de 2024.", "vermelho"
    if ant and ant.get("arquivo_em_uso") and ant["arquivo_em_uso"] != em_uso:
        return novo, "A ONU republicou o arquivo do Migrant Stock 2024.", "amarelo"
    return novo, "Sem revisão nova; arquivo de 2024 igual.", "verde"


def verifica_nta(ant: dict | None):
    op = opcoes_nta()
    novo = {**op, "assinatura": hashlib.sha256(json.dumps(op, sort_keys=True).encode()).hexdigest()[:16]}
    if ant and ant.get("assinatura") and ant["assinatura"] != novo["assinatura"]:
        partes = []
        for k, rot in (("paises", "países"), ("variaveis", "variáveis")):
            mais = sorted(set(op[k]) - set(ant.get(k, [])))
            menos = sorted(set(ant.get(k, [])) - set(op[k]))
            if mais:
                partes.append(f"{rot} novos: {', '.join(mais)}")
            if menos:
                partes.append(f"{rot} retirados: {', '.join(menos)}")
        return novo, "Portal NTA mudou (" + "; ".join(partes) + "). Coleta é manual: ver docs/nta_perfis_fonte.md.", "amarelo"
    return novo, f"Lista do portal igual ({len(op['paises'])} países, {len(op['variaveis'])} variáveis). O portal não informa ano nem revisão dos perfis.", "verde"


def verifica_wdi(ant: dict | None):
    d = wdi_atualizado()
    novo = {"lastupdated": d}
    if ant and ant.get("lastupdated") and ant["lastupdated"] != d:
        return novo, f"WDI atualizado pelo Banco Mundial em {d} (antes: {ant['lastupdated']}). A coleta deste mês já usa os dados novos.", "amarelo"
    return novo, f"WDI sem atualização nova (última: {d}).", "verde"


def verifica_wgi(ant: dict | None):
    with _req(WGI_FONTE) as r:
        d = json.loads(r.read().decode("utf-8"))[1][0]["lastupdated"]
    novo = {"lastupdated": d}
    if ant and ant.get("lastupdated") and ant["lastupdated"] != d:
        return novo, f"WGI atualizado pelo Banco Mundial em {d} (antes: {ant['lastupdated']}). A coleta deste mês já usa os dados novos.", "amarelo"
    return novo, f"WGI sem atualização nova (última: {d}).", "verde"


def edicoes_oecd() -> dict:
    """Maior ano de edição publicado de cada base da OCDE (TiVA: "... 2026 edition"; TiM: DF_TIM_2025)."""
    with urllib.request.urlopen(urllib.request.Request(OECD_FLUXOS, headers={"User-Agent": UA, "Accept": "application/vnd.sdmx.structure+json; version=1.0"}), timeout=TIMEOUT) as r:
        fluxos = json.loads(r.read().decode("utf-8"))["data"]["dataflows"]
    nome = lambda f: f.get("name") if isinstance(f.get("name"), str) else f.get("names", {}).get("en", "")  # noqa: E731
    ed = {"TiVA": 0, "TiM": 0}
    for f in fluxos:
        n = nome(f)
        m = re.search(r"Trade in Value Added \(TiVA\) (\d{4}) edition", n)
        if m:
            ed["TiVA"] = max(ed["TiVA"], int(m.group(1)))
        m = re.fullmatch(r"DSD_TIM_(\d{4})@DF_TIM_\d{4}", f["id"])
        if m:
            ed["TiM"] = max(ed["TiM"], int(m.group(1)))
    return ed


def verifica_oecd(ant: dict | None):
    ed = edicoes_oecd()
    novo = {"edicoes": ed}
    novas = [f"{k} {v}" for k, v in ed.items() if v > OECD_EM_USO[k]]
    if novas:
        return novo, (f"Edição nova da OCDE: {', '.join(novas)} (em uso: TiVA {OECD_EM_USO['TiVA']}, TiM {OECD_EM_USO['TiM']}). "
                      "Trocar EDICOES em scripts/ivat/coletar_oecd.py e OECD_EM_USO aqui."), "vermelho"
    return novo, f"Sem edição nova (TiVA {ed['TiVA']}, TiM {ed['TiM']}).", "verde"


GRUPOS = {
    "dia1": [("un_wpp", "UN World Population Prospects", verifica_wpp),
             ("un_migrant_stock", "UN International Migrant Stock", verifica_ims),
             ("nta_portal", "Portal NTA (ntaccounts.org)", verifica_nta)],
    "dia2": [("wdi", "Banco Mundial (World Development Indicators)", verifica_wdi)],
    "dia6": [("wgi", "Banco Mundial (Worldwide Governance Indicators, NSII)", verifica_wgi),
             ("oecd", "OCDE (TiVA e TiM: setores e comércio bilateral)", verifica_oecd)],
}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grupo", choices=sorted(GRUPOS), required=True)
    ap.add_argument("--relatorio", required=True)
    a = ap.parse_args()

    ESTADO = PASTA_ESTADO / f"estado_{a.grupo}.json"
    estado = json.loads(ESTADO.read_text(encoding="utf-8")) if ESTADO.exists() else {}
    linhas, nivel, primeira = [], "verde", False
    for chave, nome, fn in GRUPOS[a.grupo]:
        ant = estado.get(chave)
        try:
            novo, txt, niv = fn(ant)
            if ant is None:
                primeira, txt, niv = True, "Estado inicial registrado (primeira verificação desta fonte).", "verde"
            estado[chave] = novo  # sem data: o estado só muda quando a fonte muda
        except Exception as e:  # rede fora, página mudou de formato: avisa, não altera o estado
            txt, niv = f"Não foi possível consultar: {type(e).__name__}: {e}", "amarelo"
        linhas.append(f"| {ICONE[niv]} | {nome} | {txt} |")
        if ORDEM[niv] > ORDEM[nivel]:
            nivel = niv
    if a.grupo == "dia1":
        for nome, url in MANUAIS:
            linhas.append(f"| ⚪ | {nome} | Sem verificação automática: conferir à mão se há ano novo em {url} (lembrete mensal). |")
    if a.grupo == "dia6":
        for nome, url in MANUAIS_DIA6:
            linhas.append(f"| ⚪ | {nome} | Sem API: conferir à mão se saiu a onda 8 em {url}; o NCII vem de scripts/ivat/processar_wvs.py. |")

    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ESTADO.write_text(json.dumps(estado, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    rel = "| | Fonte | Resultado |\n|---|---|---|\n" + "\n".join(linhas) + "\n"
    Path(a.relatorio).write_text(rel, encoding="utf-8")
    print(rel)

    alerta = nivel != "verde"
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"alerta={'true' if alerta else 'false'}\nnivel={nivel}\nprimeira={'true' if primeira else 'false'}\n")


if __name__ == "__main__":
    main()
