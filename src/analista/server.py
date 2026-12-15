"""Servidor local do ARA 539 — só 127.0.0.1, só stdlib."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import HTML

PORTA = 5390


def _analise_publica(resultado):
    return {"resumo": resultado["resumo"], "tabela": resultado["tabela"]}


class Manipulador(BaseHTTPRequestHandler):
    def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
        dados = corpo if isinstance(corpo, bytes) else corpo.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._enviar(200, HTML, "text/html; charset=utf-8")
        elif self.path == "/api/health":
            self._enviar(200, json.dumps({"ok": True, "agente": "ara539",
                                           "versao": core.VERSAO, "porta": PORTA}))
        elif self.path == "/api/demo":
            r = core.analisar(core.ler_resultados(core.DEMO_CSV))
            self._enviar(200, json.dumps({"csv": core.DEMO_CSV,
                                           "analise": _analise_publica(r)},
                                          ensure_ascii=False))
        else:
            self._enviar(404, json.dumps({"erro": "rota não encontrada"}, ensure_ascii=False))

    def do_POST(self):
        if self.path != "/api/analisar":
            self._enviar(404, json.dumps({"erro": "rota não encontrada"}, ensure_ascii=False))
            return
        try:
            tamanho = int(self.headers.get("Content-Length") or 0)
            corpo = json.loads(self.rfile.read(tamanho) or b"{}")
            jogos = core.ler_resultados(str(corpo.get("csv", "")))
            self._enviar(200, json.dumps(_analise_publica(core.analisar(jogos)),
                                          ensure_ascii=False))
        except (ValueError, core.ErroAnalise) as e:
            self._enviar(400, json.dumps({"erro": str(e)}, ensure_ascii=False))

    def log_message(self, *args):
        pass


def servir(porta=PORTA):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 539 Analista Esportivo em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        servidor.server_close()
    return 0
