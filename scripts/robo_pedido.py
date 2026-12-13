"""
Monta os textos do robô de atualização (protocolo em docs/protocolo_atualizacao.md):

  pedido     corpo do Pull Request = pedido de autorização (classificação, o que o robô verificou, impacto,
             arquivos alterados, o que fazer e checklist). Merge = autorizado; fechar sem merge = recusado.
  relatorio  corpo da issue mensal, aberta sempre, mesmo quando nada mudou (para o silêncio não existir).

Uso:
  python scripts/robo_pedido.py pedido    --dia 1 --vigia v.md --nivel-vigia verde [--resumo r.md --nivel-resumo amarelo]
                                          [--testes ok|falhou] --arquivos lista.txt --saida corpo.md
  python scripts/robo_pedido.py relatorio --dia 1 --vigia v.md --nivel-vigia verde [--nivel-resumo ...] [--pr URL]
                                          --execucao URL --saida corpo.md
Imprime o nível geral (verde|amarelo|vermelho) na última linha da saída padrão.
"""

from __future__ import annotations

import argparse
import os
from datetime import date
from pathlib import Path

ORDEM = {"verde": 0, "amarelo": 1, "vermelho": 2}
ROTULO = {"verde": "🟢 rotina", "amarelo": "🟡 revisar", "vermelho": "🔴 atenção"}
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
DIA = {
    "1": {"nome": "dia 1 (N* e NTA)", "resumo": "Impacto no N*_Obs (data/processed/n_index_2024.csv)",
          "nao_regera": "projeção por coorte (`projecao_inputs.npz`, precisa do cache da ONU), curva J, coortes, pressão entre gerações e o instantâneo do narayama.live"},
    "2": {"nome": "dia 2 (Fator L, λ e EIS)", "resumo": "Impacto no EIS (data/processed/indices_sistemicos_2024.csv)",
          "nao_regera": "páginas da landing (o EIS ainda não aparece no site)"},
    "6": {"nome": "dia 6 (base do IVAT)", "resumo": "Impacto no NSII (data/ivat/processed/painel_pais.csv)",
          "nao_regera": "o NCII (WVS, coleta manual) nem o IES e o IVAT, que ainda não são calculados (docs/ivat_dicionario.md)"},
}
O_QUE_FAZER = {
    "verde": "Mudança pequena, sem troca de zona ou regime. Basta conferir a tabela e autorizar.",
    "amarelo": "Algum valor variou mais que o limite, ou uma fonte mudou ou não respondeu. Conferir a fonte e os países listados antes de autorizar.",
    "vermelho": "Mudança de zona ou regime, país que entrou ou saiu, revisão nova da fonte, ou teste que falhou. "
                "Não autorizar sem entender a causa; se for revisão nova da fonte, os scripts precisam ser adaptados à mão.",
}


def nivel_geral(*niveis: str | None) -> str:
    return max((n for n in niveis if n), key=ORDEM.get, default="verde")


def mes_ano() -> str:
    h = date.today()
    return f"{MESES[h.month - 1]}/{h.year}"


def pedido(a) -> str:
    d = DIA[a.dia]
    niv = nivel_geral(a.nivel_vigia, a.nivel_resumo, "vermelho" if a.testes == "falhou" else None)
    vigia = Path(a.vigia).read_text(encoding="utf-8")
    arquivos = [l.strip() for l in Path(a.arquivos).read_text(encoding="utf-8").splitlines() if l.strip()]
    if a.resumo:
        impacto = Path(a.resumo).read_text(encoding="utf-8")
    else:
        impacto = ("Os dados não mudaram. Este pedido só registra mudanças nas próprias fontes "
                   "(`data/robo/estado_dia1.json` ou `estado_dia2.json`): autorizar significa **ciente**, e o robô para de avisar sobre elas.\n")
    testes = {"ok": "✅ testes passaram", "falhou": "❌ **algum teste falhou** (ver o log da execução)", None: "não se aplica (dados não mudaram)"}[a.testes]
    return f"""## Pedido de autorização · robô {d['nome']} · {mes_ano()}

**Classificação geral: {ROTULO[niv]}**

### O que o robô verificou
{vigia}
### {d['resumo']}
{impacto}
**Testes:** {testes}

### Arquivos alterados
{chr(10).join(f'- `{x}`' for x in arquivos)}

O robô **não** regera: {d['nao_regera']}. Se a mudança for 🔴, regerar à mão antes de autorizar.

### O que fazer ({ROTULO[niv]})
{O_QUE_FAZER[niv]}

### Checklist de autorização
- [ ] Conferi a fonte e o motivo da mudança
- [ ] Conferi os países com mudança de zona ou regime (se houver)
- [ ] Os testes passaram (para rodar o CI neste pedido: fechar e reabrir o PR)
- [ ] Autorizo publicar: o **Merge** leva os dados ao `main` e o Render atualiza o ainu.systems

**Autorizar:** Merge. **Recusar:** fechar sem Merge e anotar o motivo num comentário; se a mudança continuar na fonte, o robô pede de novo no mês seguinte.

Protocolo completo: [`docs/protocolo_atualizacao.md`](https://github.com/{os.environ.get("GITHUB_REPOSITORY", "itibere-muarrek/Ainu-Narayama")}/blob/main/docs/protocolo_atualizacao.md)
"""


def relatorio(a) -> str:
    d = DIA[a.dia]
    niv = nivel_geral(a.nivel_vigia, a.nivel_resumo)
    vigia = Path(a.vigia).read_text(encoding="utf-8")
    if a.pr:
        resultado = f"**Há algo para autorizar:** {a.pr}"
    else:
        resultado = "**Nada mudou.** Nenhum pedido de autorização aberto."
    return f"""## Relatório do robô · {d['nome']} · {mes_ano()}

{resultado}

**Classificação: {ROTULO[niv]}**

{vigia}
Execução: {a.execucao}

Esta issue é aberta todo mês, mesmo sem mudança, para confirmar que o robô rodou. Pode fechar depois de ler; o relatório do mês seguinte fecha este automaticamente.
"""


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modo", choices=["pedido", "relatorio"])
    ap.add_argument("--dia", choices=sorted(DIA), required=True)
    ap.add_argument("--vigia", required=True)
    ap.add_argument("--nivel-vigia", default="verde")
    ap.add_argument("--resumo")
    ap.add_argument("--nivel-resumo")
    ap.add_argument("--testes", choices=["ok", "falhou"])
    ap.add_argument("--arquivos")
    ap.add_argument("--pr")
    ap.add_argument("--execucao", default="")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()
    txt = pedido(a) if a.modo == "pedido" else relatorio(a)
    Path(a.saida).write_text(txt, encoding="utf-8")
    print(txt)
    print(nivel_geral(a.nivel_vigia, a.nivel_resumo, "vermelho" if a.testes == "falhou" else None))


if __name__ == "__main__":
    main()
