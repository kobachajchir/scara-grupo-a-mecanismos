# -*- coding: utf-8 -*-
"""Agrega a las capturas de Inventor una escala de colores legible a tamano de informe (mismos limites que la barra nativa). Salida: Capturas/*_r.jpg"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
CAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Capturas')
MAX = {'F1_cordon_general_malla': 3, 'F1_cordon_detalle_malla': 3, 'F2_agujeros_general_h1': 3.5, 'F2_agujero2_malla_h1': 3.5, 'F3_precarga_general_malla': 20}
F = ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf', 62)
if len(sys.argv) == 2:
    # La captura a 1000 kgf conserva la escala nativa y el total de nodos.
    im = Image.open(sys.argv[1]).convert('RGB')
    leyenda = im.crop((390, 145, 620, 922))
    brida = im.crop((773, 145, 1534, 922))
    o = Image.new('RGB', (leyenda.width + brida.width, brida.height))
    o.paste(leyenda, (0, 0))
    o.paste(brida, (leyenda.width, 0))
    o.save(os.path.join(CAP, 'F3_precarga_1000_malla_r.jpg'), quality=94)
    sys.exit(0)
for n, m in MAX.items():
    im = Image.open(os.path.join(CAP, n + '.png')).convert('RGB')
    im = im.crop((260, 0, im.width, im.height))                    # saca la barra nativa, ilegible al reducir
    A = 330
    o = Image.new('RGB', (im.width + A, im.height), 'white')
    o.paste(im, (A, 0))
    h = 1000
    t = np.linspace(1, 0, h)[:, None]
    x = np.array([0, .25, .5, .75, 1])
    c = np.array([[0, 0, 255], [0, 255, 255], [0, 255, 0], [255, 255, 0], [255, 0, 0]])
    b = np.stack([np.interp(t[:, 0], x, c[:, k]) for k in range(3)], 1)[:, None, :].repeat(85, 1).astype('uint8')
    o.paste(Image.fromarray(b), (30, 330))
    d = ImageDraw.Draw(o)
    d.text((20, 120), 'Von Mises', font=F, fill='black')
    d.text((20, 200), '[MPa]', font=F, fill='black')
    for k in range(6):
        y = 330 + h - k * h / 5
        v = m * k / 5
        d.line((115, y, 135, y), fill='black', width=4)
        d.text((145, y - 34), (('%.0f' if m > 9 else '%.1f') % v).replace('.', ','), font=F, fill='black')
    o.save(os.path.join(CAP, n + '_r.jpg'), quality=88)
print('ok')
