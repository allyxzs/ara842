import contextlib
import io
import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from vtuber import core
from vtuber.cli import main
from vtuber.server import fazer_handler


class TestAvatar(unittest.TestCase):
    def test_padrao_e_cores(self):
        svg = core.avatar_svg({"nome": "Luna", "cor_cabelo": "#ABCDEF"})
        self.assertIn("#abcdef", svg)
        self.assertIn(">Luna</text>", svg)
        self.assertTrue(svg.startswith("<svg"))

    def test_expressoes_mudam_o_desenho(self):
        svgs = {e: core.avatar_svg({"expressao": e})
                for e in core.EXPRESSOES}
        self.assertEqual(len(set(svgs.values())), len(core.EXPRESSOES))

    def test_cabelos_e_acessorios(self):
        for cabelo in core.ESTILOS_CABELO:
            self.assertIn("<svg", core.avatar_svg({"cabelo": cabelo}))
        for acessorio in core.ACESSORIOS:
            self.assertIn("<svg", core.avatar_svg({"acessorio": acessorio}))

    def test_boca_abertura(self):
        fechada = core.avatar_svg({"expressao": "neutra", "boca_abertura": 0})
        aberta = core.avatar_svg({"expressao": "neutra", "boca_abertura": 1})
        self.assertIn('ry="2.0"', fechada)
        self.assertIn('ry="17.0"', aberta)

    def test_nome_escapado(self):
        svg = core.avatar_svg({"nome": "<script>x</script>"})
        self.assertNotIn("<script>", svg)
        self.assertIn("&lt;script&gt;", svg)

    def test_validacao(self):
        for bruto in ({"cor_cabelo": "roxo"}, {"cabelo": "careca"},
                      {"expressao": "dormindo"}, {"pele": "verde"},
                      {"boca_abertura": 2}, {"inclinacao": 90},
                      {"acessorio": "chapeu"}):
            with self.assertRaises(core.ErroVTuber, msg=str(bruto)):
                core.validar_avatar(bruto)


class TestCenaEOverlays(unittest.TestCase):
    def test_cenarios_distintos(self):
        cenas = {c: core.cena_svg({}, c) for c in core.CENARIOS}
        self.assertEqual(len(set(cenas.values())), len(core.CENARIOS))
        for cena in cenas.values():
            self.assertIn('viewBox="0 0 800 450"', cena)

    def test_cenario_invalido(self):
        with self.assertRaises(core.ErroVTuber):
            core.cena_svg({}, "castelo")

    def test_chat_e_alerta_na_cena(self):
        cena = core.cena_svg(
            {}, "quarto_neon",
            chat=[{"usuario": "bia", "texto": "oi <3"}],
            alerta={"tipo": "raid", "nome": "canal_amigo"},
            tema="Live de teste")
        self.assertIn("CHAT", cena)
        self.assertIn("bia: oi &lt;3", cena)
        self.assertIn("Raid chegando!", cena)
        self.assertIn("Live de teste", cena)

    def test_overlays(self):
        self.assertIn("Novo seguidor!", core.overlay_svg(
            "alerta", {"tipo": "seguidor", "nome": "bia"}))
        self.assertIn("JÁ VOLTO", core.overlay_svg("ja_volto"))
        self.assertIn("JÁ VAI COMEÇAR", core.overlay_svg("comecando"))
        with self.assertRaises(core.ErroVTuber):
            core.overlay_svg("banner")
        with self.assertRaises(core.ErroVTuber):
            core.validar_chat([{"usuario": "", "texto": "oi"}])


class TestRoteiroEPlano(unittest.TestCase):
    def test_roteiro_padrao_soma_e_horarios(self):
        r = core.roteiro_live("Tema", "20:00", 90)
        self.assertEqual(sum(b["duracao_min"] for b in r["blocos"]), 90)
        self.assertEqual(r["blocos"][0]["inicio"], "20:00")
        self.assertEqual(r["fim"], "21:30")
        self.assertEqual(len(r["checklist"]), 8)

    def test_roteiro_vira_meia_noite(self):
        r = core.roteiro_live("Madrugada", "23:30", 60)
        self.assertEqual(r["fim"], "00:30")

    def test_segmentos_proprios(self):
        r = core.roteiro_live("Tema", "19:00", 60, segmentos=[
            {"titulo": "Speedrun", "duracao_min": 45, "objetivo": "Zerar"},
            {"titulo": "Bate-papo", "duracao_min": 15}])
        self.assertEqual([b["titulo"] for b in r["blocos"]],
                         ["Speedrun", "Bate-papo"])
        with self.assertRaises(core.ErroVTuber):
            core.roteiro_live("Tema", "19:00", 60, segmentos=[
                {"titulo": "Curto", "duracao_min": 10}])

    def test_roteiro_invalido(self):
        with self.assertRaises(core.ErroVTuber):
            core.roteiro_live("Tema", "25:00", 90)
        with self.assertRaises(core.ErroVTuber):
            core.roteiro_live("Tema", "20:00", 5)

    def test_contraste(self):
        self.assertEqual(core.contraste("#000000", "#ffffff"), 21.0)
        self.assertEqual(core.contraste("#ff5da2", "#ff5da2"), 1.0)

    def test_planejar_resumo_e_avisos(self):
        plano = core.planejar({"duracao_min": 240, "avatar":
                               {"boca_abertura": 0}})
        self.assertEqual(plano["resumo"]["duracao_min"], 240)
        self.assertTrue(any("pausas" in a for a in plano["avisos"]))
        self.assertTrue(any("Boca fechada" in a for a in plano["avisos"]))
        self.assertIsNone(plano["overlays"]["alerta"])


class TestDemoGraficoCLI(unittest.TestCase):
    def test_demo_deterministica(self):
        self.assertEqual(core.demo(), core.demo())
        d = core.demo()
        self.assertEqual(d["data_referencia"], "2026-12-15")
        self.assertEqual(d["resumo"]["avatar"], "Luna Pixel")
        self.assertEqual(d["resumo"]["fim"], "21:30")

    def test_grafico_deterministico(self):
        g = core.grafico_svg()
        self.assertEqual(g, core.grafico_svg())
        self.assertIn("Tema principal", g)
        self.assertIn("40 min", g)

    def test_cli_demo_e_planejar(self):
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            self.assertEqual(main(["demo"]), 0)
        self.assertIn("Luna Pixel", saida.getvalue())
        exemplo = os.path.join(os.path.dirname(__file__), "..",
                               "exemplo", "live.json")
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            self.assertEqual(main(["planejar", exemplo]), 0)
        self.assertIn("20:27–21:07", saida.getvalue())

    def test_cli_erro(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(main(["planejar", "/nao/existe.json"]), 1)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def _get(self, rota):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{rota}", timeout=5) as r:
            return r.status, r.read().decode("utf-8")

    def test_health(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara842", "porta": 8420})

    def test_demo(self):
        status, corpo = self._get("/api/demo")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo)["resumo"]["avatar"], "Luna Pixel")

    def test_pagina_quarto(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        for trecho in ("VTuber Studio", "Ring light", "Microfone",
                        "Prancheta de produção", "127.0.0.1:8420"):
            self.assertIn(trecho, corpo)

    def test_post_planejar(self):
        dados = json.dumps({"cenario": "praia", "duracao_min": 60,
                            "avatar": {"nome": "Sol"}}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/planejar", data=dados,
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            plano = json.loads(r.read().decode("utf-8"))
        self.assertEqual(plano["resumo"]["cenario"], "Praia")
        self.assertIn("Sol", plano["cena_svg"])

    def test_post_invalido_e_404(self):
        dados = json.dumps({"cenario": "lua"}).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/planejar", data=dados,
            headers={"Content-Type": "application/json"}, method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(ctx.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/api/nada")
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
