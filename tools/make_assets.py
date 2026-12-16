#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (960x540): o quarto de streamer
com os dados reais da demo; o GIF anima boca/piscada do avatar no monitor,
a chegada do alerta, o chat e o brilho do ring light."""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "..", "src"))
from vtuber import core
from PIL import Image, ImageDraw, ImageFont

W, H = 960, 540
PAREDE, PISO, ESCURO, CREME = (50, 37, 82), (36, 27, 58), (18, 12, 38), (244, 241, 234)
ROSA, CIANO, AMARELO, ROXO = (255, 93, 162), (57, 208, 216), (255, 209, 102), (123, 75, 183)
PELE, MADEIRA = (255, 227, 201), (107, 74, 47)


def fonte(tamanho, negrito=False):
    caminho = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
               else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if os.path.exists(caminho):
        return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def avatar(dr, cx, cy, escala, boca, piscando):
    """Avatar da demo desenhado com PIL dentro do monitor."""
    def p(x, y):
        return (cx + (x - 200) * escala, cy + (y - 200) * escala)
    def caixa(x0, y0, x1, y1):
        return [p(x0, y0), p(x1, y1)]
    dr.rounded_rectangle(caixa(104, 66, 296, 318), radius=60 * escala, fill=ROXO)
    dr.polygon([p(132, 104), p(118, 44), p(176, 74)], fill=ROXO)
    dr.polygon([p(268, 104), p(282, 44), p(224, 74)], fill=ROXO)
    dr.polygon([p(136, 92), p(130, 60), p(162, 76)], fill=(255, 179, 201))
    dr.polygon([p(264, 92), p(270, 60), p(238, 76)], fill=(255, 179, 201))
    dr.polygon([p(96, 400), p(110, 312), p(168, 296), p(200, 330),
                p(232, 296), p(290, 312), p(304, 400)], fill=ROSA)
    dr.ellipse(caixa(126, 108, 274, 276), fill=PELE)
    dr.polygon([p(122, 188), p(126, 96), p(200, 78), p(274, 96), p(278, 188),
                p(252, 128), p(224, 150), p(204, 118), p(178, 148),
                p(146, 124)], fill=ROXO)
    for ex in (156, 244):
        if piscando:
            dr.arc(caixa(ex - 18, 178, ex + 18, 206), 15, 165,
                   fill=(38, 32, 43), width=max(2, int(6 * escala)))
        else:
            dr.arc(caixa(ex - 18, 172, ex + 18, 204), 195, 345,
                   fill=(38, 32, 43), width=max(2, int(6 * escala)))
    dr.ellipse(caixa(125, 220, 155, 236), fill=(255, 179, 201))
    dr.ellipse(caixa(245, 220, 275, 236), fill=(255, 179, 201))
    ry = 2 + boca * 15
    dr.ellipse(caixa(185, 246 - ry, 215, 246 + ry), fill=(140, 59, 84))
    dr.rounded_rectangle(caixa(118, 356, 282, 390), radius=17 * escala,
                         fill=(38, 32, 43))
    dr.text(p(200, 373), "Luna Pixel", font=fonte(int(19 * escala) + 6, True),
            fill=(255, 255, 255), anchor="mm")


def cena(d, quadro=0, total=12):
    im = Image.new("RGB", (W, H), PAREDE)
    dr = ImageDraw.Draw(im, "RGBA")
    dr.rectangle([0, 400, W, H], fill=PISO)
    # fita LED e pôsteres na parede
    for i, cor in enumerate((ROSA, AMARELO, CIANO, ROSA, AMARELO, CIANO)):
        dr.rectangle([i * W // 6, 14, (i + 1) * W // 6, 20], fill=cor)
    dr.rectangle([36, 44, 128, 150], fill=ESCURO)
    dr.text((82, 76), "LIVE", font=fonte(22, True), fill=AMARELO, anchor="mm")
    dr.text((82, 106), "SEXTA 20h", font=fonte(15, True), fill=CREME, anchor="mm")
    dr.rectangle([36, 166, 128, 252], fill=ESCURO)
    dr.text((82, 198), "EMOTES", font=fonte(17, True), fill=CIANO, anchor="mm")
    dr.text((82, 226), "★ ★ ★", font=fonte(16), fill=ROSA, anchor="mm")
    # prateleira com livros
    dr.rectangle([700, 128, 930, 138], fill=ESCURO)
    for i, cor in enumerate(((164, 74, 63), (201, 162, 39), (79, 119, 45),
                             (94, 84, 142), ROSA, CIANO)):
        h = 52 + (i * 11) % 26
        dr.rectangle([712 + i * 34, 128 - h, 738 + i * 34, 128], fill=cor)
    # monitor com a cena da demo
    dr.rounded_rectangle([150, 66, 700, 396], 16, fill=(13, 10, 28))
    dr.rectangle([168, 84, 682, 364], fill=(36, 27, 58))
    dr.rectangle([168, 84, 682, 300], fill=PAREDE)
    dr.rectangle([186, 104, 262, 206], fill=ESCURO)
    dr.ellipse([206, 122, 242, 158], fill=ROSA)
    dr.rectangle([576, 108, 660, 168], fill=ROSA)
    boca = 0.45 + 0.4 * math.sin(quadro / total * 2 * math.pi * 2)
    avatar(dr, 392, 190, 0.68, max(0.05, boca), quadro in (5, 11))
    # tema (lower third) e chat aparecendo
    dr.rounded_rectangle([182, 320, 470, 356], 8, fill=(20, 16, 31, 225))
    dr.text((196, 338), d["tema"], font=fonte(16, True), fill=CREME, anchor="lm")
    dr.rounded_rectangle([508, 214, 672, 356], 10, fill=(20, 16, 31, 215))
    dr.text((522, 232), "CHAT", font=fonte(14, True), fill=AMARELO)
    visiveis = 1 + min(3, quadro // 3) if total > 1 else 4
    for i, m in enumerate(d["chat"][:visiveis]):
        linha = f"{m['usuario']}: {m['texto']}"
        linha = linha[:22] + "…" if len(linha) > 23 else linha
        dr.text((522, 258 + i * 24), linha,
                font=fonte(12), fill=CREME)
    # alerta deslizando de cima
    if total == 1 or quadro >= 3:
        deslize = 1.0 if total == 1 else min(1.0, (quadro - 2) / 3)
        ay = 84 - 64 * (1 - deslize)
        dr.rounded_rectangle([270, ay, 580, ay + 56], 12, fill=(38, 32, 43, 240))
        dr.rectangle([270, ay, 280, ay + 56], fill=ROSA)
        dr.text((425, ay + 18), "Novo seguidor!", font=fonte(18, True),
                fill=AMARELO, anchor="mm")
        dr.text((425, ay + 40), "bia_dev — bem-vinda!", font=fonte(14),
                fill=CREME, anchor="mm")
    dr.text((425, 381), "P I X E L V I E W   2 7", font=fonte(12),
            fill=(141, 127, 184), anchor="mm")
    dr.polygon([(392, 396), (458, 396), (486, 428), (364, 428)], fill=(13, 10, 28))
    # ring light com brilho pulsante
    brilho = 0.75 + 0.25 * math.sin(quadro / total * 2 * math.pi)
    for raio, alfa in ((86, 40), (76, 70)):
        dr.ellipse([792 - raio, 196 - raio, 792 + raio, 196 + raio],
                   outline=(255, 240, 200, int(alfa * brilho)), width=16)
    dr.ellipse([730, 134, 854, 258], outline=(255, 248, 230), width=15)
    dr.line([792, 262, 792, 428], fill=ESCURO, width=7)
    dr.line([792, 428, 748, 462], fill=ESCURO, width=6)
    dr.line([792, 428, 836, 462], fill=ESCURO, width=6)
    # mesa, teclado, microfone e caneca
    dr.rectangle([90, 428, 880, 452], fill=MADEIRA)
    dr.rectangle([90, 452, 880, H], fill=(84, 56, 31))
    dr.rounded_rectangle([300, 462, 620, 516], 8, fill=(38, 32, 43))
    for linha in range(3):
        for col in range(12):
            cor = ROSA if (linha * 12 + col) % 11 == 0 else (
                CIANO if (linha * 12 + col) % 7 == 0 else (61, 53, 80))
            x, y = 312 + col * 25, 470 + linha * 15
            dr.rounded_rectangle([x, y, x + 20, y + 11], 3, fill=cor)
    dr.line([128, 452, 146, 404], fill=ESCURO, width=7)
    dr.rounded_rectangle([118, 330, 164, 404], 22, fill=(38, 32, 43))
    for i in range(5):
        dr.line([124, 346 + i * 12, 158, 346 + i * 12], fill=(141, 127, 184),
                width=3)
    dr.ellipse([135, 410, 147, 422], fill=(255, 51, 85))
    dr.rounded_rectangle([648, 466, 692, 512], 6, fill=AMARELO)
    dr.arc([682, 476, 714, 504], -80, 80, fill=AMARELO, width=6)
    dr.text((36, H - 26), "ARA 842 · VTuber Studio · 127.0.0.1:8420",
            font=fonte(15, True), fill=CREME)
    dr.rounded_rectangle([812, 34, 926, 66], 6, fill=(214, 51, 108))
    dr.text((869, 50), "● AO VIVO", font=fonte(16, True), fill=(255, 255, 255),
            anchor="mm")
    return im


def main():
    d = core.demo()
    pasta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                         "assets")
    os.makedirs(pasta, exist_ok=True)
    cena(d, 0, 1).save(os.path.join(pasta, "print.png"))
    quadros = [cena(d, i, 12) for i in range(12)]
    quadros[0].save(os.path.join(pasta, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=140, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
