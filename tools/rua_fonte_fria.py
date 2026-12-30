"""Rua da Fonte Fria, da rotunda ate a Travessa do Larvao: postes e cabos, palmeiras, ciprestes, setas da curva e bancos de pedra. Chamado por bairros.py.
Visto no video do dono do projeto (percurso da rotunda ate perto da Travessa do Larvao), so como referencia: nenhuma imagem do video entra no jogo. Cores das casas em dados/medidas/vistas_fonte_fria.json; muros em vistas.json.
Estimado: alturas e o sitio exato de cada poste, arvore e mudanca de muro. 's' conta-se em metros desde a rotunda; 'o' e para o lado direito de quem vai para a Travessa (negativo: esquerdo)."""
import math
import numpy as np, shapely
from shapely.geometry import Point, Polygon, LineString
import postes
from ruas import Ref, caixa, face, tubo
from referencias import dentro
from rua_larvao import _p
INI, FIM = (-1517.4, 220.7), (-1372.3, 163.4); NOMES = ()
BETAO = tuple((s, 1) for s in (14, 45, 72, 98, 126, 155, 185, 210, 236, 262, 288, 314, 340, 370, 402)); MADEIRA = tuple((s, -1) for s in (16, 62, 88, 117, 142, 170, 202, 232))
PALMAS = ((87, 7.6, 10.5), (90.5, 8.4, 8.6), (76, 9., 3.2), (99, 9.5, 4.2), (166, 6.6, 2.6), (186, -10.5, 2.4), (206, -10.2, 2.2), (40, 7.6, 1.8))       # (s, o, altura do tronco)
CIPRESTES = ((123, 5.6, 5.2), (128, 5.7, 6.4), (132, 5.8, 5.6)); SETAS = ((264, -4.9), (279, -5.)); BANCOS = ((303, -4.7), (331, -4.7))

def feito(m): return dentro(m, LineString([INI, FIM]).buffer(30))
def _rua(roads): return next((r for r in roads if r.name == 'Rua da Fonte Fria' and r.g.length > 300 and math.dist(r.xz[0], INI) < 4), None)
def estradas(m, roads):
    if not feito(m): return
    r = _rua(roads)
    if r is None: m.log('rua_fonte_fria: nao encontrei a rua'); return
    r.marca = 'eixo'; r.postes_a_mao = True      # so o eixo tracejado, sem linhas nas bermas
def pavimento(m): pass
def passeios(m): return Polygon()
def limpo(): return Polygon()
def edificios(m, bld): pass
def relevo(m): pass
def casa(m, g, qual): pass
def relvados(m): return []
def arvores(m): return []
def _cone(B, q, y0, perfil, cor, n=8):
    """Forma redonda em pe, com o raio dado a cada altura."""
    a = np.arange(n + 1) * 2 * math.pi / n
    for (h0, r0), (h1, r1) in zip(perfil, perfil[1:]):
        for i in range(n): w = (a[i] + a[i + 1]) / 2; k = lambda t, h, r: (q[0] + r * math.cos(t), y0 + h, q[1] + r * math.sin(t)); face(B, (k(a[i], h0, r0), k(a[i + 1], h0, r0), k(a[i + 1], h1, r1), k(a[i], h1, r1)), (math.cos(w), (r0 - r1) / (h1 - h0), math.sin(w)), (*cor, 0))
def seta(m, r, s, o, livre, sentido=1):
    """Sinal de curva preto com uma seta amarela, virado para quem vem do inicio da rua. sentido 1: aponta para a direita de quem o ve; -1: para a esquerda."""
    q = _p(r, s, o); t = _p(r, max(s - 14, 0), 0) - q; t /= np.hypot(*t); d = np.array([t[1], -t[0]]); D = m.chunks[m.cid(*q)]['detalhe']; y = float(m.bil(m.H, *q)); k = Ref(q - d * .4, q + d * .4, y); n = np.array([t[0], 0, t[1]]); uv = ((0, 0), (1, 0), (1, 1), (0, 1))
    if not livre(q): return
    [caixa(D, k, a, a + .06, 0, 1.75, -.06, 0, (.45, .46, .47), .4) for a in (.15, .59)]; P = lambda u, v, e: (q[0] + d[0] * u + t[0] * e, y + v, q[1] + d[1] * u + t[1] * e)
    for e, a, c in ((.02, 1, (.03, .03, .035)), (-.08, -1, (.42, .43, .44))): face(D, [P(-.4, .95, e), P(.4, .95, e), P(.4, 1.75, e), P(-.4, 1.75, e)], n * a, (*c, .1), uv)
    for v0, v1 in ((1.03, 1.35), (1.67, 1.35)): face(D, [P(-.26 * sentido, v0, .035), P(-.02 * sentido, v0, .035), P(.26 * sentido, v1, .035), P(.02 * sentido, v1, .035)], n, (.90, .58, .04, .1), uv)
def exteriores(m, CHAO=None):
    r = _rua(m.roads) if feito(m) else None
    if r is None: return
    D = lambda p: m.chunks[m.cid(*p)]['detalhe']; y = lambda p: float(m.bil(m.H, p[0], p[1])); w = r.w / 2; mau = shapely.union_all([m.BB, m.RALL.buffer(.5)]); shapely.prepare(mau); livre = lambda q: not mau.contains(Point(q))
    m.props[:] = [a for a in m.props if not (a['t'] == 'candeeiro' and r.g.distance(Point(a['x'], a['z'])) < 7 and 6 < r.g.project(Point(a['x'], a['z'])) < 414)]
    def lado(s, l):
        q = _p(r, s, l * (w + .62)); return q if m.SW.buffer(.1).contains(Point(q)) else _p(r, s, l * (w + .95))
    postes.linha(m, [lado(*q) for q in BETAO], 'betao', r.g); postes.linha(m, [lado(*q) for q in MADEIRA], 'madeira', r.g)
    for s, o, h in PALMAS:
        q = _p(r, s, o)
        if not livre(q): continue
        tubo(D(q), *q, y(q) - .2, y(q) + h, .2 if h > 6 else .15, (.40, .33, .25), 0, 7); m.locais.cica(D(q), *q, y(q) + h - .4, 1.9 if h > 6 else 1.4)
        if h > 6: _cone(D(q), q, y(q) + h, ((-1.7, .34), (-1., .62), (-.2, .5), (.3, .1)), (.42, .34, .20)); m.locais.cica(D(q), q[0] + .05, q[1] + .05, y(q) + h + .15, 1.35)       # saia de folhas secas e segunda coroa
    for s, o, h in CIPRESTES:
        q = _p(r, s, o)
        if livre(q): _cone(D(q), q, y(q), ((-.1, .30), (.12 * h, .46), (.45 * h, .42), (.75 * h, .24), (h, .02)), (.13, .22, .10))
    for s, o in SETAS: seta(m, r, s, o, livre)       # por fora da curva, viradas para quem vem da rotunda
    for s, o in BANCOS:
        q = _p(r, s, o); t = _p(r, s + 1, o) - q; t /= np.hypot(*t); k = Ref(q - t * 1.3, q + t * 1.3, y(q)); c = (.70, .60, .36)
        if livre(q): caixa(D(q), k, 0, 2.6, .42, .52, -.2, .2, c, .1); [caixa(D(q), k, a, a + .16, -.1, .42, -.16, .16, c, .1) for a in (.3, 2.14)]
