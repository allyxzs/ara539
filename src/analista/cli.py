"""CLI do ARA 539 — Analista Esportivo."""
import argparse
import json
import sys
from pathlib import Path

from . import core
from .server import PORTA, servir

AJUDA = """ARA 539 Analista Esportivo — a mesa do comentarista, com a súmula na mão.

Uso: ara539 <comando> [opções]

Comandos:
  demo                     liga fictícia de 6 times, offline e determinística
  tabela ARQUIVO.csv       classificação a partir dos seus resultados
  confronto A B [ARQ.csv]  histórico direto entre dois times
  grafico [ARQUIVO]        gera assets/grafico.svg (ou o caminho dado)
  serve [--porta N]        mesa web em 127.0.0.1:5390
  --version                versão
  help                     esta ajuda

CSV: rodada,mandante,visitante,gols_mandante,gols_visitante (rodada opcional).
Sem dados ao vivo e sem rede: os placares são os que você fornecer.
"""


def _imprimir_tabela(resultado):
    print(f"{'#':>2} {'Time':<22} {'P':>3} {'J':>2} {'V':>2} {'E':>2} {'D':>2} "
          f"{'GP':>3} {'GC':>3} {'SG':>4} {'%':>5}  {'Forma':<6} Elo")
    for t in resultado["tabela"]:
        print(f"{t['posicao']:>2} {t['time']:<22} {t['pontos']:>3} {t['jogos']:>2} "
              f"{t['vitorias']:>2} {t['empates']:>2} {t['derrotas']:>2} "
              f"{t['gols_pro']:>3} {t['gols_contra']:>3} {t['saldo']:>+4} "
              f"{t['aproveitamento']:>5}  {t['forma_recente']:<6} {t['elo']:.0f}")
    s = resultado["resumo"]
    print(f"\n{s['jogos']} jogos · {s['gols']} gols ({s['media_gols_jogo']}/jogo) · "
          f"mandante {s['vitorias_mandante']}V, {s['empates']} empates, "
          f"visitante {s['vitorias_visitante']}V · líder: {s['lider']}")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "-V", "version"):
        print(f"ara539 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    try:
        if comando == "demo":
            print(json.dumps(core.demo(), ensure_ascii=False, indent=2))
        elif comando == "tabela":
            if not resto:
                raise core.ErroAnalise("informe o arquivo CSV de resultados")
            jogos = core.ler_resultados(Path(resto[0]).read_text(encoding="utf-8"))
            _imprimir_tabela(core.analisar(jogos))
        elif comando == "confronto":
            if len(resto) < 2:
                raise core.ErroAnalise("uso: ara539 confronto TIME_A TIME_B [arquivo.csv]")
            texto = (Path(resto[2]).read_text(encoding="utf-8")
                     if len(resto) > 2 else core.DEMO_CSV)
            c = core.confronto(core.ler_resultados(texto), resto[0], resto[1])
            print(f"{c['a']} × {c['b']}: {c['jogos']} jogo(s) · "
                  f"{c['vitorias_a']}V de {c['a']}, {c['empates']} empate(s), "
                  f"{c['vitorias_b']}V de {c['b']} · gols {c['gols_a']}×{c['gols_b']}")
        elif comando == "grafico":
            destino = Path(resto[0]) if resto else Path("assets/grafico.svg")
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(core.grafico_svg(), encoding="utf-8")
            print(f"Gráfico gerado em {destino}")
        elif comando == "serve":
            p = argparse.ArgumentParser(prog="ara539 serve")
            p.add_argument("--porta", type=int, default=PORTA)
            return servir(p.parse_args(resto).porta)
        else:
            print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (core.ErroAnalise, OSError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
