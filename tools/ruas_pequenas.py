"""Pormenores que faltavam nas ruas dos videos e nas ruas pequenas do centro: palmeiras, placa de Canedo, escadas do Parque das Capelas, pisos de terra e talude da Rua do Pinhal. Chamado por bairros.py.
Visto nos videos do dono do projeto e no Street View, so como referencia: nenhuma imagem entra no jogo. Casas em dados/medidas/vistas_pequenas.json; muros la e em vistas.json.
Estimado: alturas e o sitio exato de cada palmeira, da placa e dos degraus. 's' e 'o' contam-se como nos modulos de cada rua."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
import gaeta
from ruas import Ref, caixa, face
from referencias import _placa, dentro
from rua_larvao import _p
from rua_lobel import taludes
import rua_lobel, rua_cruz
from rua_cruz import percurso
NOMES = (); CORTES = (('PINHAL', ((-1861, -1168), (-1658, -1181)), ((18, 78, 1, 2.2),)), ('SEARA', ((-2633, -173), (-2328, 343)), ((30, 128, -1, 2.6), (30, 128, 1, 1.7), (145, 232, -1, 1.4), (145, 232, 1, 1.8), (452, 525, -1, 2.2))),
    ('FAJOUCO', ((-1635, 1399), (-1662, 899)), ((20, 110, -1, 1.6), (20, 120, 1, 1.8), (215, 300, 1, 2.2))), ('LOURAL', ((-1417, -1271), (-1213, -1255)), ((40, 150, 1, 1.2),)))      # (nome, percurso, taludes: s0, s1, lado, altura)
CALCADA = {'Rua Ponte de Carro': (-2848, -482), 'Travessa das Devesas': (-2326, -667)}       # cubos de pedra
TERRA = {'Rua Doutor Carlos Alberto Almeida': (-1407, -401), 'Travessa do Loural de Cima': (-1256, -1163)}
ESC = (-1891.9, -1903.6, -417.5, 2.1)       # escadas do Parque das Capelas: x em baixo, x em cima, z do eixo, meia largura
PLACA = 540; P_CRUZ = ((672, -9.5, 5.6), (645, -8.5, 0), (648, -10., 0)); P_LOBEL = ((1366, 9.5, 2.4), (1371, 11.5, 2.8), (1386, 9., 3.))       # (s, o, altura do tronco; 0: iuca baixa)
P_SOLTAS = ((-1888, 28, 8.5), (-1995, -59, 4.6), (-1510, -1292, 2.4), (-1505, -1295, 2.6), (-2346, 362, 2.8))       # palmeira alta do Fontenario; Moutais; Loural; Redonda

def feito(m): return dentro(m, box(-1930, -1490, -1000, 50))
def estradas(m, roads):
    for r in roads if dentro(m, box(-3000, -700, -2300, -400)) else ():
        if r.name in CALCADA and r.g.distance(Point(CALCADA[r.name])) < 60: r.surf = 2
    for r in roads if feito(m) else ():
        if r.name in TERRA and r.g.distance(Point(TERRA[r.name])) < 12: r.surf = 3
def pavimento(m): pass
def passeios(m): return Polygon()
def limpo(): x0, x1, z, k = ESC; return box(x1 - 1, z - k - 1, x0 + 1, z + k + 1)
def edificios(m, bld): pass
def relevo(m):
    for nome, p, lista in CORTES:
        e = percurso(m, m.roads, nome, p) if dentro(m, LineString(p).buffer(60)) else None
        if e is not None: taludes(m, e, lista)
    if not feito(m): return
    x0, x1, z, k = ESC; y = lambda x: float(m.bil(m.H, x, z)); a, b = y(x0), y(x1); q = np.s_[int((z - 8 - m.Z0) // m.G):int((z + 8 - m.Z0) // m.G) + 2, int((x1 - 5 - m.X0) // m.G):int((x0 + 1 - m.X0) // m.G) + 2]       # o chao desce um pouco por baixo dos degraus, para a terra nao os tapar
    d = shapely.distance(box(x1, z - k, x0 - .4, z + k), shapely.points(m.X[q], m.Z[q])); w = np.clip(1 - np.maximum(d - 1.6, 0) / 2, 0, 1) * (shapely.distance(m.RALL, shapely.points(m.X[q], m.Z[q])) > .3); m.H[q] += (np.minimum(m.H[q], a + (b - a) * np.clip((x0 - m.X[q]) / (x0 - x1), 0, 1) - .12) - m.H[q]) * w
def casa(m, g, qual): pass
def relvados(m): return []
def arvores(m): return []
def _escadas(m):
    """Degraus largos de betao que acompanham o terreno, entre dois muretes."""
    x0, x1, z, k = ESC; y = lambda x: float(m.bil(m.H, x, z)); n = max(3, math.ceil((y(x1) - y(x0)) / .17)); u = np.linspace(x0, x1, n + 1); D = m.chunks[m.cid(x0, z)]['detalhe']; c = (.60, .58, .54); a = y(x0) + .1; m.OCUPADO += [box(x1, z - k, x0, z + k)]
    r = Ref((x0, z), (x1, z), 0); w = abs(x1 - x0) / n; h = (y(x1) - a) / n
    for i in range(n): caixa(D, r, i * w, (i + 1) * w, a + i * h - .6, a + (i + 1) * h + .03, -k, k, c, .1, 'ftce')
    for o in (z - k - .14, z + k + .14):
        q = Ref((x0, o), (x1, o), 0)
        for i in range(n): caixa(D, q, i * w, (i + 1) * w, a + i * h - .6, a + (i + 1) * h + .42, -.13, .13, (.70, .68, .63), .1, 'ftbced')
def exteriores(m, CHAO=None):
    if not feito(m): return
    _escadas(m); c = rua_cruz._eixo(m, m.roads) if rua_cruz.feito(m) else None; l = rua_lobel._eixo(m, m.roads) if rua_lobel.feito(m) else None
    mau = shapely.union_all([m.BU.buffer(1.2), m.RALL.buffer(1.6)]); shapely.prepare(mau); pal = [(np.array(p, float), h) for *p, h in P_SOLTAS if m.cabe(p, 30)]
    for e, L in ((c, P_CRUZ), (l, P_LOBEL)):
        for s, o, h in L if e is not None else ():       # se calhar em cima de uma casa ou da estrada, afasta-se da via
            q = next((q for q in (_p(e, s + v, o + math.copysign(k, o)) for v in (0, 4, -4, 8, -8, 13) for k in np.arange(0, 9, .7)) if not mau.contains(Point(q))), None)
            if q is not None: pal.append((q, h))
            else: m.log('ruas_pequenas: sem lugar para a palmeira', s, o)
    aneis = [(k * math.cos(v), k * math.sin(v)) for k in np.arange(0, 12, 1.) for v in np.arange(0, 6.2, .8)]; pal = [(next((q for q in (p + d for d in aneis) if not mau.contains(Point(q))), p), h) for p, h in pal]
    for q, h in pal:
        if h: gaeta._palmeira(m, q, h)
        else: m.locais.cica(m.chunks[m.cid(*q)]['detalhe'], *q, float(m.bil(m.H, *q)), 1.3)
    if c is None: return
    # placa de boas-vindas, virada para quem vem da ponte da A32
    w = next(r for f, r in c.trocos if PLACA < f).w / 2; p = _p(c, PLACA, w + 1.9); t = _p(c, PLACA + 1) - _p(c, PLACA - 1); t /= np.hypot(*t); a = np.array([-t[1], t[0]]) * 1.05; r = Ref(p - a, p + a, float(m.bil(m.H, *p)))
    if r.n @ t > 0: r = Ref(p + a, p - a, r.y)
    D = m.chunks[m.cid(*p)]['detalhe']; [caixa(D, r, u - .04, u + .04, -.5, 3.1, -.04, .04, (.5, .51, .52), .3, 'fted') for u in (.25, 1.85)]; caixa(D, r, 0, 2.1, 1.3, 3.1, .04, .09, (.86, .87, .86), .1, 'ftbced'); caixa(D, r, 0, 2.1, 1.3, 3.1, .0, .04, (.5, .51, .52), .3, 'ftbed')
    [_placa(m, *r.p(1.05, v, .11), r.n, 1.9, h, tx, (.86, .87, .86), (.08, .18, .38)) for v, h, tx in ((2.82, .17, 'A Vila de Canedo'), (2.55, .17, 'saúda-vos'), (2.2, .15, 'Bem-vindo'), (1.92, .13, 'Bienvenue'), (1.66, .13, 'Welcome'))]
