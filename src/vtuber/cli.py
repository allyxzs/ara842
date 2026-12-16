import argparse
import json
import os
import sys

from . import __version__, core
from .server import servir


def _imprimir_plano(plano):
    r = plano["resumo"]
    print(f"Avatar {r['avatar']} no cenário {r['cenario']} — "
          f"“{plano['tema']}”")
    print(f"Live {r['inicio']}–{r['fim']} ({r['duracao_min']} min, "
          f"{r['blocos']} blocos) · chat de exemplo: "
          f"{r['mensagens_chat']} mensagens · alerta: {r['alerta'] or '—'}")
    for b in plano["roteiro"]["blocos"]:
        print(f"  {b['inicio']}–{b['fim']}  {b['titulo']} "
              f"({b['duracao_min']} min) — {b['objetivo']}")
    print(f"Cena SVG: {r['cena_svg_bytes']} bytes · "
          f"sha256 {r['cena_svg_sha256']}… · contraste texto/cenário "
          f"{r['contraste_texto_cenario']}:1")
    for aviso in plano["avisos"]:
        print(f"  aviso: {aviso}")


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara842",
        description="ARA 842 VTuber Studio — avatar, cenário, overlays e "
                    "roteiro de live, 100% local.")
    p.add_argument("--version", action="version",
                   version=f"ARA 842 VTuber Studio {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    g = sub.add_parser("grafico", help="gera o SVG do roteiro da demo")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="quarto de streamer em 127.0.0.1:8420")
    s.add_argument("--porta", type=int, default=8420)
    pl = sub.add_parser("planejar",
                        help="planeja a live a partir de um JSON")
    pl.add_argument("arquivo", help="JSON com avatar/cenario/tema/chat…")
    pl.add_argument("--json", action="store_true",
                    help="imprime o plano completo em JSON")
    pl.add_argument("--svg", metavar="SAIDA",
                    help="também escreve a cena SVG neste arquivo")
    args = p.parse_args(argv)
    try:
        if args.comando in (None, "demo"):
            d = core.demo()
            print(f"ARA 842 · VTuber Studio — demo ({d['data_referencia']})")
            _imprimir_plano(d)
            print(f"Checklist pré-live: {len(d['roteiro']['checklist'])} itens")
        elif args.comando == "grafico":
            pasta = os.path.dirname(os.path.abspath(args.arquivo))
            os.makedirs(pasta, exist_ok=True)
            with open(args.arquivo, "w", encoding="utf-8") as f:
                f.write(core.grafico_svg())
            print(f"gráfico escrito em {args.arquivo}")
        elif args.comando == "serve":
            servir(args.porta)
        elif args.comando == "planejar":
            with open(args.arquivo, encoding="utf-8") as f:
                entrada = json.load(f)
            plano = core.planejar(entrada)
            if args.svg:
                pasta = os.path.dirname(os.path.abspath(args.svg))
                os.makedirs(pasta, exist_ok=True)
                with open(args.svg, "w", encoding="utf-8") as f:
                    f.write(plano["cena_svg"])
            if args.json:
                print(json.dumps(plano, ensure_ascii=False, indent=2))
            else:
                _imprimir_plano(plano)
                if args.svg:
                    print(f"Cena escrita em {args.svg}")
    except (core.ErroVTuber, OSError, ValueError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
