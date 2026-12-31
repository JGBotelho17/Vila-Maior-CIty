"""Estadio das Valadas, do Canedo Futebol Clube, e o campo de treinos do outro lado da Rua das Valadas. Pedido pelo dono do projeto a 29/12/2026. Chamado por bairros.py.
Real (OpenStreetMap, por Overture): ruas, contorno do estadio, os dois campos, bancada, bar e balnearios. Visto no Google Maps e no Street View, so como referencia e sem copiar nada: cores, cobertura azul e amarela, muros, portoes, letreiros, redes e postes.
Aproximado, feito a olho: alturas, degraus, portas, janelas, abrigos e a altura dos campos em relacao as ruas (o relevo tem pontos de 30 m). O bar tem o telhado em tres patamares para acompanhar a rua. Os paineis de publicidade sao inventados e nao ha emblema.
Referenciais: P, campo principal (u de poente para nascente, v do lado do pinhal para a bancada); Q, campo de treinos (v a contar do muro da rua) e campo pequeno, com u negativo.
Campo pequeno: o dono do projeto disse a 30/12/2026 que fica do mesmo lado da rua que o de treinos, ao comprido da rua. No Google Maps e de terra, com duas balizas e corrimao azul. Do outro lado da rua ha so um relvado particular, por tras de um muro branco."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete
from bar75 import _y, _anel
from estadio_lobao import _b, _D, _liso, _painel
import desporto

def _ref(o, t, e):
    o = X(o)[0]; t, e = np.array(t), np.array(e); P = lambda u, v: o + t * u + e * v; UV = lambda p: ((np.asarray(p) - o) @ t, (np.asarray(p) - o) @ e)
    return P, UV, t, e, lambda u0, u1, v0, v1: Polygon([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
P, UV, T, E, R = _ref((1810.7, -100), (.793, .6093), (.6093, -.793)); Q, UVQ, TQ, EQ, RQ = _ref((1671.3, -146.3), (.8335, .5525), (.5525, -.8335))
CU, CV, QU, QV = 106.3, 67., 102.9, 65.; FUNDO = 83.6
FORA = Polygon([P(*p) for p in ((-17.4, -12), (-11.6, -16.2), (0, -17.4), (12.3, -14.7), (20, -4.2), (109, -4.2), (109, 67), (108, FUNDO), (-18, FUNDO), (-19, 38.6), (-15.25, 37.6), (-10.65, -8.95))]); PORTAO = P(-17.4, -12), P(-11.6, -16.2); FRENTE = R(-20, -10, -9.5, 39)
FORAQ = Polygon([Q(*p) for p in ((-2, -2.2), (105, -2.2), (105, 68), (107, 80), (76, 80), (76, 68), (-2, 68))])
PEQ = Polygon([Q(*p) for p in ((-2.4, -7), (-15, -3), (-35, 0), (-52.5, 8), (-60.7, 31), (-66, 61), (-67, 76), (-2.4, 76))]); PU, PV = (-43.5, -6), (10.5, 70.5)       # campo pequeno: lote e linhas
RELVA_P = X((1602, -241))[0]; RELVA = Polygon(X((1560.2, -241.9), (1619.5, -204.5), (1641, -240), (1583.3, -278.1))); MURO_P = X((1633, -194), (1650, -262))
BAR0 = Polygon([P(-10.6, -8.9), P(-15.2, 37.5), P(-2.2, 38.4), P(-2.2, -8.9)]); BANC = R(-2.5, 105, 67.4, FUNDO - .2)
TREINOS = Polygon(X((1780.3, -168), (1775.8, -161.2), (1796, -148), (1797.5, -150.2), (1802, -147.3), (1805, -151.8))); ENTRADA = Polygon(X((1807.6, -149.9), (1803.9, -142.8), (1809.8, -139.8), (1813.5, -146.9)))       # recuada quase 5 m: na fonte estava em cima do alcatrao
ENTRADA_ = Polygon(X((1811.3, -146.8), (1807.6, -139.7), (1813.5, -136.7), (1817.2, -143.8))); TELHEIRO = Polygon(X((1747.6, -179), (1765.8, -168.1), (1768.3, -172.3), (1750.1, -183.1)))
ZONA = shapely.union_all([FORA, FORAQ, PEQ]); SEM_MURO = ZONA.buffer(4); NOMES = ('cv_bar', 'cv_bancada', 'cv_treinos', 'cv_entrada', 'cv_telheiro'); _M = {}; VAL = 'Rua das Valadas'
BR, CIM, BETAO, AZUL, AM, CINZA, VID, VERDE, PRETO = (.76, .76, .73), (.62, .61, .58), (.50, .50, .48), (.10, .27, .56), (.84, .66, .12), (.55, .57, .58), (.07, .09, .11), (.14, .33, .22), (.10, .10, .11)

def feito(m): return dentro(m, ZONA)
def campo_a_mao(m, g): return feito(m) and g.intersects(shapely.union_all([R(5, 100, 5, 60), RQ(5, 95, 5, 60), RQ(-38, -12, 18, 60)]))
def so_relva(m, g): return feito(m) and g.contains(Point(RELVA_P))       # relvado particular: na fonte aparece como campo de futebol
def estradas(m, roads):
    _M.clear()
    if feito(m): _M['r'] = [r for r in roads if r.g.distance(ZONA) < 12 and r.name in (VAL, 'Rua Dona Amélia')]
def _contorno(m):
    """Contorno dos muros do estadio e do campo de treinos, a deixar passeio ate a rua."""
    if 'c' not in _M: via = shapely.union_all([r.g.buffer(r.w / 2 + 1.5) for r in _M['r']]); _M['c'] = [max(m.polys(g.difference(via)), key=lambda q: q.area).simplify(.08) for g in (FORA, FORAQ, PEQ)]
    return _M['c']
def _bar(m): return max(m.polys(BAR0.intersection(_contorno(m)[0].buffer(-.02))), key=lambda q: q.area)
def _tiraq(m): return LineString([Q(105, -3), Q(105, 1), *X((1800.5, -135.5))]).buffer(.01)
def pavimento(m): pass
def passeios(m):
    if not feito(m): return Polygon()
    A, B, _ = _contorno(m); via = shapely.union_all([r.g.buffer(r.w / 2 + 8.5) for r in _M['r']]); g = shapely.union_all([shapely.union_all([A.buffer(5), FRENTE]).difference(A.buffer(-.05)).difference(LineString(PORTAO).buffer(2.4)), B.buffer(3).difference(B.buffer(-.05))]).intersection(via)
    return shapely.union_all([q for q in m.polys(g.difference(m.RALL)) if q.area > 2])
def limpo():
    """O estadio e a entrada desde a rua: sem isto saia ali um muro sorteado, conforme o mapa, a tapar o portao."""
    a, b = PORTAO; c = (a + b) / 2; return shapely.union_all([ZONA.buffer(3), LineString(MURO_P).buffer(4), LineString([(1770., -85.3), (1778.6, -91.9), (1784.8, -95.9), c]).buffer(4.2)])
def edificios(m, bld):
    if feito(m): b = _bar(m); m.centro.troca(m, bld, shapely.union_all([FORA, FORAQ, TREINOS, ENTRADA_, TELHEIRO]), ((b, 'cv_bar', (206, 206, 202)), (BANC, 'cv_bancada', (52, 88, 150)), (TREINOS, 'cv_treinos', (196, 192, 184)), (ENTRADA, 'cv_entrada', (176, 104, 80)), (TELHEIRO, 'cv_telheiro', (160, 162, 160))))

# ---------------------------------------------------------------- terreno
def _degraus(v): return .9 + (np.asarray(v, float) - 68.5) * .63       # inclinacao da bancada
def _alvo(m, x, z, h):
    """Altura pretendida dentro do estadio: campo plano, terra por baixo da bancada, encosta no canto do cruzamento e rampa do portao."""
    u, v = UV(np.stack([x, z], -1)); y = np.full(u.shape, m.CV_Y); y = np.where(v > 67.5, m.CV_Y + np.clip(_degraus(v) - 1.1, -.2, 7.8), y)
    k = np.clip((-3 - u) / 12, 0, 1); y = np.where((v > 38.5) & (u < -3), y + (np.maximum(h, y) - y) * k, y); k = np.clip((-5 - u) / 11, 0, 1); return np.where((v < -8.5) & (u < -5), y + (m.CV_G - y) * k, y)
def _janela(m, g, f):
    x0, z0, x1, z1 = g.buffer(f).bounds; return np.s_[max(int((z0 - m.Z0) // m.G), 0):int((z1 - m.Z0) // m.G) + 2, max(int((x0 - m.X0) // m.G), 0):int((x1 - m.X0) // m.G) + 2]
def relevo(m):
    """Aplana os dois campos e desfaz a diferenca em taludes de 13 m, sem mexer nas ruas."""
    if not feito(m): return
    A, B, S = _contorno(m); m.CP_Y = float(np.mean([_y(m, X(p)[0]) for p in ((1636, -200), (1638, -206))])) + 1.; g = PORTAO; c = (g[0] + g[1]) / 2; n = np.array([-.55, .0]); med = lambda q: float(np.median(m.H[shapely.contains_xy(q, m.X, m.Z)])); m.CV_Y = med(R(8, 98, 8, 58)); m.CV_G = float(_y(m, P(-19.5, -15))); m.CQ_Y = float(np.mean([_y(m, Q(u, -7)) for u in (10, 35, 60, 85)])) + 3.4; r = m.locais
    for C, alvo in ((A, lambda x, z, h: _alvo(m, x, z, h)), (B, lambda x, z, h: np.full(x.shape, m.CQ_Y)), (S, lambda x, z, h: np.full(x.shape, m.CP_Y))):
        s = _janela(m, C, 15); x, z, h = m.X[s], m.Z[s], m.H[s]; q = shapely.points(x, z); d = shapely.distance(C, q); via = m.RALL.intersection(shapely.box(*C.buffer(40).bounds)); e = shapely.distance(via, q); w = np.clip(1 - d / 13, 0, 1) * np.clip((e - 1.6) / 6, 0, 1) * (1 if C is not S else ~shapely.contains(B, q)); h0 = h + (alvo(x, z, h) - h) * w * w * (3 - 2 * w)
        i = (e > 0) & (e < 7.8) & (d < (7.8 if C is A else 3)) & ~shapely.contains(shapely.union_all([A, B]) if C is S else Polygon(), q) & ~shapely.contains(C.buffer(-3.2), q)       # o passeio fica a altura da rua ao lado, sem ondas
        p = shapely.get_coordinates(shapely.shortest_line(via.buffer(-.4), q[i])).reshape(-1, 2, 2)[:, 0]; h0[i] = m.bil(m.H.copy(), p[:, 0], p[:, 1]); m.H[s] = h0
def _assenta(m, C, alvo):
    """Degrau certo junto aos muros, depois de feitos os passeios: a malha do terreno, de 2 m, nao o faz sozinha. As quadriculas que tocam no alcatrao nao mudam."""
    s = _janela(m, C, 6); x, z, h = m.X[s], m.Z[s], m.H[s].copy(); G = m.G; cel = shapely.box(x[:-1, :-1], z[:-1, :-1], x[:-1, :-1] + G, z[:-1, :-1] + G); via = m.RALL.intersection(shapely.box(*C.buffer(15).bounds)).buffer(.15)
    def nos(q): o = np.zeros(h.shape, bool); o[:-1, :-1] |= q; o[1:, :-1] |= q; o[:-1, 1:] |= q; o[1:, 1:] |= q; return o
    fixo = nos(shapely.intersects(via, cel)); fora = nos(~shapely.contains(C, cel)); y = alvo(x, z, h); m.H[s] = np.where(shapely.contains_xy(C.buffer(.5), x, z) & ~fixo, np.where(fora, np.minimum(h, y), y), h)

# ---------------------------------------------------------------- edificios
def casa(m, g, qual): {'cv_bar': _casa_bar, 'cv_bancada': lambda *_: None, 'cv_treinos': _treinos, 'cv_entrada': _entrada, 'cv_telheiro': _telheiro}[qual](m, g)
def _estore(D, r, u, w, v0, h):
    """Portao de enrolar cinzento."""
    caixa(D, r, u - .08, u + w + .08, v0, v0 + h + .08, 0, .03, CIM, .1, 'fced'); caixa(D, r, u, u + w, v0, v0 + h, .03, .045, CINZA, .15, 'f'); [caixa(D, r, u, u + w, v, v + .025, .045, .055, (.42, .44, .45), .15, 'f') for v in np.arange(v0 + .2, v0 + h, .22)]
def _jan(D, r, u, w, v0, h): caixa(D, r, u - .1, u + w + .1, v0 - .1, v0 + h + .1, 0, .035, CIM, .1, 'fcbed'); caixa(D, r, u, u + w, v0, v0 + h, .035, .045, VID, .9, 'f')
def _laje(m, g, y, cor=(.56, .56, .54)): m.bairros._plano(m, m.chunks[m.cid(*g.centroid.coords[0])], g.buffer(.18, join_style=2), y, cor)
def _casa_bar(m, _):
    """Bar e balnearios: a rua sobe tres metros ao longo dele, por isso o telhado tem tres patamares; do lado do campo veem-se dois pisos."""
    g = _bar(m); y0 = m.CV_Y; B = m.chunks[m.cid(*g.centroid.coords[0])]; rua = lambda v: float(_y(m, P(-17.8, v)))
    for i, (a, b) in enumerate(((-9.5, 6.5), (6.5, 22.5), (22.5, 39))):
        q = max(m.polys(g.intersection(R(-22, 0, a, b))), key=lambda k: k.area); c = _anel(q); alto = rua(min(b, 37)) + 2.85; m.wall_ring(B, 'muro_reboco', c, y0 - 1.2, alto, BR, .1, y0); _laje(m, q, alto + .03); D = B['detalhe']; L = [(p, k) for p, k in zip(c, np.roll(c, -1, 0)) if math.dist(p, k) > 6]
        w = max(L, key=lambda s: -UV((s[0] + s[1]) / 2)[0]); w = lado(*w, 0, -T); w = w if w.t @ E > 0 else w; s = lambda v: float((P(0, v) - w.a) @ w.t); sobe = w.t @ E > 0; h = lambda u: float(_y(m, w.a + w.t * u + w.n * 1.)) + .06
        for u0 in np.arange(0, w.L - .1, w.L / 6): e = Ref(w.a, w.a + w.t * w.L, 0.); y = min(h(u0), h(min(u0 + w.L / 6, w.L))); caixa(D, e, u0, u0 + w.L / 6, y - .6, y + .45, 0, .025, (.60, .61, .60), .1, 'fc')
        e = Ref(w.a, w.a + w.t * w.L, 0.); caixa(D, e, 0, w.L, alto - .28, alto + .12, 0, .12, CIM, .1, 'fcb'); meio = w.L / 2; f = lambda u, l: max(h(u), h(u + l))
        if i == 0:
            for u in (1.2, w.L - 5.4): _estore(D, e, u, 4.2, f(u, 4.2), 2.3)
            y = alto - 1.05; _placa(m, *e.p(meio, y, .06), e.n, 5.2, .62, 'BEM-VINDO AO CANEDO FC', AM, (.08, .10, .18))
        elif i == 1:
            u = meio - 1.; caixa(D, e, u, u + 1.1, f(u, 1.1) - .1, f(u, 1.1) + 2.1, 0, .05, CINZA, .15, 'fced'); _estore(D, e, meio + .9, 3.4, f(meio + .9, 3.4), 2.); _jan(D, e, 1.6, 1.8, f(1.6, 1.8) + 1., .8); _placa(m, *e.p(meio - 3.4, alto - 1.1, .06), e.n, 3., .7, 'BAR', AM, (.08, .10, .18))
        else:
            for u in np.arange(1.4, w.L - 1.4, 3.1): y = min(f(u, .9) + 1.2, alto - 1.15); _jan(D, e, u, .9, y, .6)
            _placa(m, *e.p(meio, alto - .62, .04), e.n, 3., .52, 'C  F  C', BR, AZUL)
        z = lado(P(-2.2, max(a, -8.9)), P(-2.2, min(b, 38.4)), y0 + .06, T); D = _D(m, z, z.L / 2); caixa(D, z, 0, z.L, -.2, .9, 0, .02, AZUL, .1, 'fc'); caixa(D, z, 0, z.L, 2.75, 2.95, 0, 1.3, CIM, .1, 'fcbed'); caixa(D, z, 0, z.L, alto - y0 - .3, alto - y0 + .06, 0, .1, CIM, .1, 'fcb')
        for u in np.arange(1.2, z.L - 2.6, 3.8): caixa(D, z, u, u + .95, 0, 2.1, .02, .05, CINZA, .15, 'fced'); _jan(D, z, u + 1.6, 1.2, 1.5, .55); _jan(D, z, u + .4, 1.7, 3.75, .95)
def _treinos(m, _):
    """Balnearios compridos do campo de treinos."""
    y = m.CQ_Y; g = TREINOS; c = _anel(g); B = m.chunks[m.cid(*g.centroid.coords[0])]; m.wall_ring(B, 'muro_reboco', c, y - 1.2, y + 2.9, BR, .1, y); _laje(m, g, y + 2.95, (.66, .64, .60)); r = lado(*X((1775.8, -161.2), (1796, -148)), y + .06, -EQ); D = _D(m, r, r.L / 2); caixa(D, r, 0, r.L, -.2, .8, 0, .02, AZUL, .1, 'fc'); caixa(D, r, -.2, r.L + .2, 2.55, 2.8, 0, 1.2, CIM, .1, 'fcbed')
    for u in np.arange(1.2, r.L - 2.6, 3.8): caixa(D, r, u, u + .95, 0, 2.1, .02, .05, CINZA, .15, 'fced'); _jan(D, r, u + 1.6, 1.3, 1.5, .55)
def _entrada(m, _):
    """Casa branca da entrada do campo de treinos, na Rua das Valadas, com o portao de enrolar e a passagem coberta."""
    g = ENTRADA; c = _anel(g); B = m.chunks[m.cid(*g.centroid.coords[0])]; f = lado(*X((1809.8, -139.8), (1813.5, -146.9)), 0, X((1830, -132))[0] - X((1815, -140))[0]); h = lambda u: float(_y(m, f.a + f.t * u + f.n * .6)); y = max(h(0), h(f.L)) + .05; m.wall_ring(B, 'muro_reboco', c, min(_y(m, p) for p in c) - 1, y + 3.1, BR, .1, y); _laje(m, g, y + 3.15); f.y = y; D = _D(m, f)
    _estore(D, f, 1., 2.8, -.05, 2.3); _jan(D, f, 5., 1.4, 1.1, .9); caixa(D, f, 0, f.L, 2.85, 3.2, 0, .1, CIM, .1, 'fcb'); _placa(m, *f.p(4.1, 2.62, .08), f.n, 4.6, .4, 'CAMPO DE TREINOS', AZUL)
def _telheiro(m, _):
    g = TELHEIRO; c = _anel(g); y = max(_y(m, p) for p in c); W = m.chunks[m.cid(*g.centroid.coords[0])]['rail']; [tubo(W, *p, _y(m, p) - .4, y + 2.7, .06, CINZA, .15, 6) for p in c]; _laje(m, g, y + 2.75, (.60, .62, .62))

# ---------------------------------------------------------------- bancada
def _bancada(m, C):
    """Bancada de betao a todo o comprimento, encaixada na encosta: 18 degraus, patamar a altura da rua e cobertura azul do lado da rua e amarela do lado do campo."""
    y = m.CV_Y; U = np.linspace(-2, 104.6, 9); N, A, F = 18, .44, .7
    for i, (a, b) in enumerate(zip(U[:-1], U[1:])):
        r = lado(P(a, 67.9), P(b, 67.9), y, -E); L = r.L; D = _D(m, r, L / 2); K = m.chunks[m.cid(*(r.a + r.t * L / 2))]; _b(m, r, 0, L, -.4, 1., -.18, 0, BR, 'ftc'); rng = i * 7
        for x in np.arange(.3, L - 4.2, 4.4): _painel(m, r, x, x + 4.1, .12, .92, 0, rng + int(x))
        for k in range(N): o = -.6 - F * k; h = .9 + A * k; _b(m, r, 0, L, h - A, h, o - F, o, CIM if k % 2 else BETAO, 'fc')
        for x in (L * .5,):
            for k in range(N): o = -.6 - F * k; h = .9 + A * k; caixa(D, r, x - .5, x + .5, h - A * .5, h + .012, o - F * .02, o + .3, (.72, .71, .66), .1, 'fced')       # escada
        topo = .9 + A * (N - 1); fim = -.6 - F * N; tras = -(FUNDO - 67.9) + .25
        for x0, x1 in ((0, L / 2), (L / 2, L)):
            w = r.a + r.t * (x0 + x1) / 2; h = max(topo, max(float(_y(m, r.a + r.t * s + E * v)) for s in np.linspace(x0, x1, 9) for v in np.arange(-fim, -tras + .3, .3)) - y + .06); _b(m, r, x0, x1, topo - .5, h, tras, fim, CIM, 'fced')
        E_, M_, T_ = 11.7, 12.9, 12.2; m0 = -7.6; c0 = -(FUNDO - 67.9) - .15       # beiral da frente, cumeeira e beiral de tras
        for o0, o1, h0, h1, cor in ((.6, m0, E_, M_, AM), (m0, c0, M_, T_, AZUL)):
            n = r.d3(0, abs(o0 - o1), (h1 - h0)); face(K['cobertura'], [r.p(0, h0, o0), r.p(L, h0, o0), r.p(L, h1, o1), r.p(0, h1, o1)], n, (*cor, .1), ((0, 0), (L, 0), (L, 8), (0, 8))); face(K['rail'], [r.p(0, h0 - .06, o0), r.p(L, h0 - .06, o0), r.p(L, h1 - .06, o1), r.p(0, h1 - .06, o1)], -n, (.42, .43, .43, .1))
            for x in np.arange(.4, L, .9): face(D, [r.p(x, h0 + .015, o0), r.p(x + .06, h0 + .015, o0), r.p(x + .06, h1 + .015, o1), r.p(x, h1 + .015, o1)], n, (*[k * .8 for k in cor], .1))
        caixa(D, r, 0, L, E_ - .45, E_ + .05, .6, .66, AM if i in (0, 7) else AZUL, .1, 'ftcb'); [caixa(D, r, 0, L, f - .3, f - .1, o - .06, o + .06, CINZA, .15, 'ftb') for o, f in ((-.35, E_ + .15), (m0, M_))]
        for x in ((0, L / 2, L) if i == 7 else (0, L / 2)) if r.t @ T > 0 else ((0, L / 2, L) if i == 0 else (L / 2, L)):
            for o, h0, h1 in ((-.35, 1., E_), (m0, .9 + A * 9, M_)): q = r.p(x, 0, o); tubo(K['rail'], q[0], q[2], y + h0 - .3, y + h1, .07, CINZA, .15, 6)
            e = Ref(r.a + r.t * x + r.n * .5, r.a + r.t * x + r.n * c0, y); face(D, [e.p(0, E_ - .32, .05), e.p(-m0 + .5, M_ - .32, .05), e.p(-m0 + .5, M_ - .08, .05), e.p(0, E_ - .08, .05)], e.d3(0, 0, 1), (*CINZA, .2)); face(D, [e.p(0, E_ - .32, -.05), e.p(-m0 + .5, M_ - .32, -.05), e.p(-m0 + .5, M_ - .08, -.05), e.p(0, E_ - .08, -.05)], e.d3(0, 0, -1), (*CINZA, .2))
    for u, g in ((-2, -T), (104.6, T)):       # paredes dos topos, que descem com os degraus
        for k in range(6): v0 = 68.1 + k * 2.55; r = lado(P(u, v0), P(u, v0 + 2.55), y, g); _b(m, r, 0, r.L, -.6, .9 + (k + 1) * 2.55 * .63 + .3, -.2, 0, BR, 'ftced')

# ---------------------------------------------------------------- muros
def _rede(m, r, h0, h1, h, cor=AZUL, malha=(.55, .62, .58)):
    B = m.chunks[m.cid(*(r.a + r.t * r.L / 2))]; tubo(B['detalhe'], *r.a, h0 - .2, h0 + h, .045, cor, .2, 6)
    n = max(1, round(h / 1.8)); k = h / n; [face(B['gradil'], [r.p(0, h0 + k * i, 0), r.p(r.L, h1 + k * i, 0), r.p(r.L, h1 + k * i + k, 0), r.p(0, h0 + k * i + k, 0)], r.d3(0, 0, g), (*malha, 1), ((0, 0), (r.L * 1.2, 0), (r.L * 1.2, 1), (0, 1))) for g in (1, -1) for i in range(n)]
def _troco(C, passo):
    L = C.exterior; n = round(L.length / passo); K = [np.array(L.interpolate(L.length * i / n).coords[0]) for i in range(n)]; K = sorted(K, key=lambda p: L.project(Point(p))); cantos = [np.array(p) for p in L.coords[:-1]]; K = [p for p in K if min(math.dist(p, c) for c in cantos) > passo * .4] + cantos; K.sort(key=lambda p: L.project(Point(p)))
    for a, b in zip(K, K[1:] + K[:1]):
        n = Ref(a, b, 0).n; md = (a + b) / 2; yield a, b, n if not C.contains(Point(md + n * .3)) else -n
def _muros(m, C, H0):
    """Muro do estadio: branco a volta, mais alto nas ruas, com a barra amarela e o nome no canto do cruzamento."""
    vao = LineString(PORTAO).buffer(.7); rua = lambda p: float(m.bil(H0, *[np.array([k]) for k in p])[0]); nome = None; via = shapely.union_all([r.g for r in _M['r']]); bar = _bar(m).buffer(.4)
    for a, b, n in _troco(C, 3.4):
        md = (a + b) / 2; u, v = UV(md)
        if vao.contains(Point(md)) or bar.contains(Point(md)): continue
        r = lado(a, b, 0., n); e = r.a, r.a + r.t * r.L; g = [rua(p + n * .8) for p in e]; D = _D(m, r, r.L / 2); dr = via.distance(Point(md)); fundo = min(*g, m.CV_Y) - .8
        if v > FUNDO - 1: t = [max(g) + 2.1] * 2; murete(m, *e, fundo, *t, (.80, .80, .77), .26); caixa(D, r, 0, r.L, t[0] - .02, t[0] + .1, -.17, .17, CIM, .1, 'ftced'); caixa(D, r, 0, r.L, t[0] - .85, t[0] - .02, .13, .145, AM, .1, 'f') if u < -3 else None; caixa(D, r, r.L - .3, r.L, min(g) - .3, t[0], .13, .17, CIM, .1, 'fed')
        elif dr < 8 and v > 0:
            t = [max(g) + 2.7 + .5 * (v > 62)] * 2; murete(m, *e, fundo, *t, BR, .26); caixa(D, r, 0, r.L, t[0] - .85, t[0] - .02, .13, .145, AM, .1, 'f') if v > 58 else None; caixa(D, r, 0, r.L, t[0] - .02, t[0] + .08, -.17, .17, CIM, .1, 'ftced')
            if 46 < v < 57: w = min(1.1, r.L - .4); caixa(D, r, .2, .2 + w, max(g) - .1, max(g) + 2.05, .13, .17, (.36, .44, .54), .15, 'fced') if v < 52 else (caixa(D, r, .4, 1.3, max(g) + 1.1, max(g) + 1.75, .13, .15, VID, .8, 'f'), caixa(D, r, .3, 1.4, max(g) + 1.0, max(g) + 1.08, .13, .4, CIM, .1, 'fcbed'))
        else:
            h = 2.2 if v < -5 else 1.15; t = [max(y, m.CV_Y) + h for y in g]; murete(m, *e, fundo, *t, BR, .22)
            if u > 100 and 14 < v < 54: _rede(m, r, *t, 4.6, VERDE)
    k = [q for q in _troco(C, 3.4) if UV((q[0] + q[1]) / 2)[1] > 60 and UV((q[0] + q[1]) / 2)[0] < -8 and UV((q[0] + q[1]) / 2)[1] < 82]
    for tx, i in (('CANEDO', 1), ('FUTEBOL', 3), ('CLUBE', 5)):
        if i < len(k): k = sorted(k, key=lambda q: -UV(q[0])[1]); a, b, n = k[i]; y = max(rua(p + n * .8) for p in (a, b)) + 3.2; md = (a + b) / 2 + n * .17; _placa(m, md[0], y - .43, md[1], n, 2.9, .62, tx, AM, (.08, .12, .30))
    # portao cinzento de duas folhas, aberto para dentro, com pilares brancos
    a, b = PORTAO; r = lado(a, b, 0, -T - E * .6)
    for p, s in ((r.a, 1), (r.a + r.t * r.L, -1)):
        y = rua(p) ; q = Ref(p - r.t * .22, p + r.t * .22, y); _b(m, q, 0, .44, -.8, 2.5, -.22, .22, BR, 'fcted'); z = p + r.t * s * .3 - r.n * .3; k = T * .91 + E * .41 if UV(p)[1] > -14 else T * .995 - E * .1; f = Ref(z, z + k * 3., y)       # encostadas ao muro; M = m.chunks[m.cid(*p)]['mobil']; caixa(M, f, 0, f.L, .1, 2.1, -.03, .03, CINZA, .15, 'ftced'); [caixa(M, f, 0, f.L, k, k + .05, -.05, .05, (.40, .42, .43), .15, 'ft') for k in (.1, 1.1, 2.05)]
def _suporte(m, C, H0):
    """Muro de betao que segura o campo de treinos por cima da rua, com a rede alta de postes azuis; e o muro branco com a sebe ate a entrada."""
    y = m.CQ_Y; rua = lambda p: float(m.bil(H0, *[np.array([k]) for k in p])[0]); lim = C.buffer(.05)
    for a, b, n in _troco(C, 4.2):
        md = (a + b) / 2; u, v = UVQ(md); r = lado(a, b, 0., n); e = r.a, r.a + r.t * r.L; g = [rua(p + n * .8) for p in e]; D = _D(m, r, r.L / 2)
        if v < 3 and u > -1.8 and u < 104.8:
            _b(m, r, 0, r.L, min(g) - .8, y + .14, -2.6, 0, BETAO, 'fc'); _b(m, r, 0, r.L, y + .1, y + .75, -.22, 0, BETAO, 'ftc'); [caixa(D, r, 0, r.L, h, h + .02, 0, .006, (.40, .40, .38), 0, 'f') for h in np.arange(min(g) + 1.2, y + .6, 1.2)]; caixa(D, r, 0, .03, min(g) - .4, y + .75, 0, .008, (.38, .38, .36), 0, 'f'); _rede(m, r, y + .75, y + .75, 4.6); caixa(D, r, 0, r.L, y + .8, y + 2.5, -.05, -.03, (.09, .20, .13), 0, 'ft') if 14 < u < 88 else None       # rede verde de abrigo
        elif v < 68.2 and u < 100 or u > 104.5 and v < 40:
            t = [max(k, y) + .5 for k in g]; murete(m, *e, min(*g, y) - .7, *t, BETAO if u < 0 else BR, .22); _rede(m, r, *t, 3.6 if u < 0 or u > 104 else 1.6)
    val = [r for r in _M['r'] if r.name == VAL]; l = shapely.line_merge(shapely.union_all([r.g for r in val])); l = l if l.geom_type == 'LineString' else max(l.geoms, key=lambda q: q.length); s0, s1 = sorted(l.project(Point(p)) for p in (Q(105, -4), X((1806, -134))[0])); S = np.linspace(s0 + 2, s1, 20); lad = X((1780, -125))[0]; K = []
    for s in S: p = np.array(l.interpolate(s).coords[0]); d = np.array(l.interpolate(s + .5).coords[0]) - np.array(l.interpolate(s - .5).coords[0]); n = np.array([-d[1], d[0]]) / np.hypot(*d); n = n if n @ (lad - p) > 0 else -n; K.append((p + n * (val[0].w / 2 + 1.7), n))
    for i, ((a, n), (b, _)) in enumerate(zip(K[:-1], K[1:])):
        if m.RALL.distance(Point((a + b) / 2)) < 1: continue
        r = lado(a, b, 0, -n); e = r.a, r.a + r.t * r.L; t = [_y(m, p) + 1.7 for p in e]; murete(m, *e, min(t) - 2.8, *t, BR, .22); D = _D(m, r, r.L / 2)
        if i == 9: k = max(t) - 1.7; caixa(D, r, .5, 1.5, k - .1, k + 1.6, .11, .15, CINZA, .15, 'fced')
        if i > 10 or i < 8:       # sebe por tras do muro
            h = max(t); caixa(D, r, 0, r.L, h - 1.4, h + .9 + .25 * (i % 3), -1.5, -.25, tuple(np.array((.13, .24, .11)) * (1 + .1 * (i % 2))), 0, 'ftced')
# ---------------------------------------------------------------- campos
def _linhas(m, F, L, W, a, c, y, cor, w=.055):
    """Marcacoes de um campo com o canto em (a, c) do referencial F."""
    q = lambda s, t: F(a + s, c + t); k = min(1, W / 64); l = [LineString([q(0, 0), q(L, 0), q(L, W), q(0, W), q(0, 0)]), LineString([q(L / 2, 0), q(L / 2, W)]), Point(q(L / 2, W / 2)).buffer(9.15 * k, quad_segs=9).exterior]
    for x in (lambda s: s, lambda s: L - s):
        l += [LineString([q(x(0), W / 2 - b / 2), q(x(p), W / 2 - b / 2), q(x(p), W / 2 + b / 2), q(x(0), W / 2 + b / 2)]) for p, b in ((16.5 * k, 40.3 * k), (5.5 * k, 18.3 * k))]; l.append(Point(q(x(11 * k), W / 2)).buffer(9.15 * k, quad_segs=9).exterior.difference(Polygon([q(x(-9), -9), q(x(16.5 * k), -9), q(x(16.5 * k), W + 9), q(x(-9), W + 9)])))
    g = shapely.union_all([s.buffer(w, cap_style=2) for s in l]); n = 6; [_liso(m, g.intersection(Polygon([q(L * i / n - .1 * (i == 0), -1), q(L * (i + 1) / n + .1 * (i == n - 1), -1), q(L * (i + 1) / n + .1 * (i == n - 1), W + 1), q(L * i / n - .1 * (i == 0), W + 1)])), y, cor) for i in range(n)]
def _tapete(m, R_, u0, u1, v0, v1, y, cor):
    n = 8; [_liso(m, R_(u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n, v0 + (v1 - v0) * j / 4, v0 + (v1 - v0) * (j + 1) / 4), y, tuple(np.array(cor) * (1.04 if i % 2 else .97))) for i in range(n) for j in range(4)]
def _luz(m, p, alvo, y, h):
    """Poste de iluminacao com quatro projetores."""
    B = m.chunks[m.cid(*p)]['rail']; A = (.60, .62, .63); tubo(B, *p, y - .5, y + h, .15, A, .15, 8); d = np.asarray(alvo) - p; d /= np.hypot(*d); t = np.array([-d[1], d[0]]); r = lado(p - t * 1.5, p + t * 1.5, y + h, d); caixa(B, r, 0, 3, -.1, .02, -.06, .06, A, .15); [caixa(B, r, k, k + .55, .02, .5, 0, .28, (.80, .82, .82), .7) for k in (.05, .85, 1.6, 2.4)]
def _abrigo(m, F, u, v, y, vira):
    r = lado(F(u, v), F(u + 7, v), y, vira); D = _D(m, r, 3); caixa(D, r, 0, 7, 0, 1.9, -1.2, -1.14, BR, .2, 'ft'); caixa(D, r, -.05, 7.05, 1.9, 1.98, -1.25, .3, BR, .3); [caixa(D, r, x, x + .06, 0, 1.9, -1.2, .1, BR, .2, 'fted') for x in (0, 6.94)]; [caixa(D, r, x, x + .46, .38, .46, -.95, -.5, AZUL, .2, 'fcb') for x in np.arange(.4, 6.4, .62)]; [caixa(D, r, x, x + .46, .46, .84, -1., -.94, AZUL, .2, 'fct') for x in np.arange(.4, 6.4, .62)]
def _campo(m):
    y = m.CV_Y; V1, V2 = (.15, .29, .16), (.16, .28, .19); _tapete(m, R, .4, 106, .4, 66.6, y + .035, V1); _linhas(m, P, 100.3, 61, 3, 3, y + .05, (.88, .90, .88)); [desporto._baliza(m, P(u, 33.5), d, y + .04, (.92, .92, .90), 7.32, 2.44) for u, d in ((3, T), (103.3, -T))]
    for u in (28.1, 78.2): l = [LineString([P(u + s * k, 3), P(u + s * k, 64)]) for s, k in ((0, 0),)] + [LineString([P(u - 13, v), P(u - 13, v + e), P(u + 13, v + e), P(u + 13, v)]) for v, e in ((3, 9), (64, -9))]; _liso(m, shapely.union_all([q.buffer(.045, cap_style=2) for q in l]), y + .045, (.80, .72, .20))       # campos de futebol de sete
    for u in (22, 70): [desporto._baliza(m, P(u + 6, v), d, y + .04, (.92, .92, .90), 5., 2.) for v, d in ((1.7, E), (65.4, -E))]       # balizas pequenas arrumadas nas laterais
    def baixo(a, b, vira, sem=False):       # muro baixo com publicidade inventada
        n = max(1, round(math.dist(a, b) / 9))
        for i in range(n):
            r = lado(a + (b - a) * i / n, a + (b - a) * (i + 1) / n, y, vira); _b(m, r, 0, r.L, -.3, .95, -.09, .09, BR, 'ftced')
            if not sem: k = r.L / 2; [_painel(m, r, x + .2, x + k - .2, .1, .86, .09, i * 3 + j) for j, x in enumerate((0, k))]
    baixo(P(.2, .2), P(4.6, .2), E, True); baixo(P(11.4, .2), P(106.2, .2), E); baixo(P(106.2, .2), P(106.2, 66.8), -T); baixo(P(.2, .2), P(.2, 66.8), T)
    K = [P(-.5, v) for v in np.linspace(14, 53, 9)]; [_rede(m, Ref(p, q, y), y, y, 5.2, VERDE, (.30, .52, .36)) for p, q in zip(K[:-1], K[1:])]; tubo(_D(m, Ref(K[-1], K[-1] + T, y)), *K[-1], y, y + 5.2, .045, VERDE, .2, 6)
    [_abrigo(m, P, u, -.9, y, E) for u in (34, 49.5, 65)]; meio = P(53, 33); [_luz(m, P(u, v), meio, y, 17) for u, v in ((13.5, -2.6), (107.6, -2.6), (107.5, 66.6), (-1.3, 40.5))]
    y = m.CQ_Y; _tapete(m, RQ, .6, QU - .3, .6, QV - .2, y + .035, V2); _linhas(m, Q, 97, 59, 3, 3, y + .05, (.86, .88, .86)); [_linhas(m, Q, 55, 36, u, 14.5, y + .045, (.78, .68, .16), .04) for u in (4,)]; [desporto._baliza(m, Q(u, 32.5), d, y + .04, (.92, .92, .90), 7.32, 2.44) for u, d in ((3, TQ), (100, -TQ))]
    [_abrigo(m, Q, u, 66.6, y, -EQ) for u in (30, 56)]; meio = Q(51, 32); [_luz(m, Q(u, v), meio, y, 16) for u, v in ((16, .1), (86, .1), (16, 66.8), (72, 66.8))]
def _pequeno(m, C, H0):
    """Campo pequeno de terra: muro de betao com rede alta do lado das Valadas, muro claro liso a subir a rua, balizas e corrimao azul."""
    y = m.CP_Y; rua = lambda p: float(m.bil(H0, *[np.array([k]) for k in p])[0]); porta = False
    for a, b, n in _troco(C, 4.2):
        md = (a + b) / 2; u, v = UVQ(md); r = lado(a, b, 0., n); e = r.a, r.a + r.t * r.L; g = [rua(p + n * .8) for p in e]; D = _D(m, r, r.L / 2)
        if u > -3.2 and v > 0: continue       # muro do campo de treinos
        if v > 74: murete(m, *e, min(*g, y) - .7, *[max(k, y) + .7 for k in g], BETAO, .2)
        elif v < 36:
            t = max(y + .35, max(g) + 1.); _b(m, r, 0, r.L, min(g) - .8, y + .1, -2.6, 0, BETAO, 'fc'); _b(m, r, 0, r.L, y - .2, t, -.22, 0, BETAO, 'ftc'); [caixa(D, r, 0, r.L, h, h + .02, 0, .006, (.40, .40, .38), 0, 'f') for h in np.arange(min(g) + 1.2, t - .2, 1.2)]; _rede(m, r, t, t, 4.6)
        else:
            t = [k + 1.65 for k in g]; murete(m, *e, min(*g, y) - .8, *t, BR, .22)
            if not porta and v < 45: porta = True; k = max(g); caixa(D, r, .4, r.L - .4, k - .1, min(t) - .05, .11, .16, (.36, .44, .54), .15, 'fced')
    for u in (PU[0] - 2, PU[1] + 1.6):       # corrimao
        for v0 in np.arange(PV[0] - 2, PV[1] + 1, 8): _varao(m, Q(u, v0), Q(u, min(v0 + 8, PV[1] + 2)), y)
    for v in (PV[0] - 2, PV[1] + 2): K = np.linspace(PU[0] - 2, PU[1] + 1.6, 6); [_varao(m, Q(p, v), Q(q, v), y) for p, q in zip(K[:-1], K[1:])]
    [desporto._baliza(m, Q(sum(PU) / 2, v), d, y + .02, (.90, .90, .88), 6., 2.1) for v, d in ((PV[0], EQ), (PV[1], -EQ))]
    val = shapely.line_merge(shapely.union_all([r.g for r in _M['r'] if r.name == VAL])); val = val if val.geom_type == 'LineString' else max(val.geoms, key=lambda q: q.length); s0, s1 = sorted(val.project(Point(p)) for p in MURO_P); S = np.linspace(s0, s1, 25); K = []; w = next(r.w for r in _M['r'] if r.name == VAL)       # muro branco do relvado particular
    for s in S: p = np.array(val.interpolate(s).coords[0]); d = np.array(val.interpolate(s + .5).coords[0]) - np.array(val.interpolate(s - .5).coords[0]); n = np.array([-d[1], d[0]]) / np.hypot(*d); n = n if n @ (RELVA_P - p) > 0 else -n; K.append((p + n * (w / 2 + 3.2), n))
    for i, ((a, n), (b, _)) in enumerate(zip(K[:-1], K[1:])):
        if m.RALL.distance(LineString([a, b])) < 1.5: continue
        r = lado(a, b, 0, -n); e = r.a, r.a + r.t * r.L; t = [_y(m, p) + 1.8 for p in e]; murete(m, *e, min(t) - 2.8, *t, BR, .24); D = _D(m, r, r.L / 2); face(D, [r.p(0, t[0] + .01, .18), r.p(r.L, t[1] + .01, .18), r.p(r.L, t[1] + .1, .18), r.p(0, t[0] + .1, .18)], r.d3(0, 0, 1), (.55, .53, .48, 0)); face(D, [r.p(0, t[0] + .1, .18), r.p(r.L, t[1] + .1, .18), r.p(r.L, t[1] + .1, -.18), r.p(0, t[0] + .1, -.18)], (0, 1, 0), (.55, .53, .48, 0))
        if i % 3 == 0: q = Ref(e[0] - r.t * .15, e[0] + r.t * .15, t[0]); caixa(D, q, 0, .3, .1, .85, -.15, .15, (.55, .53, .48), 0, 'fted'); caixa(D, q, -.08, .38, .85, 1., -.23, .23, (.55, .53, .48), 0, 'fcbted')
def _varao(m, a, b, y):
    r = Ref(a, b, y); D = _D(m, r, r.L / 2); caixa(D, r, 0, r.L, .95, 1.01, -.03, .03, AZUL, .15, 'ftcb'); [caixa(D, r, u - .03, u + .03, -.1, .97, -.03, .03, AZUL, .15, 'fted') for u in np.linspace(.03, r.L, max(2, round(r.L / 2.7) + 1))[:-1]]
def _baias(m, C):
    """Lugares marcados no passeio da Rua Dona Amelia, ao longo do muro da bancada."""
    for u in np.arange(34, 96, 5.6):
        g = [LineString([P(u, FUNDO + 1.3), P(u, FUNDO + 3.2)]), LineString([P(u, FUNDO + 1.3), P(u + 5.6, FUNDO + 1.3)])]
        for q in m.polys(shapely.union_all([k.buffer(.05, cap_style=2) for k in g]).difference(m.RALL.buffer(.1))): m.drape(q, 'detalhe', .15, attr=lambda v: (.90, .90, .88, 0))
def exteriores(m, CHAO):
    if not feito(m): return
    A, B, S = _contorno(m); H0 = m.H.copy(); _assenta(m, A, lambda x, z, h: _alvo(m, x, z, h)); _assenta(m, B, lambda x, z, h: np.full(x.shape, m.CQ_Y)); _assenta(m, S, lambda x, z, h: np.full(x.shape, m.CP_Y)); _pequeno(m, S, H0); _muros(m, A, H0); _suporte(m, B, H0); _bancada(m, A); _campo(m); _baias(m, A); y = m.CV_Y
    patio = shapely.union_all([R(-17.4, 20, -18, -.1), R(-2.2, .3, -1, 67.5)]).intersection(A.buffer(-.1)).difference(_bar(m)); m.drape(patio, 'passeio', .05, attr=lambda v: np.c_[np.full(len(v), .5), np.zeros((len(v), 2)), np.ones(len(v))]); m.OCUPADO += [A, B, S, TREINOS.buffer(1), TELHEIRO]
def relvados(m): return [R(20, 108, -4, 67).intersection(_contorno(m)[0]), R(-16, -3, 39, 83).intersection(_contorno(m)[0]), _contorno(m)[1].buffer(-.5), RELVA] if feito(m) else []
def arvores(m): return [(*P(u, v), 3, s) for u, v, s in ((-9, 47, .8), (-7, 60, .9), (-10, 72, .8))] + [(*p, 3, .8) for p in X((1632.7, -207), (1636, -215.5), (1639.5, -224), (1643, -232.5), (1646.5, -240.5))] if feito(m) else []
