import json
import os
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from analista import core
from analista.cli import main
from analista.server import Manipulador


class TestNucleo(unittest.TestCase):
    def test_demo_valores(self):
        d = core.demo()
        self.assertEqual(d["resumo"]["jogos"], 15)
        self.assertEqual(d["resumo"]["gols"], 32)
        self.assertEqual(d["resumo"]["lider"], "Estrelas do Norte")
        lider = d["tabela"][0]
        self.assertEqual((lider["pontos"], lider["vitorias"], lider["saldo"]), (13, 4, 6))
        self.assertEqual(lider["aproveitamento"], 86.7)
        self.assertEqual(d["tabela"][-1]["time"], "Cometas")
        self.assertEqual(d["tabela"][-1]["pontos"], 2)

    def test_desempate_vitorias_depois_saldo(self):
        csv = ("mandante,visitante,gols_mandante,gols_visitante\n"
               "Alfa,Beta,1,0\nGama,Alfa,0,0\nBeta,Gama,5,0\n")
        # Alfa 4 pts; Beta e Gama 3 pts, Beta tem vitória e saldo melhor.
        tab = core.analisar(core.ler_resultados(csv))["tabela"]
        self.assertEqual([t["time"] for t in tab], ["Alfa", "Beta", "Gama"])

    def test_casa_fora_e_forma(self):
        r = core.analisar(core.ler_resultados(core.DEMO_CSV))
        aguias = next(t for t in r["tabela"] if t["time"] == "Águias do Vale")
        self.assertEqual(aguias["casa"]["jogos"], 3)
        self.assertEqual(aguias["fora"]["jogos"], 2)
        self.assertEqual(aguias["forma_recente"], "VEVDV")
        self.assertEqual(aguias["sequencia"], "1V")

    def test_elo_sobe_para_quem_vence(self):
        csv = ("mandante,visitante,gols_mandante,gols_visitante\n"
               "Alfa,Beta,3,0\n")
        tab = core.analisar(core.ler_resultados(csv))["tabela"]
        self.assertGreater(tab[0]["elo"], 1500)
        self.assertLess(tab[1]["elo"], 1500)
        self.assertAlmostEqual(tab[0]["elo"] + tab[1]["elo"], 3000, places=1)

    def test_confronto_direto(self):
        c = core.confronto(core.ler_resultados(core.DEMO_CSV),
                           "Estrelas do Norte", "Águias do Vale")
        self.assertEqual((c["jogos"], c["vitorias_a"], c["gols_a"], c["gols_b"]), (1, 1, 1, 0))

    def test_erros_de_csv(self):
        for ruim in ("", "a,b\n1,2\n",
                     "mandante,visitante,gols_mandante,gols_visitante\nAlfa,Alfa,1,0\n",
                     "mandante,visitante,gols_mandante,gols_visitante\nAlfa,Beta,x,0\n",
                     "mandante,visitante,gols_mandante,gols_visitante\nAlfa,Beta,-1,0\n"):
            with self.assertRaises(core.ErroAnalise):
                core.ler_resultados(ruim)

    def test_grafico_deterministico(self):
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        self.assertIn("Estrelas do Norte", core.grafico_svg())
        self.assertTrue(core.grafico_svg().startswith("<svg"))

    def test_cli_demo_e_versao(self):
        self.assertEqual(main(["--version"]), 0)
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["comando-que-nao-existe"]), 2)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), Manipulador)
        cls.porta = cls.servidor.server_address[1]
        cls.fio = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.fio.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, caminho):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health_e_ui(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(corpo)["ok"])
        status, html = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("SÚMULA OFICIAL", html)

    def test_api_demo_e_analisar(self):
        _, corpo = self._get("/api/demo")
        dados = json.loads(corpo)
        self.assertEqual(dados["analise"]["resumo"]["lider"], "Estrelas do Norte")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=json.dumps({"csv": "mandante,visitante,gols_mandante,gols_visitante\n"
                                    "Alfa,Beta,2,1\n"}).encode(),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            resultado = json.loads(r.read())
        self.assertEqual(resultado["tabela"][0]["time"], "Alfa")
        self.assertEqual(resultado["tabela"][0]["pontos"], 3)


if __name__ == "__main__":
    unittest.main()
