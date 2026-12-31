"""Chapa de matricula em branco (faixa azul com 12 estrelas e P, fundo branco, moldura preta). Desenhada de raiz; as letras escreve-as o jogo.
  python tools/build_matricula.py jogo/texturas/matricula.png
Medidas da chapa: 520 x 110 mm. As zonas aqui e as de jogo/codigo/chapa.gd tem de ser as mesmas."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
S = 8; P = 2      # desenha-se a S pontos por milimetro e grava-se a P
w, h = 520 * S, 110 * S; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
mm = lambda *v: [round(x * S) for x in v]
d.rounded_rectangle([0, 0, w - 1, h - 1], 11 * S, fill=(18, 18, 20, 255))
dentro = Image.new('L', (w, h), 0); ImageDraw.Draw(dentro).rounded_rectangle(mm(4, 4, 516, 106), 8 * S, fill=255)
cor = Image.new('RGBA', (w, h), (244, 245, 243, 255)); c = ImageDraw.Draw(cor); c.rectangle(mm(0, 0, 48, 110), fill=(18, 62, 158, 255))
for i in range(12):
    a = i * math.tau / 12; x, y = 26 + 14 * math.sin(a), 37 - 14 * math.cos(a)
    c.polygon([((x + r * math.sin(k * math.pi / 5)) * S, (y - r * math.cos(k * math.pi / 5)) * S) for k in range(10) for r in [3.3 if k % 2 == 0 else 1.35]], fill=(255, 205, 20, 255))
f = ImageFont.truetype(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'letras/LiberationSans-Bold.ttf'), 34 * S); c.text((26 * S, 97 * S), 'P', font=f, fill=(255, 255, 255, 255), anchor='ms')
im.paste(cor, (0, 0), dentro); im = im.resize((520 * P, 110 * P), Image.LANCZOS)
# por baixo do recorte fica a cor da moldura, para os cantos nao ganharem um fio claro ao longe
a = im.getchannel('A'); b = Image.new('RGBA', im.size, (18, 18, 20, 255)); b.alpha_composite(im); b.putalpha(a); b.save(sys.argv[1], optimize=True)
