"""Núcleo do ARA 539 — Analista Esportivo.

Tabela, forma, mandante/visitante, ataque/defesa e Elo a partir de
resultados que VOCÊ fornece (CSV local). Sem dados ao vivo, sem rede,
sem fingir integração: quem traz os placares é você.
"""
import csv
import io
import math
from collections import defaultdict

VERSAO = "1.0.0"

DEMO_CSV = """rodada,mandante,visitante,gols_mandante,gols_visitante
1,Águias do Vale,Bravos do Porto,2,0
1,Cometas,Dragões do Sul,1,1
1,Estrelas do Norte,Farol Atlético,3,1
2,Bravos do Porto,Cometas,1,0
2,Dragões do Sul,Estrelas do Norte,0,2
2,Farol Atlético,Águias do Vale,1,1
3,Águias do Vale,Dragões do Sul,2,1
3,Cometas,Estrelas do Norte,0,1
3,Bravos do Porto,Farol Atlético,2,2
4,Estrelas do Norte,Águias do Vale,1,0
4,Farol Atlético,Cometas,0,0
4,Dragões do Sul,Bravos do Porto,1,2
5,Águias do Vale,Cometas,3,0
5,Bravos do Porto,Estrelas do Norte,1,1
5,Dragões do Sul,Farol Atlético,2,0
"""


class ErroAnalise(ValueError):
    pass


def ler_resultados(texto):
    """Lê CSV com cabeçalho mandante,visitante,gols_mandante,gols_visitante
    (rodada opcional). Linhas em branco e comentários # são ignorados."""
    linhas = [l for l in texto.splitlines() if l.strip() and not l.strip().startswith("#")]
    if not linhas:
        raise ErroAnalise("nenhum resultado informado")
    leitor = csv.DictReader(io.StringIO("\n".join(linhas)))
    campos = {(c or "").strip().lower() for c in (leitor.fieldnames or [])}
    obrig = {"mandante", "visitante", "gols_mandante", "gols_visitante"}
    if not obrig.issubset(campos):
        raise ErroAnalise("cabeçalho precisa de: mandante,visitante,gols_mandante,gols_visitante")
    jogos = []
    for i, reg in enumerate(leitor, start=2):
        r = {(k or "").strip().lower(): (v or "").strip() for k, v in reg.items()}
        if not r.get("mandante") and not r.get("visitante"):
            continue
        if not r.get("mandante") or not r.get("visitante"):
            raise ErroAnalise(f"linha {i}: mandante e visitante são obrigatórios")
        if r["mandante"] == r["visitante"]:
            raise ErroAnalise(f"linha {i}: um time não joga contra si mesmo")
        try:
            gm, gv = int(r["gols_mandante"]), int(r["gols_visitante"])
        except ValueError:
            raise ErroAnalise(f"linha {i}: gols devem ser inteiros") from None
        if gm < 0 or gv < 0 or gm > 99 or gv > 99:
            raise ErroAnalise(f"linha {i}: gols fora do intervalo 0–99")
        rodada = None
        if r.get("rodada"):
            try:
                rodada = int(r["rodada"])
            except ValueError:
                raise ErroAnalise(f"linha {i}: rodada deve ser inteira") from None
        jogos.append({"rodada": rodada, "mandante": r["mandante"],
                      "visitante": r["visitante"],
                      "gols_mandante": gm, "gols_visitante": gv})
    if not jogos:
        raise ErroAnalise("nenhum jogo válido no CSV")
    return jogos


def _novo_time(nome):
    return {"time": nome, "jogos": 0, "vitorias": 0, "empates": 0, "derrotas": 0,
            "gols_pro": 0, "gols_contra": 0, "pontos": 0,
            "casa": {"jogos": 0, "pontos": 0, "gols_pro": 0, "gols_contra": 0},
            "fora": {"jogos": 0, "pontos": 0, "gols_pro": 0, "gols_contra": 0},
            "forma": [], "elo": 1500.0}


def _registrar(t, gf, ga, onde):
    t["jogos"] += 1
    t["gols_pro"] += gf
    t["gols_contra"] += ga
    t[onde]["jogos"] += 1
    t[onde]["gols_pro"] += gf
    t[onde]["gols_contra"] += ga
    if gf > ga:
        t["vitorias"] += 1; pts = 3; letra = "V"
    elif gf == ga:
        t["empates"] += 1; pts = 1; letra = "E"
    else:
        t["derrotas"] += 1; pts = 0; letra = "D"
    t["pontos"] += pts
    t[onde]["pontos"] += pts
    t["forma"].append(letra)


def analisar(jogos):
    """Tabela ordenada (pontos, vitórias, saldo, gols pró, nome),
    aproveitamento, médias, forma recente e Elo (K=20, mando +60)."""
    times = {}
    for j in jogos:
        for nome in (j["mandante"], j["visitante"]):
            times.setdefault(nome, _novo_time(nome))
        m, v = times[j["mandante"]], times[j["visitante"]]
        gm, gv = j["gols_mandante"], j["gols_visitante"]
        # Elo antes de registrar: esperado com vantagem de mando de 60.
        esp_m = 1.0 / (1.0 + 10 ** ((v["elo"] - (m["elo"] + 60)) / 400))
        real_m = 1.0 if gm > gv else (0.5 if gm == gv else 0.0)
        # Margem de gols pesa um pouco (log), padrão em ratings de futebol.
        peso = 20 * (1 + math.log1p(abs(gm - gv)) / 2)
        delta = peso * (real_m - esp_m)
        m["elo"] += delta
        v["elo"] -= delta
        _registrar(m, gm, gv, "casa")
        _registrar(v, gv, gm, "fora")

    tabela = []
    for t in times.values():
        t = dict(t)
        t["saldo"] = t["gols_pro"] - t["gols_contra"]
        t["aproveitamento"] = round(100 * t["pontos"] / (3 * t["jogos"]), 1) if t["jogos"] else 0.0
        t["media_gols_pro"] = round(t["gols_pro"] / t["jogos"], 2) if t["jogos"] else 0.0
        t["media_gols_contra"] = round(t["gols_contra"] / t["jogos"], 2) if t["jogos"] else 0.0
        t["forma_recente"] = "".join(t["forma"][-5:])
        # Sequência atual (ex.: "3V", "2E", "1D").
        seq = 0
        for letra in reversed(t["forma"]):
            if letra == t["forma"][-1]:
                seq += 1
            else:
                break
        t["sequencia"] = f"{seq}{t['forma'][-1]}" if t["forma"] else "—"
        t["elo"] = round(t["elo"], 1)
        tabela.append(t)
    tabela.sort(key=lambda t: (-t["pontos"], -t["vitorias"], -t["saldo"],
                               -t["gols_pro"], t["time"].lower()))
    for i, t in enumerate(tabela, start=1):
        t["posicao"] = i

    total_gols = sum(j["gols_mandante"] + j["gols_visitante"] for j in jogos)
    vitorias_mandante = sum(1 for j in jogos if j["gols_mandante"] > j["gols_visitante"])
    empates = sum(1 for j in jogos if j["gols_mandante"] == j["gols_visitante"])
    resumo = {
        "jogos": len(jogos), "times": len(tabela), "gols": total_gols,
        "media_gols_jogo": round(total_gols / len(jogos), 2),
        "vitorias_mandante": vitorias_mandante, "empates": empates,
        "vitorias_visitante": len(jogos) - vitorias_mandante - empates,
        "melhor_ataque": max(tabela, key=lambda t: (t["gols_pro"], -t["posicao"]))["time"],
        "melhor_defesa": min(tabela, key=lambda t: (t["gols_contra"], t["posicao"]))["time"],
        "lider": tabela[0]["time"],
    }
    return {"tabela": tabela, "resumo": resumo, "jogos": jogos}


def confronto(jogos, a, b):
    """Histórico direto entre dois times nos resultados fornecidos."""
    diretos = [j for j in jogos if {j["mandante"], j["visitante"]} == {a, b}]
    va = sum(1 for j in diretos
             if (j["mandante"] == a and j["gols_mandante"] > j["gols_visitante"])
             or (j["visitante"] == a and j["gols_visitante"] > j["gols_mandante"]))
    vb = sum(1 for j in diretos
             if (j["mandante"] == b and j["gols_mandante"] > j["gols_visitante"])
             or (j["visitante"] == b and j["gols_visitante"] > j["gols_mandante"]))
    ga = sum(j["gols_mandante"] if j["mandante"] == a else j["gols_visitante"] for j in diretos)
    gb = sum(j["gols_mandante"] if j["mandante"] == b else j["gols_visitante"] for j in diretos)
    return {"a": a, "b": b, "jogos": len(diretos), "vitorias_a": va,
            "vitorias_b": vb, "empates": len(diretos) - va - vb,
            "gols_a": ga, "gols_b": gb, "partidas": diretos}


def demo():
    r = analisar(ler_resultados(DEMO_CSV))
    return {"agente": "ARA 539 Analista Esportivo", "versao": VERSAO,
            "fonte": "liga fictícia de demonstração (6 times, 15 jogos) — nenhum dado ao vivo",
            "resumo": r["resumo"],
            "tabela": [{k: t[k] for k in ("posicao", "time", "pontos", "jogos", "vitorias",
                                          "empates", "derrotas", "gols_pro", "gols_contra",
                                          "saldo", "aproveitamento", "forma_recente",
                                          "sequencia", "elo")} for t in r["tabela"]]}


def grafico_svg(resultado=None):
    """Gráfico de barras de pontos + Elo, gerado pelo próprio código."""
    r = resultado or analisar(ler_resultados(DEMO_CSV))
    tab = r["tabela"]
    largura, altura = 820, 120 + 44 * len(tab)
    max_pts = max(t["pontos"] for t in tab) or 1
    linhas = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}" role="img">',
        f'<rect width="{largura}" height="{altura}" fill="#101820"/>',
        '<text x="36" y="44" font-family="monospace" font-size="24" fill="#f4d35e">'
        'ARA 539 · SÚMULA — PONTOS DA LIGA (DEMO)</text>',
        '<text x="36" y="70" font-family="monospace" font-size="13" fill="#9fb3c8">'
        'liga fictícia de 6 times · barra = pontos · selo = Elo</text>',
    ]
    cores = ["#f4d35e", "#7fd1ae", "#6ec1e4", "#e8a2bf", "#c9b8e8", "#f2a65a"]
    for i, t in enumerate(tab):
        y = 96 + 44 * i
        w = int(430 * t["pontos"] / max_pts)
        cor = cores[i % len(cores)]
        nome = t["time"].replace("&", "&amp;").replace("<", "&lt;")
        linhas += [
            f'<text x="36" y="{y + 20}" font-family="monospace" font-size="15" fill="#eef3f8">'
            f'{t["posicao"]}º {nome}</text>',
            f'<rect x="300" y="{y}" width="{w}" height="26" rx="3" fill="{cor}"/>',
            f'<text x="{308 + w}" y="{y + 19}" font-family="monospace" font-size="15" '
            f'fill="#eef3f8">{t["pontos"]} pts · Elo {t["elo"]:.0f} · {t["forma_recente"]}</text>',
        ]
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"
