"""Pontos de referencia de Canedo e de Giao, simples: rotunda do barco, supermercados, bombas de gasolina e capela da Piedade. Para locais.py.
Real: posicao e planta (Ortofotos 2021 da DGT, OpenStreetMap). Aproximado: alturas, fachadas e o desenho do barco."""
import math
import ruas
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo, INOX, DESVIO
from gassamar import lado, parede

X = lambda *p: np.array([(x + 1536, z) for x, z in p], float) + DESVIO       # coordenadas do mapa de 7 x 7 km
BR, CINZ, ESC, PEDRA = (.86, .86, .85), (.42, .43, .44), (.05, .055, .06), (.55, .53, .48)
# ---- rotunda do barco
EIXO = X((313.7, -166.7), (300, -143)); ILHA = LineString(EIXO).buffer(8.4)
RIO = Polygon(X((308, -174.3), (314.3, -174.3), (314, -165.3), (311.7, -156.7), (307, -149.3), (305, -144), (305.3, -134.3), (300, -134.3), (299.3, -144), (301, -150.7), (305, -158), (308.7, -164.7)))
BARCO, RUMO = X((307.4, -155.4))[0], np.array([-.45, .893])
# ---- supermercados: poligono da fonte mais proximo do ponto, letreiro, cor da placa e lado da entrada
SUPER = [(X((213, -200))[0], 'CONTINENTE', (.17, .125, .10), np.array([.87, .5])), (X((-60, 380))[0], 'INTERMARCHÉ', (.085, .09, .095), np.array([-.3, -.95]))]
SOLAR = [X(*p) for p in (((243, -170.1), (254.3, -163.6), (259.3, -172.3), (248, -179)), ((250.8, -184.6), (261.6, -178.3), (265.9, -185.9), (255, -192.2)), ((258.3, -198.4), (270.1, -191.2), (274.8, -199.3), (262.8, -206)), ((266.1, -212.4), (277, -206), (281, -213.4), (269.9, -219.6)))]
TOLDOS = [X(*p) for p in (((-103.2, 314.8), (-96.7, 313.2), (-87.3, 351.6), (-93.6, 353.1)), ((-91.1, 316.6), (-81.6, 314.2), (-72.2, 350), (-81.6, 352.4)), ((-77.3, 311.9), (-67.5, 309.4), (-57.4, 343.4), (-67.5, 345.9)), ((-62.2, 303.4), (-57.5, 302), (-48, 341.6), (-52.4, 342.9)))]
LOTES = [Polygon(X((-110, 312), (-50, 297.5), (-26, 398), (-73, 416.5), (-91.5, 360), (-99, 356))), Polygon(X((-112, 395), (-99, 391), (-94, 361), (-89, 362), (-72, 416), (-82, 421), (-97, 422.5), (-107, 413))),
    Polygon(X((183, -171.5), (194, -171), (216, -157), (222, -146), (183, -141.5))), Polygon(X((-1249.5, 1211), (-1273, 1243), (-1271, 1249), (-1221, 1301), (-1210, 1290), (-1187, 1262), (-1190, 1248), (-1215, 1228))), Polygon(X((224, -169), (250, -216), (262, -236), (291, -206), (284, -183), (262, -157), (238, -160)))]
LAVAGEM = X((-1213.8, 1251.7), (-1218.7, 1257.2), (-1208.3, 1266.6), (-1202.6, 1260.4))
# ---- bombas: cobertura (lado comprido primeiro), nome, cor da faixa e loja
BOMBAS = [(X((187, -161), (194.4, -160.2), (192.8, -140.6), (184.8, -141.4)), 'PRIO', (.02, .16, .42)), (X((-105.6, 401.5), (-92.1, 397.1), (-89.7, 407.3), (-103, 411.1)), 'INTERMARCHÉ', (.55, .03, .03)), (X((-1238.3, 1271.8), (-1234.9, 1268.1), (-1221.5, 1279.7), (-1225.7, 1283.5)), 'BP', (.02, .30, .07))]
LOJAS = [(Polygon(X((183.4, -171.3), (193.6, -164.6), (193.9, -161.3), (183.4, -161.3))), 'PRIO'), (Polygon(X((-108.6, 387.6), (-103.8, 386.1), (-102.3, 390.3), (-107.1, 391.7))), None), (Polygon(X((-92.9, 415.7), (-88.6, 417.4), (-91.4, 424), (-95.9, 421.9))), None)]
# ---- capela da Piedade: adro em lajes, sem carros a volta da torre que nao existe
ADRO = Polygon(X((421.4, -512.2), (431.8, -517.1), (444, -512.2), (450.1, -502.4), (450.7, -490.2), (444.6, -481.7), (435.5, -470.7), (420.8, -475.6), (414.7, -481.7), (406.1, -489), (404.3, -496.3)))
CAPELA = X((436, -500))[0]
NOMES = {'O Quim da Rampinha': ('restaurante', 'O QUIM DA RAMPINHA'), 'Super Poupança': ('mercado', 'SUPER POUPANÇA'), 'Farmácia Principal': ('farmacia', 'FARMÁCIA PRINCIPAL'), 'Lagom Brunch': ('cafe', 'LAGOM BRUNCH'), 'Flor De Canedo': ('cafe', 'FLOR DE CANEDO'), 'Café Concerto': ('cafe', 'CAFÉ CONCERTO'), 'Andor Violeta': ('florista', 'ANDOR VIOLETA'),
    'Doce Alvorada': ('padaria', 'DOCE ALVORADA'), 'Restaurante Romana': ('restaurante', 'RESTAURANTE ROMANA'), 'Cafe Mirante': ('cafe', 'CAFÉ MIRANTE'), 'O Churrasco': ('restaurante', 'O CHURRASCO'), 'Paumar Moda': ('moda', 'PAUMAR'), 'Churrasqueira Estrela': ('restaurante', 'CHURRASQUEIRA ESTRELA'), 'Fiaverde': ('oficina', 'FIAVERDE')}

def dentro(m, g): return m.AREA.buffer(-20).contains(g)
def sem_posto(g): return any(Polygon(b[0]).distance(g) < 60 for b in BOMBAS)
def pavimento(m):
    if not dentro(m, ADRO): return
    g = ADRO.difference(Point(X((433.8, -501))[0]).buffer(10.4)); m.RU[2] = shapely.union_all([m.RU[2], g]); m.RU[1] = m.RU[1].difference(g)
def edificios(m, bld):
    velhos = [Polygon(q) for q in SOLAR + TOLDOS + [LAVAGEM] + [b[0] for b in BOMBAS]] + [g for g, _ in LOJAS]
    t = shapely.union_all([g for g in velhos if dentro(m, g)])
    if t.is_empty: return
    bld[:] = [b for b in bld if b[0].intersection(t).area < .15 * b[0].area]
    for q, *_ in SUPER:
        for b in bld:
            if b[0].contains(Point(q)): b[1]['local'] = 'super'
    for b in bld:
        if b[0].contains(Point(CAPELA)): b[1]['local'] = 'piedade'
    for g, _ in LOJAS: bld.append([shapely.geometry.polygon.orient(g, -1), {'local': 'loja_bomba'}])
def limpo(): return shapely.union_all([ILHA, ADRO, *LOTES, *[Polygon(q).buffer(1) for q in SOLAR]])

def asfaltos(): return shapely.union_all(LOTES)
def _solo(m, g): c = np.array(g.exterior.coords)[:-1]; return m.bil(m.H, c[:, 0], c[:, 1])
def _tampa(m, B, c, y, cor, baixo=False):
    v = np.asarray(c, float); t = np.array([[0, i, i + 1] for i in range(1, len(v) - 1)]).ravel(); i = m.up(v, t); B.add(np.c_[v[:, 0], np.full(len(v), y), v[:, 1]], (0, -1 if baixo else 1, 0), v, 0, (*cor, 0), i[::-1] if baixo else i)
def _placa(m, x, y, z, n, w, h, tx, cor, ct=(.97, .97, .96)): m.props.append(dict(t='loja', k='loja_nome', x=round(float(x), 2), y=round(float(y), 2), z=round(float(z), 2), r=round(math.atan2(n[0], n[1]), 3), w=round(float(w), 2), h=h, tx=tx, cor=list(cor), ct=list(ct)))

def casa(m, g, qual):
    c = g.centroid; B = m.chunks[m.cid(c.x, c.y)]; g = shapely.geometry.polygon.orient(Polygon(g.exterior), -1); {'super': _super, 'piedade': _piedade, 'loja_bomba': _loja}[qual](m, B, g)
def _super(m, B, g):
    _, nome, cor, d = min(SUPER, key=lambda s: g.distance(Point(s[0]))); D = B['detalhe']; ys = _solo(m, g); y = float(np.median(ys)); y0 = float(ys.min()) - 1; c = np.array(g.exterior.coords)[:-1]; alto = 7.2
    m.wall_ring(B, 'muro_reboco', c, y0, y + alto, (.93, .93, .92), .1, y0); v, t = m.tri2d(Polygon(c).buffer(-.02)); B['cobertura'].add(np.c_[v[:, 0], np.full(len(v), y + alto - .4), v[:, 1]], (0, 1, 0), v, 0, (.8, .8, .8, .1), m.up(v, t))
    lados = [(a, b) for a, b in zip(c, np.roll(c, -1, 0)) if math.dist(a, b) > 12]; fora = lambda a, b: Ref(a, b, 0).n * (1 if not g.contains(Point(*((a + b) / 2 + Ref(a, b, 0).n * .3))) else -1)
    for a, b in lados: r = lado(a, b, y, fora(a, b)); caixa(D, r, 0, r.L, alto - 1.3, alto + .1, 0, .12, cor, .15, 'fcb'); caixa(D, r, 0, r.L, 0, .5, 0, .05, CINZ, 0, 'fc')
    a, b = max(lados, key=lambda s: fora(*s) @ d * 40 + math.dist(*s) * .2); n = fora(a, b); r = lado(a, b, y, n); L = r.L; w = min(L * .55, 30); u = (L - w) / 2
    if nome == 'CONTINENTE':       # ripado de madeira por baixo da faixa escura e guarda-ventos de vidro na entrada
        for a_, b_ in lados:
            k_ = lado(a_, b_, y, fora(a_, b_)); caixa(D, k_, 0, k_.L, .5, alto - 1.3, 0, .05, (.27, .19, .13), .1, 'f')
            if k_.n @ n > .5: [caixa(D, k_, v_, v_ + .1, .5, alto - 1.3, .05, .1, (.35, .25, .17), .1, 'fed') for v_ in np.arange(.15, k_.L, .45)]
            caixa(D, k_, 0, k_.L, alto - 1.36, alto - 1.28, 0, .16, (.62, .63, .64), .4, 'fcb')
        g_ = Ref(r.a + r.n * 2.6, r.a + r.n * 2.6 + r.t * L, y); caixa(D, g_, u + w * .36, u + w * .64, 0, 3.6, -2.6, 0, (.16, .20, .22), .9, 'fed'); [caixa(D, g_, u + w * k_, u + w * k_ + .1, 0, 3.6, 0, .05, (.75, .76, .77), .3, 'fed') for k_ in np.linspace(.36, .64, 5)]
        c_ = Ref(r.a + r.n * 3.2, r.a + r.n * 3.2 + r.t * L, y); [caixa(D, c_, u + w * .72 + k_ * .32, u + w * .72 + k_ * .32 + .05, .2, 1., -.5, .5, (.62, .63, .64), .4, 'fctbed') for k_ in range(14)]       # carrinhos
    caixa(D, r, u, u + w, .15, 3.6, 0, .08, (.10, .13, .15), .9, 'fced')
    for q in np.arange(u, u + w + .01, w / 12): caixa(D, r, q - .05, q + .05, .15, 3.6, 0, .13, (.75, .76, .77), .3, 'fed')
    caixa(D, r, u - 1, u + w + 1, 3.6, 3.95, 0, 2.6, (.80, .80, .80), .1)
    for q in np.linspace(u - .6, u + w + .4, 6): caixa(D, r, q, q + .2, -.5, 3.6, 2.2, 2.4, CINZ, .3, 'fted')
    p = r.p(L / 2, 5.0, .16); _placa(m, *p, n, 13, 1.7, nome, cor, (.80, .06, .05) if nome == 'CONTINENTE' else (.95, .95, .94))
    k = max(1, int(L // 14)); ce = np.array(g.centroid.coords[0]); q = g.minimum_rotated_rectangle.buffer(-6, join_style=2)       # paineis solares do telhado
    e = r.t; f = -r.n
    for i in np.arange(-24, 24, 6.):
        for j in np.arange(-24, 24, 4.):
            s = np.array([ce + e * (i + x) + f * (j + z) for x, z in ((0, 0), (5.2, 0), (5.2, 2.2), (0, 2.2))])
            if q.contains(Polygon(s)) and (i + 24) % 18 < 12: face(D, [(*s[h][:1], y + alto - .25 + (.35 if h > 1 else 0), s[h][1]) for h in range(4)], (0, 1, 0), (.03, .04, .07, .8))
def _loja(m, B, g):
    nome = min(LOJAS, key=lambda s: s[0].distance(g.centroid))[1]; D = B['detalhe']; ys = _solo(m, g); y = float(np.median(ys)); c = np.array(g.exterior.coords)[:-1]; m.wall_ring(B, 'muro_reboco', c, ys.min() - .6, y + 3.4, (.93, .93, .92), .1, y); _tampa(m, D, c, y + 3.3, (.62, .62, .62))
    ce = np.array(g.centroid.coords[0])
    for a, b in zip(c, np.roll(c, -1, 0)):
        if math.dist(a, b) < 3.2: continue
        r = lado(a, b, y, (a + b) / 2 - ce); caixa(D, r, .5, r.L - .5, .3, 2.6, 0, .05, (.08, .10, .12), .9, 'f'); caixa(D, r, 0, r.L, 2.9, 3.4, 0, .06, (.02, .16, .42) if nome else (.55, .03, .03), .1, 'f')
def _piedade(m, B, g): import canedo_sitios; canedo_sitios.piedade(m, B, g)       # feita a parte, com as outras capelas de Canedo
L_PERNAS = 99.
def _dossel(m, q, alto, faixa, teto, esp, passo=0, pernas=.16):
    """Cobertura plana sobre pilares. Devolve o referencial e o chao."""
    c = np.asarray(q, float); g = Polygon(c); ce = c.mean(0); D = m.chunks[m.cid(*ce)]['detalhe']; ys = _solo(m, g); y = float(np.median(ys)); o = np.array(shapely.geometry.polygon.orient(g, -1).exterior.coords)[:-1]
    _tampa(m, D, o, y + alto + esp, teto); _tampa(m, D, o, y + alto, (.75, .76, .76), True)
    for a, b in zip(o, np.roll(o, -1, 0)): r = lado(a, b, y, (a + b) / 2 - ce); caixa(D, r, 0, r.L, alto, alto + esp + .03, -.03, .03, faixa, .2, 'f')
    e = max(((c[1] - c[0]), (c[2] - c[1])), key=lambda v: np.hypot(*v)); L = float(np.hypot(*e)); e = e / L; n = max(2, round(L / passo) + 1) if passo else 2
    for k in range(n if pernas else 0): p = ce + e * (k / (n - 1) - .5) * (L - (3.4 if not passo else 1)); caixa(D, Ref(p - e * pernas, p + e * pernas, y), 0, pernas * 2, -1, alto, -pernas, pernas, CINZ, .3, 'fted')
    return D, ce, e, L, y
def _solar(m, q):
    """Cobertura de paineis solares, com pernas brancas em V entre as duas filas de lugares."""
    BRA = (.84, .84, .83); D, ce, e, L, y = _dossel(m, q, 3.1, (.25, .26, .28), (.03, .04, .07), .15, L_PERNAS, 0.); f = np.array([-e[1], e[0]]); W = Polygon(q).area / L
    for k in np.linspace(-.5, .5, 4):
        p = ce + e * k * (L - 1.6)
        for s in (1, -1):
            b = p + f * s * W * .32; g = .09
            for z in (1, -1): face(D, [(*(p - e * g)[:1], y - .3, (p - e * g)[1]), (*(p + e * g)[:1], y - .3, (p + e * g)[1]), (*(b + e * g)[:1], y + 3.1, (b + e * g)[1]), (*(b - e * g)[:1], y + 3.1, (b - e * g)[1])], (f[0] * z, 0, f[1] * z), (*BRA, .3)); face(D, [(*(p - f * g)[:1], y - .3, (p - f * g)[1]), (*(p + f * g)[:1], y - .3, (p + f * g)[1]), (*(b + f * g)[:1], y + 3.1, (b + f * g)[1]), (*(b - f * g)[:1], y + 3.1, (b - f * g)[1])], (e[0] * z, 0, e[1] * z), (*BRA, .3))
    for k in np.arange(-L / 2 + 1.7, L / 2, 1.7): a, b = ce + e * k - f * W / 2, ce + e * k + f * W / 2; t_ = e * .03; face(D, [(*(a - t_)[:1], y + 3.27, (a - t_)[1]), (*(a + t_)[:1], y + 3.27, (a + t_)[1]), (*(b + t_)[:1], y + 3.27, (b + t_)[1]), (*(b - t_)[:1], y + 3.27, (b - t_)[1])], (0, 1, 0), (.45, .47, .50, .4))
def _bomba(m, q, nome, cor):
    D, ce, e, L, y = _dossel(m, q, 4.9, cor, (.86, .87, .87), .75); f = np.array([-e[1], e[0]]); W = Polygon(q).area / L
    for s in (-1, 1):
        for t in ((-.24, .24) if L > 11 else (0,)):
            p = ce + e * L * t + f * s * W * .2; r = Ref(p - e * 2, p + e * 2, y); caixa(D, r, 0, 4, -.4, .16, -.55, .55, (.60, .60, .58), 0); caixa(D, r, 1.5, 2.5, .16, 1.95, -.28, .28, (.80, .81, .82), .3); caixa(D, r, 1.48, 2.52, 1.5, 2.2, -.3, .3, cor, .3); [caixa(D, r, 1.62, 2.38, 1.0, 1.4, o, o + .01, ESC, .6, 'f' if o > 0 else 't') for o in (-.31, .3)]
        p = ce + f * s * (W / 2 + .12); _placa(m, p[0], y + 5.28, p[1], f * s, min(L * .6, 1.1 * len(nome) + 1), .62, nome, cor)
    p = ce + e * (L / 2 + 3.5) + f * W * .3       # totem dos precos, sem valores
    if m.RALL.distance(Point(p)) < 1: p = ce - e * (L / 2 + 3.5) + f * W * .3
    if m.RALL.distance(Point(p)) > .8 and not m.BU.contains(Point(p)):
        r = Ref(p - f * .8, p + f * .8, y); caixa(D, r, 0, 1.6, -.6, 5.6, -.15, .15, (.78, .79, .80), .3); caixa(D, r, -.03, 1.63, 4.2, 5.7, -.18, .18, cor, .3); [caixa(D, r, .15, 1.45, v, v + .5, -.17, .17, ESC, .5, 'ft') for v in (1.6, 2.4, 3.2)]

def _barco(m):
    """Esqueleto de barco do rio em madeira, como esta hoje na rotunda: quilha, cavernas em fila, mastro com verga e dois remos compridos cruzados. O desenho e aproximado."""
    B = m.chunks[m.cid(*BARCO)]; D, M = B['detalhe'], B['mobil']; o = np.array(BARCO, float); y = float(m.bil(m.H, o[[0]], o[[1]])[0]) + .35; e = RUMO / np.hypot(*RUMO); f = np.array([-e[1], e[0]]); C, W = 9.4, 2.3; MAD, CLARA, ESCU = (.30, .19, .11), (.46, .32, .19), (.17, .10, .06)
    P = lambda t, w, h: (*(o + e * t * C + f * w)[:1], y + h, (o + e * t * C + f * w)[1])
    def viga(a, b, g, cor, D=D):
        """Barrote de seccao quadrada entre dois pontos do espaco."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, [0, 1, 0]); u = u / np.linalg.norm(u) if np.linalg.norm(u) > .05 else np.array([1., 0, 0]); v = np.cross(u, d); u, v = u * g, v * g; c = [u + v, v - u, -u - v, u - v]
        for k in range(4): face(D, [a + c[k], b + c[k], b + c[(k + 1) % 4], a + c[(k + 1) % 4]], c[k] + c[(k + 1) % 4], (*cor, .05))
    larg = lambda t: W * max(0., 1 - abs(t) ** 2.4); fundo = lambda t: .25 + 2.1 * abs(t) ** 3.4; topo = lambda t: 2.05 + 1.5 * abs(t) ** 2.4; T = np.linspace(-1.06, 1.06, 15)
    for a, b in zip(T[:-1], T[1:]):
        viga(P(a, 0, fundo(a)), P(b, 0, fundo(b)), .13, ESCU)       # quilha, a levantar nas pontas
        for s in (1, -1):
            for k in (.62, 1.): viga(P(a, s * larg(a) * k ** .5, fundo(a) + (topo(a) - fundo(a)) * k), P(b, s * larg(b) * k ** .5, fundo(b) + (topo(b) - fundo(b)) * k), .07 if k < 1 else .09, CLARA)
    for t in np.linspace(-.88, .88, 17):       # cavernas
        for s in (1, -1):
            q = [P(t, s * larg(t) * z ** .5, fundo(t) + (topo(t) - fundo(t)) * z + (.35 if z == 1 else 0)) for z in (0, .12, .45, 1.)]; [viga(a, b, .075, MAD) for a, b in zip(q[:-1], q[1:])]
    for t in (-.55, 0, .45): viga(P(t, -larg(t), topo(t) - .15), P(t, larg(t), topo(t) - .15), .09, CLARA)
    viga(P(.12, 0, .2), P(.12, 0, 9.6), .12, CLARA); viga(P(.12, -2.9, 8.2), P(.12, 2.9, 8.7), .08, CLARA)
    for t, w, h in ((.98, 0, 3.3), (-.98, 0, 3.3), (.05, 2.2, 2.), (.05, -2.2, 2.)): viga(P(.12, 0, 9.3), P(t, w, h), .018, (.10, .09, .07))
    for s in (1, -1):       # remos cruzados por cima da popa
        a, b = P(-.2, s * 1.6, 2.6), P(-1.35, -s * 2.4, .5); viga(a, b, .07, CLARA); viga(P(-1.18, -s * 1.82, .8), b, .17, CLARA)
    for t in (-.6, .55): caixa(M, Ref(o + e * t * C - f * .9, o + e * t * C + f * .9, y), 0, 1.8, -1.1, fundo(t), -.25, .25, PEDRA, 0)       # berco de pedra
    p = o + f * 3.4 - e * 1.5; h = float(m.bil(m.H, p[[0]], p[[1]])[0]); tubo(D, *p, h - .2, h + 8.8, .09, (.55, .56, .57), .5, 8); r = Ref(p - e * 1.6, p + e * 1.6, h); caixa(D, r, 0, 3.2, 8.7, 8.8, -.05, .05, (.55, .56, .57), .5, 'fctb'); [caixa(D, r, u, u + .7, 8.62, 8.78, -.15, .15, (.30, .31, .32), .4, 'fctbed') for u in (-.35, 2.85)]

def exteriores(m):
    cor = lambda c: lambda v: (*c, 0)
    if dentro(m, ILHA):
        g = min(m.polys(ILHA.buffer(6).difference(ruas.alarga(m, .25))), key=lambda q: q.distance(Point(BARCO))); rio = RIO.buffer(.8).buffer(-.4).union(RIO).buffer(1.5, join_style=2).buffer(-1.5).intersection(g); m.drape(g.difference(rio), 'detalhe', .06, attr=cor((.52, .50, .455))); m.drape(rio, 'detalhe', .075, attr=cor((.13, .20, .15))); m.drape(rio.difference(rio.buffer(-.28)), 'detalhe', .10, attr=cor((.40, .39, .36))); m.OCUPADO.append(g); _barco(m)       # brita clara, o rio desenhado a verde-escuro com um cordao de pedra, e o barco
        if not hasattr(m, 'ilhas'): m.wall_line(np.array(g.buffer(-.02).segmentize(3).exterior.coords), .16, 'muro_reboco', (.70, .69, .66), .2)       # o lancil vem de ilhas.py, quando existe
    for g in LOTES:
        if dentro(m, g): m.drape(g.difference(m.RALL).difference(m.BU), 'asfalto', .028, attr=lambda v: np.tile([1., 0, 0, 1], (len(v), 1))); m.OCUPADO.append(g)
    for q in SOLAR:
        if dentro(m, Polygon(q)): _solar(m, q)
    if dentro(m, Polygon(LAVAGEM)): _dossel(m, LAVAGEM, 3.4, (.60, .61, .62), (.62, .63, .64), .3, 4.5, .1)
    for q in TOLDOS:
        if not dentro(m, Polygon(q)): continue
        c = np.asarray(q); ce = c.mean(0); D = m.chunks[m.cid(*ce)]['detalhe']; n = 6; A = lambda i, s: (c[0] + (c[3] - c[0]) * i / n) * (1 - s) + (c[1] + (c[2] - c[1]) * i / n) * s; Y = lambda p: float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0])
        for i in range(n):
            v = [A(i, 0), A(i, 1), A(i + 1, 1), A(i + 1, 0)]; t = sum(v) / 4; y = Y(t) + 2.7
            for a, b in zip(v, v[1:] + v[:1]):
                h = (a + b) / 2 - t
                for s in (1, -1): p = np.array([(a[0], y, a[1]), (b[0], y, b[1]), (t[0], y + 1.1, t[1])]); w = np.cross(p[2] - p[0], p[1] - p[0]); w = w / np.linalg.norm(w); w = w * np.sign(w[1]) * s; D.add(p, w, ((0, 0), (1, 0), (.5, 1)), 0, (.78, .79, .80, 0), [0, 1, 2] if np.cross(p[2] - p[0], p[1] - p[0]) @ w > 0 else [0, 2, 1])
            for a in (v[0], v[1]): tubo(D, *a, Y(a) - .2, y, .05, CINZ, .4, 6)
    for q, nome, c in BOMBAS:
        if dentro(m, Polygon(q)) and nome != 'BP': _bomba(m, q, nome, c)       # a BP esta em giao.py
