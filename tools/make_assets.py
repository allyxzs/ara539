#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) do ARA 539 com PIL.

Cena: mesa de comentarista — monitor do estúdio, súmula de papel com a
tabela real da demo e microfone. No GIF, o selo do estúdio pisca e a
linha do líder é destacada em varredura.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from analista.core import analisar, ler_resultados, DEMO_CSV  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTE_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def f(caminho, tam):
    return ImageFont.truetype(caminho, tam)


def cena(quadro=0):
    img = Image.new("RGB", (820, 460), (11, 17, 25))
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(460):  # vinheta do estúdio
        d.line([(0, i), (820, i)], fill=(11 + i // 28, 17 + i // 24, 25 + i // 20))
    d.rounded_rectangle([28, 24, 792, 436], 16, fill=(16, 24, 32), outline=(51, 71, 95), width=4)
    d.text((52, 44), "ARA 539 · ANALISTA ESPORTIVO", font=f(FONTE, 27), fill=(244, 211, 94))
    d.text((52, 80), "mesa de comentarista — a súmula manda", font=f(FONTE_R, 16), fill=(159, 179, 200))
    # selo do estúdio piscando
    if quadro % 4 < 3:
        d.rounded_rectangle([640, 42, 762, 78], 5, fill=(192, 57, 43))
        d.text((656, 50), "ESTÚDIO", font=f(FONTE, 19), fill=(255, 255, 255))
    d.text((640, 84), "nada é ao vivo", font=f(FONTE_R, 12), fill=(159, 179, 200))
    # súmula de papel
    d.rounded_rectangle([52, 118, 560, 412], 5, fill=(253, 246, 227))
    for y in range(168, 406, 34):
        d.line([(66, y), (546, y)], fill=(231, 220, 192), width=2)
    d.text((70, 130), "SÚMULA OFICIAL — CLASSIFICAÇÃO", font=f(MONO, 17), fill=(38, 48, 60))
    tabela = analisar(ler_resultados(DEMO_CSV))["tabela"]
    cores_forma = {"V": (46, 139, 87), "E": (138, 141, 147), "D": (192, 57, 43)}
    for i, t in enumerate(tabela):
        y = 172 + 38 * i
        if i == 0:  # destaque do líder varrendo
            largura = 480 if quadro >= 6 else 60 + 70 * quadro
            d.rectangle([62, y - 4, 62 + min(largura, 488), y + 28], fill=(244, 211, 94, 110))
        d.text((70, y), f"{t['posicao']}º {t['time']}", font=f(MONO, 15), fill=(38, 48, 60))
        d.text((330, y), f"{t['pontos']} pts", font=f(MONO, 15), fill=(38, 48, 60))
        for j, letra in enumerate(t["forma_recente"]):
            x = 408 + 24 * j
            d.ellipse([x, y, x + 19, y + 19], fill=cores_forma[letra])
            d.text((x + 5, y + 3), letra, font=f(FONTE, 11), fill=(255, 255, 255))
    # microfone
    cx = 672
    d.rounded_rectangle([cx - 26, 150, cx + 26, 238], 26, fill=(58, 74, 95), outline=(11, 17, 25), width=3)
    for y in range(168, 230, 14):
        d.line([(cx - 22, y), (cx + 22, y)], fill=(16, 24, 32), width=3)
    d.rectangle([cx - 4, 238, cx + 4, 330], fill=(58, 74, 95))
    d.rounded_rectangle([cx - 52, 330, cx + 52, 344], 7, fill=(36, 52, 77))
    d.text((cx - 66, 360), "líder: Estrelas", font=f(FONTE, 15), fill=(127, 209, 174))
    d.text((cx - 66, 382), "do Norte · 13 pts", font=f(FONTE, 15), fill=(127, 209, 174))
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(10).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(i) for i in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=220, loop=0)
    print("assets/print.png e assets/demo.gif gerados (820x460, 12 quadros)")


if __name__ == "__main__":
    main()
