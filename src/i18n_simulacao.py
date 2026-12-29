"""
Textos da página de simulação e do login por usuário (ainu.systems, beta).

PT e EN são o texto-fonte; es, fr, it, ko, ja, zh e fi vêm de
src/i18n_simulacao_outros.py (tradução por IA, sem revisão nativa). Idioma ou
chave ausente cai em PT, como em src.i18n.t(); chaves que não estão aqui caem
no dicionário geral (src.i18n.T) — ex.: auth_nao_configurada, senha_prompt.

Os números de validação exibidos em "sim_metodo" NÃO ficam escritos no texto:
vêm de docs/validacao_projecao.json (gerado por scripts/validar_projecao.py)
via numeros_validacao().
"""

import json
from pathlib import Path

from src.i18n import IDIOMA_PADRAO, t

TX_SIM: dict[str, dict[str, str]] = {
    # --- login ------------------------------------------------------------
    "login_usuario": {"pt": "Usuário", "en": "User"},
    "login_entrar": {"pt": "Entrar", "en": "Sign in"},
    "login_invalido": {"pt": "Usuário ou senha incorretos.", "en": "Wrong user or password."},
    "login_logado_como": {"pt": "Logado como {usuario}", "en": "Signed in as {usuario}"},
    "login_sair": {"pt": "Sair", "en": "Sign out"},
    # --- cabeçalho ---------------------------------------------------------
    "sim_titulo": {"pt": "Simulação geracional (beta)", "en": "Generational simulation (beta)"},
    "sim_aviso": {
        "pt": (
            "**Cenário, não previsão.** O resultado diz o que aconteceria *se* a TFR seguisse a trajetória "
            "escolhida, com idades e mortalidade de 2024 e sem migração. Versão beta: sujeita a ajustes."
        ),
        "en": (
            "**Scenario, not forecast.** The result shows what would happen *if* TFR followed the chosen path "
            "with 2024 ages and mortality and no migration. Beta version: subject to change."
        ),
    },
    # --- controles -----------------------------------------------------------
    "sim_pais": {"pt": "País", "en": "Country"},
    "sim_tfr_alvo": {"pt": "TFR-alvo (filhos por mulher)", "en": "Target TFR (children per woman)"},
    "sim_tfr_atual": {"pt": "TFR atual (2024, ONU)", "en": "Current TFR (2024, UN)"},
    "sim_avancado": {"pt": "Ajuste à mão: composição de perfis do país", "en": "Manual adjustment: country profile mix"},
    "sim_avancado_ajuda": {
        "pt": (
            "Os cortes etários de Pop_Base/Pop_Topo vêm da composição de **até 3 perfis** (A–E, Tabela 14 da "
            "tese). Aqui você pode testar outra composição; os pesos devem somar 1. O padrão vem de "
            "`COMPOSICAO_PERFIL_POR_PAIS` em `src/config.py`."
        ),
        "en": (
            "Pop_Base/Pop_Topo age cuts come from a mix of **up to 3 profiles** (A–E, Table 14). You can try "
            "another mix here; weights must sum to 1. The default comes from `COMPOSICAO_PERFIL_POR_PAIS` in "
            "`src/config.py`."
        ),
    },
    "sim_peso": {"pt": "Peso do perfil {p}", "en": "Weight of profile {p}"},
    "sim_comp_invalida": {
        "pt": "Composição inválida ({motivo}); usando a composição padrão do país.",
        "en": "Invalid mix ({motivo}); using the country's default mix.",
    },
    "sim_comp_soma": {"pt": "os pesos somam {s:.2f}, não 1", "en": "weights sum to {s:.2f}, not 1"},
    "sim_comp_max3": {"pt": "mais de 3 perfis com peso", "en": "more than 3 profiles with weight"},
    "sim_cortes": {
        "pt": "Cortes resultantes: Pop_Base = idades 0–{b}; Pop_Topo = idades {t}+.",
        "en": "Resulting cuts: Pop_Base = ages 0–{b}; Pop_Topo = ages {t}+.",
    },
    # --- resultados ------------------------------------------------------------
    "sim_resumo": {"pt": "Resumo", "en": "Summary"},
    "sim_pop_titulo": {"pt": "População total (milhões)", "en": "Total population (millions)"},
    "sim_n_titulo": {"pt": "N\\* ao longo do tempo", "en": "N\\* over time"},
    "sim_cenario": {"pt": "Cenário (TFR → {alvo:.2f})", "en": "Scenario (TFR → {alvo:.2f})"},
    "sim_ano": {"pt": "Ano", "en": "Year"},
    "sim_pop": {"pt": "População", "en": "Population"},
    "sim_pop_ano": {"pt": "População em {ano} (milhões)", "en": "Population in {ano} (millions)"},
    "sim_n_ano": {"pt": "N* em {ano}", "en": "N* in {ano}"},
    "sim_zona_ano": {"pt": "Zona em {ano}", "en": "Zone in {ano}"},
    "sim_virada_titulo": {"pt": "Pontos de virada", "en": "Turning points"},
    "sim_virada_nota": {
        "pt": "Três leituras de \"virada\", todas calculadas dentro do horizonte (até 2074).",
        "en": "Three readings of \"turning point\", all computed within the horizon (to 2074).",
    },
    "sim_v_saldo": {"pt": "Nascimentos passam a superar óbitos", "en": "Births come to exceed deaths"},
    "sim_v_pico": {"pt": "Pico da população (depois cai)", "en": "Population peak (then declines)"},
    "sim_v_fim_queda": {"pt": "Fim da queda (população volta a crescer)", "en": "End of decline (population grows again)"},
    "sim_v_n": {"pt": "N* alcança 0,90 (entra no PEA)", "en": "N* reaches 0.90 (enters PEA)"},
    "sim_v_sempre_pos": {"pt": "já era positivo", "en": "already positive"},
    "sim_v_sempre_neg": {"pt": "permanece negativo", "en": "stays negative"},
    "sim_v_nao": {"pt": "não ocorre até 2074", "en": "does not occur by 2074"},
    "sim_v_cresce": {"pt": "cresce o tempo todo", "en": "grows throughout"},
    "sim_v_cai": {"pt": "cai o tempo todo", "en": "declines throughout"},
    "sim_v_n_ja": {"pt": "já ≥ 0,90 em 2024 e se mantém", "en": "already ≥ 0.90 in 2024 and stays"},
    "sim_v_n_ja_cai": {"pt": "já ≥ 0,90 em 2024; abaixo a partir de {ano}", "en": "already ≥ 0.90 in 2024; below from {ano}"},
    "sim_v_n_nunca": {"pt": "não alcança 0,90 até 2074", "en": "does not reach 0.90 by 2074"},
    "sim_v_pos_depois_neg": {"pt": "já positivo; negativo a partir de {ano}", "en": "already positive; negative from {ano}"},
    "sim_col_item": {"pt": "Leitura", "en": "Reading"},
    "sim_nasc_obitos": {"pt": "Nascimentos e óbitos por ano (milhões)", "en": "Births and deaths per year (millions)"},
    "sim_nascimentos": {"pt": "Nascimentos", "en": "Births"},
    "sim_obitos": {"pt": "Óbitos", "en": "Deaths"},
    "sim_piramide_titulo": {"pt": "População por idade", "en": "Population by age"},
    "sim_piramide_ano": {"pt": "Ano da estrutura etária", "en": "Year of age structure"},
    "sim_idade": {"pt": "Idade", "en": "Age"},
    "sim_milhares": {"pt": "Milhares de pessoas", "en": "Thousands of people"},
    "sim_base_topo": {"pt": "Faixas Pop_Base e Pop_Topo", "en": "Pop_Base and Pop_Topo ranges"},
    # --- método ----------------------------------------------------------------
    "sim_metodo_titulo": {"pt": "Como o modelo funciona e o que ele NÃO faz", "en": "How the model works and what it does NOT do"},
}


def ts(chave: str, lang: str, **fmt) -> str:
    """Texto da página de simulação; cai em PT, depois no dicionário geral."""
    entrada = TX_SIM.get(chave)
    if entrada is None:
        return t(chave, lang, **fmt)
    texto = entrada.get(lang) or entrada.get(IDIOMA_PADRAO) or chave
    if fmt:
        try:
            return texto.format(**fmt)
        except (KeyError, IndexError, ValueError):
            return texto
    return texto


# mescla as demais línguas
from src.i18n_simulacao_outros import TRAD  # noqa: E402

for _chave, _traducoes in TRAD.items():
    TX_SIM[_chave].update(_traducoes)

_VALIDACAO = Path(__file__).resolve().parent.parent / "docs" / "validacao_projecao.json"
_VIRGULA = {"pt", "es", "fr", "it", "fi"}


def numeros_validacao(lang: str) -> dict:
    """Números de validação formatados no idioma (vírgula ou ponto decimal)."""
    try:
        v = json.loads(_VALIDACAO.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {k: "n/d" for k in ("v1", "v3", "v4med", "v4max", "v5med", "v5max")}

    def pct(x: float) -> str:
        s = f"{x * 100:.2f}%"
        return s.replace(".", ",") if lang in _VIRGULA else s

    return {
        "v1": pct(v["v1_max_desvio"]),
        "v3": pct(v["v3_max_dif"]),
        "v4med": pct(v["v4_mediana"]),
        "v4max": pct(v["v4_max"]),
        "v5med": pct(v["v5_mediana"]),
        "v5max": pct(v["v5_max"]),
    }

# tendência mantida e volta à meta (regra do autor, 29/12/2026), nos 9 idiomas
from src.i18n_tendencia import SIMULACAO  # noqa: E402

TX_SIM.update(SIMULACAO)
