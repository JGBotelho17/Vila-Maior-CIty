"""Centro de Lobao, Rua de Sao Tiago 1510 a 1859: praca, igreja, dois cafes, escola antiga e o conjunto de predios. Pedido pelo dono do projeto com capturas a 26/12/2026. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contornos dos edificios, da torre, da praca, do largo e do estacionamento. Aproximado, visto nas capturas: alturas, janelas, varandas, cores, letreiros, estatua. Estimado: o que as capturas nao mostram (traseiras) e a loja da esquina do 1510, vista numa captura de 2009."""
import math
import ruas
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, VIDRO
from canedo import _jan, _varanda, _guarda, _muro, _haste

C = lambda *p: X(*[(-2030 + x / 14, 2600 + z / 14) for x, z in p])       # ortofoto da praca
P5 = lambda *p: X(*[(-2265 + x / 12, 2720 + z / 12) for x, z in p])       # ortofoto dos predios
GRAN, BRANCO, AZUL = (.50, .47, .41), (.82, .82, .80), (.30, .42, .62)
OLIV, AZUJ, CONDES, PEDRA = Polygon(C((500, 385), (668, 365), (699, 536), (518, 583))), Polygon(C((103, 360), (210, 345), (268, 405), (499, 385), (517, 560), (140, 600))), Polygon(C((763, 358), (955, 325), (973, 427), (811, 458), (785, 425))), Polygon(C((957, 325), (1120, 308), (1132, 370), (975, 426)))
ESCOLA = Polygon(C((1210, 445), (1355, 420), (1392, 588), (1435, 575), (1533, 850), (1385, 905), (1335, 885), (1250, 645)))
TORRE = C((572, 952), (622, 964), (609, 1015), (559, 1003)); IGREJA = Polygon(C((545, 1010), (558, 1003), (609, 1015), (622, 966), (886, 1020), (882, 1040), (966, 1056), (954, 1117), (1003, 1128), (977, 1248), (932, 1241), (918, 1298), (808, 1274), (817, 1235), (510, 1167)))
PRACA = Polygon(C((1010, 548), (1060, 528), (1160, 494), (1204, 480), (1262, 640), (1335, 885), (1290, 868), (1190, 760), (1010, 590))); ESTATUA = C((1088, 592))[0]
FRENTE_C = CONDES.buffer(4.5, join_style=2).intersection(Polygon(C((735, 395), (785, 418), (955, 418), (972, 520), (735, 520))))       # calcada dos Condes, da parede ao lancil
LADO_O = OLIV.buffer(4.5, join_style=2).intersection(Polygon(C((668, 372), (740, 360), (775, 545), (699, 536))))       # passeio do Cafe Oliveira na Rua de Sao Joao
RELV_P = Polygon(C((1192, 590), (1245, 640), (1300, 850), (1215, 770), (1160, 735)))
LARGO = Polygon(C((0, 950), (0, 858), (120, 822), (335, 775), (400, 860), (560, 985), (510, 1167), (440, 1200), (330, 1150), (135, 1125), (60, 1060))); CANT = [Polygon(C(*q)) for q in (((130, 880), (188, 852), (196, 930), (130, 925)), ((172, 975), (238, 978), (232, 1030), (182, 1038)), ((-6, 950), (22, 955), (40, 1010), (10, 1010)))]
ADRO = Polygon(C((440, 1200), (510, 1170), (815, 1240), (806, 1277), (920, 1300), (935, 1245), (980, 1250), (1005, 1128), (1090, 1010), (1180, 1010), (1150, 1280), (1075, 1385), (900, 1365), (640, 1300), (440, 1262)))
JARD = Polygon(C((420, 745), (560, 700), (850, 610), (1075, 880), (1160, 990), (1000, 1030), (900, 1010), (622, 960), (560, 945), (420, 850)))
BW, BM, BE = Polygon(P5((150, 795), (342, 720), (495, 1118), (304, 1192))), Polygon(P5((490, 775), (890, 640), (950, 810), (560, 970))), Polygon(P5((905, 440), (1130, 352), (1285, 750), (1090, 825)))
L1, L2 = Polygon(P5((383, 822), (489, 783), (556, 966), (462, 1020))), Polygon(P5((892, 640), (966, 598), (1060, 760), (950, 806)))
PARQ = Polygon(P5((410, 522), (782, 385), (850, 362), (905, 440), (962, 590), (890, 636), (440, 790), (345, 650), (440, 610))); HORTA = [Polygon(P5(*q)) for q in (((598, 636), (730, 585), (738, 606), (606, 655)), ((755, 580), (888, 530), (890, 552), (762, 600)), ((440, 690), (570, 640), (575, 662), (446, 712)))]
RAMPA = Polygon(P5((862, 358), (1040, 292), (1130, 352), (905, 440))); LAT = Polygon(P5((1130, 262), (1175, 245), (1310, 440), (1320, 620), (1290, 750), (1135, 352))); SUL_W = Polygon(P5((38, 745), (150, 795), (304, 1192), (235, 1180), (40, 775))); CAMPO = Polygon(P5((600, 985), (900, 880), (970, 1030), (670, 1145)))
LOMBAS = [X((-1821.7, 2561.4), (-1815.8, 2565.9)), X((-2039.7, 2665.7), (-2038., 2670.2))]       # lombas da Rua de Sao Tiago, de berma a berma: junto ao 2010 e junto ao 1764
LOMBA_H, LOMBA_L = .15, 1.2       # altura e largura da fiada de pedra: maiores do que as reais (a pedra tem .95), a pedido do dono do projeto, para se sentirem bem no carro
NOMES = ('lob_oliveira', 'lob_azulejo', 'lob_condes', 'lob_pedra', 'lob_escola', 'lob_igreja', 'lob_bw', 'lob_bm', 'lob_be', 'lob_l1', 'lob_l2')
CASAS = dict(zip(NOMES, (OLIV, AZUJ, CONDES, PEDRA, ESCOLA, IGREJA, BW, BM, BE, L1, L2)))

def feito(m): return all(dentro(m, g) for g in (LARGO, ESCOLA, BW))
def estradas(m, roads): pass
def pavimento(m):
    if not feito(m): return
    t = shapely.union_all(CANT); eixo = shapely.union_all([r.g.buffer(r.w / 2, cap_style=2) for r in m.roads if r.name == 'Rua de São Tiago']); g = shapely.union_all([LARGO, ADRO]).difference(shapely.union_all([t, eixo, *CASAS.values()])).buffer(0); m.RU[1] = m.RU[1].difference(g).difference(t).difference(PRACA.difference(eixo.buffer(.3))); m.RU[2] = shapely.union_all([m.RU[2].difference(t), g]).buffer(0)
def passeios(m): return shapely.union_all([PRACA.difference(shapely.union_all([m.RALL, ESCOLA, Point(ESTATUA).buffer(2.7), RELV_P])), FRENTE_C, LADO_O]) if feito(m) else Polygon()
def limpo(): return shapely.union_all([*[g.buffer(1) for g in CASAS.values()], PRACA, LARGO, ADRO, JARD, PARQ, RAMPA, LAT, SUL_W, CAMPO])
def edificios(m, bld):
    if feito(m):
        for z in ((OLIV, 'lob_oliveira', AZUJ, 'lob_azulejo'), (CONDES, 'lob_condes', PEDRA, 'lob_pedra'), (ESCOLA, 'lob_escola'), (IGREJA, 'lob_igreja'), (BW, 'lob_bw', BM, 'lob_bm', BE, 'lob_be', L1, 'lob_l1', L2, 'lob_l2')): p = list(zip(z[::2], z[1::2])); m.centro.troca(m, bld, shapely.union_all([g.buffer(1.2) for g, _ in p]), [(g, k, (134, 84, 66)) for g, k in p])
def relevo(m):
    """Praca, largo e estacionamento assentam na rua, sem lombas."""
    if not feito(m): return
    for g, livre in ((shapely.union_all([LARGO, ADRO, IGREJA]), .7), (PRACA, .7), (shapely.union_all([PARQ, RAMPA, LAT, BW, BM, BE, L1, L2]), .9)):
        x0, z0, x1, z1 = g.buffer(10).bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; x, z, h = m.X[s], m.Z[s], m.H[s]; q = g.intersection(ruas.alarga(m, 1.5)) if g.intersects(m.RALL) else g; k = shapely.contains_xy(q.buffer(1), x, z); A = np.c_[x[k], z[k], np.ones(k.sum())]; c = np.linalg.lstsq(A, h[k], rcond=None)[0] if k.sum() > 6 else np.array([0, 0, float(h[k].mean() if k.any() else h.mean())]); n = np.hypot(c[0], c[1])
        if n > .05: o = np.array(g.centroid.coords[0]); b = c[0] * o[0] + c[1] * o[1] + c[2]; c = np.array([c[0] * .05 / n, c[1] * .05 / n, 0]); c[2] = b - c[0] * o[0] - c[1] * o[1]
        p = shapely.points(x, z); d = shapely.distance(g, p); e = shapely.distance(shapely.union_all([r.g.buffer(r.w / 2) for r in m.roads if r.g.distance(g) < 12 and r.surf < 3 and r.name]), p); w = np.clip(1 - d / 8, 0, 1); w = w * w * (3 - 2 * w) * np.clip((e - .6) / 5, 0, 1); h += (c[0] * x + c[1] * z + c[2] - h) * w
    _lombas_relevo(m)
def _lomba(m, q):
    """Eixo da lomba, prolongado ate a berma da rua no mapa: centro, direcao e meia largura da rua."""
    c = q.mean(0); t = (q[1] - q[0]) / math.dist(*q); r = min((r for r in m.roads if r.name == 'Rua de São Tiago'), key=lambda r: r.g.distance(Point(c))); p = np.array(r.g.interpolate(r.g.project(Point(c))).coords[0]); return p, t, r.w / 2
def _lombas_relevo(m):
    """As lombas sao o proprio terreno, por isso sentem-se em qualquer veiculo. O topo tem 2 m: com menos, a malha de 2 m apanhava-o so em alguns pontos e ficava aos altos e baixos."""
    for q in LOMBAS:
        c, t, w = _lomba(m, q)
        for r in m.roads:       # onde cada rua a cruza: as marcas brancas param de um lado e do outro (strip, em build_map.py)
            if r.name == 'Rua de São Tiago' and r.g.distance(Point(c)) < 1: a = r.g.project(Point(c)); T = np.subtract(r.g.interpolate(a + .5).coords[0], r.g.interpolate(a - .5).coords[0]); T /= np.hypot(*T); r.lombas = [*getattr(r, 'lombas', []), (a * r.L / r.g.length, float((t @ T) / (t @ [-T[1], T[0]])), LOMBA_L / 2 + .04)]
        s = np.s_[int((c[1] - 14 - m.Z0) // m.G):int((c[1] + 14 - m.Z0) // m.G) + 2, int((c[0] - 14 - m.X0) // m.G):int((c[0] + 14 - m.X0) // m.G) + 2]; x, z = m.X[s] - c[0], m.Z[s] - c[1]
        m.H[s] += LOMBA_H * np.clip((2.6 - np.abs(x * t[1] - z * t[0])) / 1.6, 0, 1) * np.clip((w + 3 - np.abs(x * t[0] + z * t[1])) / 1.5, 0, 1)
def _lombas(m):
    """Duas fiadas de lajes claras com juntas, de um lado ao outro da rua."""
    for q in LOMBAS:
        c, t, w = _lomba(m, q); n = np.array([-t[1], t[0]]); k = math.ceil((w + 1.5) / .6); rua = m.RALL.intersection(Point(c).buffer(w + 3))
        for i in range(-k, k):
            for j in (-1, 1): a = c + t * (i + .02) * .6 + n * j * LOMBA_L / 4; g = LineString([a, a + t * .576]).buffer(LOMBA_L / 4 - .012, cap_style=2).intersection(rua); m.drape(g, 'detalhe', .05, attr=lambda v, e=(.60, .55, .57, .52)[(i * 3 + j) % 4]: (e, e * .985, e * .94, 0)) if g.area > .01 else None
# ---------------------------------------------------------------- edificios
def casa(m, g, qual):
    c = g.centroid; B = m.chunks[m.cid(c.x, c.y)]; f = {'lob_oliveira': _oliveira, 'lob_azulejo': _azulejo, 'lob_condes': _condes, 'lob_pedra': _pedra, 'lob_escola': _escola, 'lob_igreja': _igreja}.get(qual)
    f(m, B) if f else _bloco(m, B, qual) if qual in ('lob_bw', 'lob_bm', 'lob_be') else _galeria(m, B, CASAS[qual])
def _lados(m, g):
    """Paredes de um contorno, viradas para fora."""
    c = _anel(g); return [Ref(c[i], c[(i + 1) % len(c)], 0) for i in range(len(c))]
def _perto(m, g, p): return min(_lados(m, g), key=lambda r: math.dist(r.a + r.t * r.L / 2, p))
def _base(m, B, g, alto, cor, telha, beira=.4, incl=.45, camada='muro_reboco'):
    c = _anel(g); hs = [_y(m, p) for p in c]; y = float(np.median(hs)) + .12; m.wall_ring(B, camada, c, min(hs) - 1, y + alto, cor, .1, y)
    if telha is not None: m.hip(B, g, y + alto, beira, incl, np.array(telha), .3)
    return y
def _piso(m, r): r.y = max(_y(m, r.p(u, 0, 1)[::2]) for u in (.5, r.L / 2, r.L - .5)) + .08; return r.y
def _chao(m, p):
    """Altura do que se pisa num ponto: terreno, mais a espessura do passeio (.13, como em build_map) onde o ha."""
    return _y(m, p) + (.13 if m.SW.contains(Point(p)) else 0)
def _tinta(c): return [round(x ** 2.2 * .97, 4) for x in c]       # o material das placas le a cor sem a converter: assim fica igual ao resto do toldo ou da lona
def _xadrez(D, r, u0, u1, v0, v1, a, b, lado_=.24, o=.012, vaos=()):
    """Azulejo aos quadrados. Os que ficam todos por tras de um vao (u0, u1, v0, v1) nao se fazem."""
    caixa(D, r, u0, u1, v0, v1, 0, o, a, .4, 'f')
    for i, v in enumerate(np.arange(v0, v1 - .02, lado_)):
        for u in np.arange(u0 + (i % 2) * lado_, u1 - .02, 2 * lado_):
            u2, v2 = min(u + lado_, u1), min(v + lado_, v1)
            if not any(q[0] <= u and u2 <= q[1] and q[2] <= v and v2 <= q[3] for q in vaos): caixa(D, r, u, u2, v, v2, o, o + .003, b, .4, 'f')
def _vao_loja(D, r, u, w, v0, v1, aro, la=.1, fundo=.1, fosco=0., folhas=1, cx=(.80, .80, .78)):
    """Vao de loja com ombreiras e verga salientes, caixilho e vidro; fosco = altura do vidro baco em baixo."""
    for a, b, c, d in ((u - la, u, v0, v1 + la), (u + w, u + w + la, v0, v1 + la), (u, u + w, v1, v1 + la), (u, u + w, v0, v0 + .07)): caixa(D, r, a, b, c, d, 0, fundo, aro, .1, 'fcbed')
    caixa(D, r, u, u + w, v0 + .07, v1, .035, .04, cx, .2, 'f')
    for k in range(folhas):
        a, b = u + w * k / folhas + .05, u + w * (k + 1) / folhas - .05; caixa(D, r, a, b, v0 + .12 + fosco, v1 - .05, .04, .045, VIDRO, .9, 'f')
        if fosco: caixa(D, r, a, b, v0 + .12, v0 + .12 + fosco, .04, .045, (.34, .37, .38), .5, 'f')
def _oliveira(m, B):
    """Cafe Oliveira: telhado de duas aguas com empena para a Rua de Sao Joao, varanda sobre azulejo e esplanada coberta, mais alta do que a rua, com degraus."""
    D = B['detalhe']; am, cs, cx = (.72, .64, .48), (.22, .09, .06), (.20, .08, .05); az = ((.34, .13, .08), (.60, .46, .38)); y0 = _base(m, B, OLIV, 6.3, am, None); f, e = _perto(m, OLIV, C((608, 560))[0]), _perto(m, OLIV, C((684, 450))[0]); y = max(_piso(m, f), _piso(m, e)); f.y = e.y = y; L = f.L
    if f.t[0] < 0: raise ValueError('sentido da frente do Cafe Oliveira')       # u cresce de poente para a esquina
    p = [f.a, f.a + f.t * L]; q = Polygon([p[0], p[1], p[1] - f.n * (L - .1), p[0] - f.n * (L - .1)]); m.gable(B, q, q, y0 + 6.3, .32, .9, np.array((.38, .30, .27)), .3, (.42, .24, .17), y0, 'muro_reboco', .1)       # cumeeira paralela a rua
    # res do chao: azulejo aos quadrados, montras, porta em frente aos degraus
    vf = [(L * .06, 2.3, .5), (L * .28, 2.1, .5), (L * .48, 2.3, .5), (L * .71, 1.15, .02), (L * .83, 1.9, .9)]; ge = lambda u: _chao(m, e.p(u, 0, .3)[::2]) - y; ve = [(.6, 2.5, .9), (3.5, 1.1, ge(4.) + .02), (8.4, 1.1, 1.3)]
    for r, vs, b in ((f, vf, 0.), (e, ve, -.72)):
        _xadrez(D, r, 0, r.L, b, 2.64, *az, vaos=[(u - .1, u + w + .1, v - .05, 2.5) for u, w, v in vs]); caixa(D, r, 0, r.L, 2.64, 2.95, 0, .05, cs, .1, 'fcb')
        for u, w, v in vs: _vao_loja(D, r, u, w, v, min(2.4, v + 2.2) if v < -.1 else 2.4, cx, .08, .07, folhas=2 if w > 1.5 else 1, cx=cx)
    # primeiro andar: estores brancos sobre painel de azulejo, varanda e aparelhos de ar condicionado
    _jan(D, e, e.L * .42, 3.9, 1.6, 1.4, (.80, .78, .70), 1, .97); caixa(D, e, e.L * .42 - .1, e.L * .42 + 1.7, 5.36, 5.6, 0, .06, cs, .1, 'fcbed'); _jan(D, f, L * .05, 3.9, L * .14, 1.6, (.80, .78, .70), 1, .97)
    caixa(D, f, L * .21, L * .915, 3.25, 5.7, 0, .02, (.34, .15, .09), .4, 'f'); [_jan(D, f, L * a, 3.3, L * w, 2.3, (.82, .82, .80), 2, .93) for a, w in ((.265, .125), (.495, .115), (.715, .15))]
    a, b = L * .17, L - .15; _varanda(D, f, a, b, 3.25, (.70, .62, .42), 1.25, False, True); caixa(D, f, a - .01, b + .01, 3.05, 3.28, 1.2, 1.27, (.36, .17, .12), .1, 'fcbed')
    for u in (L * .10, L - .95): caixa(D, f, u, u + .8, 3.0 if u < a else 3.35, 3.55 if u < a else 3.9, .05, .38, (.74, .74, .71), .2, 'fcbed')
    # esplanada coberta: chao, muretes, lona com o nome, pilares e cobertura
    livre = ruas.alarga(m, .5); k = next((x for x in (3.2, 2.8, 2.4, 2., 1.6) if not any(livre.contains(Point(f.p(u, 0, x)[::2])) for u in np.linspace(.3, L - .3, 9))), 1.5); s0, s1 = L * .70, L * .70 + 1.6; lo = min(_y(m, f.p(u, 0, o)[::2]) for u in (0, L / 2, L) for o in (0, k)) - y - .5
    cm, lona, bc, ch = (.66, .62, .52), (.84, .83, .79), (.86, .86, .85), (.38, .17, .12); caixa(D, f, 0, L, 2.72, 2.88, 0, k + .15, (.80, .80, .79), .1, 'fbced')
    n = max(1, math.ceil((.02 - (_chao(m, f.p((s0 + s1) / 2, 0, k + .15)[::2]) - y)) / .17)); h = (.02 - (_chao(m, f.p((s0 + s1) / 2, 0, k + .15)[::2]) - y)) / n; fd = k - .3 * (n - 1)       # degraus para dentro da esplanada; o de cima e o proprio chao
    for a, b, o in ((.05, s0, k - .1), (s0, s1, fd), (s1, L - .05, k - .1)): caixa(D, f, a, b, lo, .02, .05, o, ch, .1, 'cfed')
    for i in range(n - 1): caixa(D, f, s0, s1, lo, .02 - h * (n - 1 - i), k - .3 * (i + 1), k - .3 * i, ch, .1, 'fc')
    for a, b in ((0, s0), (s1, L)): caixa(B['mobil'], f, a, b, lo, .5, k - .2, k, cm, .1, 'ftced'); caixa(D, f, a + .04, b - .04, .46, 1.05, k, k + .03, lona, .1, 'ftced')
    for u in (0, L - .2): caixa(B['mobil'], f, u, u + .2, lo, .5, 0, k - .2, cm, .1, 'ced')
    for u in (.1, s0 * .5, s0 - .1, s1 + .1, L - .1): caixa(D, f, u - .07, u + .07, .5, 2.72, k - .17, k - .03, bc, .1, 'fted')       # assentam no murete, nunca na entrada
    for u, w, hh, tx, ct in ((s0 * .27, 2.3, .34, 'CHURRASQUEIRA', (.62, .06, .06)), (s0 * .68, 3.6, .42, 'CAFÉ OLIVEIRA', (.10, .08, .08)), ((s1 + L) / 2, 2., .28, 'CAFÉ OLIVEIRA', (.10, .08, .08))): _placa(m, *f.p(u, .76, k - .03), f.n, w, hh, tx, _tinta(lona), ct)
    for u in (s0 * .2, s0 * .5, s0 * .8): _mesa_baixa(D, f, u, k * .5, .02)
def _pes(D, r, u, o, v0, v1, mu, mo, e, cor):
    """Quatro pes, a mu e mo do centro."""
    for a in (-1, 1):
        for b in (-1, 1): caixa(D, r, u + a * mu - e, u + a * mu + e, v0, v1, o + b * mo - e, o + b * mo + e, cor, .2, 'fted')
def _mesa_baixa(D, r, u, o, v, cor=(.42, .27, .13)):
    """Mesa de cafe com duas cadeiras, sobre um chao a altura v."""
    caixa(D, r, u - .35, u + .35, v + .70, v + .74, o - .35, o + .35, (.60, .60, .58), .4, 'fctedb'); caixa(D, r, u - .03, u + .03, v, v + .7, o - .03, o + .03, (.15, .15, .15), .2, 'fted')
    for s in (-1, 1): c = u + s * .68; caixa(D, r, c - .2, c + .2, v + .42, v + .46, o - .2, o + .2, cor, .1, 'fctedb'); caixa(D, r, c + s * .18 - .02, c + s * .18 + .02, v + .46, v + .86, o - .2, o + .2, cor, .1, 'fctedb'); _pes(D, r, c, o, v, v + .42, .17, .17, .015, cor)
def _arco(D, r, u, v, w, h, aro, vidro=VIDRO, moldura=GRAN):
    """Janela de verga em arco."""
    a = np.linspace(math.pi, 0, 7); s = w * .22; P = lambda g: [(u - g, v - g)] + [(u + w / 2 + (w / 2 + g) * math.cos(t), v + h - s + (s + g) * math.sin(t)) for t in a] + [(u + w + g, v - g)]
    for g, o, c, b in ((.16, .04, moldura, 0), (0, .06, aro, .1)):
        q = P(g); [face(D, [r.p(q[0][0], q[0][1], o), r.p(*q[i], o), r.p(*q[i + 1], o), r.p(*q[i + 1], o)], r.d3(0, 0, 1), (*c, b)) for i in range(1, len(q) - 1)]
    n = max(2, round(w / .5)); [caixa(D, r, u + .06 + (w - .06) * k / n, u + (w - .06) * (k + 1) / n, v + j * (h - s) / 2 + .06, v + (j + 1) * (h - s) / 2, .06, .065, vidro, .9, 'f') for k in range(n) for j in range(2)]
def _azulejo(m, B):
    D = B['detalhe']; y = _base(m, B, AZUJ, 6.4, (.60, .52, .52), (.44, .33, .28), .45, .45); r = _perto(m, AZUJ, C((330, 585))[0]); _piso(m, r); caixa(D, r, 0, r.L, 0, .7, 0, .04, GRAN, 0, 'fc'); caixa(D, r, 0, r.L, 6.2, 6.4, 0, .12, GRAN, 0, 'fcb')
    for i, u in enumerate(np.linspace(1.3, r.L - 2.4, 8)): _arco(D, r, u, 3.9, 1.05, 1.9, (.46, .20, .08)); _arco(D, r, u, .95, 1.05, 1.8, (.46, .20, .08)) if i != 4 else caixa(D, r, u - .1, u + 1.2, .05, 2.6, 0, .05, (.36, .15, .07), .1, 'fced')
    _varanda(D, r, r.L * .55, r.L * .55 + 3.2, 3.75, (.42, .16, .10), .8, False, True)
def _condes(m, B):
    """Praca dos Condes: vaos com ombreiras de granito ate ao chao, tres toldos com o nome e mesas altas. A rua sobe para nascente, por isso cada vao, mesa e banco assenta no chao que tem por baixo."""
    D = B['detalhe']; cs, bg = (.26, .15, .10), (.62, .52, .35); y = _base(m, B, CONDES, 6.2, (.74, .73, .70), (.38, .30, .27), .25, .5); f, e = _perto(m, CONDES, C((895, 445))[0]), _perto(m, CONDES, C((770, 385))[0]); q = _perto(m, CONDES, C((797, 441))[0]); y = max(_piso(m, r) for r in (f, e, q)); L = f.L
    if f.t[0] < 0: raise ValueError('sentido da frente dos Condes')       # u cresce da esquina para nascente
    for r in (f, e, q): r.y = y; caixa(D, r, 0 if r is e else -.03, r.L if r is f else r.L + .03, -1.6, 2.85, 0, .03, cs, .1, 'fced')       # pintura ate abaixo do chao e a dar a volta nas esquinas
    g = lambda r, u, o=.3: _chao(m, r.p(u, 0, o)[::2]) - y
    for u, w, n, fo in ((1.5, 1., 1, 0.), (3., 1.15, 1, .75), (4.8, 1.3, 1, .75), (6.55, 1.35, 1, .75), (9., 1.65, 2, 0.)): v = g(f, u + w / 2); _vao_loja(D, f, u, w, v + (.02 if not fo else .1), 2.3, GRAN, .17, .1, fo, n, (.80, .80, .78) if u < 8 else (.05, .05, .05))
    for u, w, h, s in ((1.2, .9, 1.5, .12), (4.5, 1.15, 1.6, .97), (8.9, 1.15, 1.6, .97)): caixa(D, f, u - .17, u + w + .17, 3.68, 3.85 + h + .17, 0, .05, GRAN, .1, 'fcbed'); _jan(D, Ref(f.a + f.n * .03, f.a + f.t * L + f.n * .03, y), u, 3.85, w, h, (.50, .47, .42), 2, s)
    # toldos com o nome na sanefa
    for a, b, tx in ((1.15, 4.4, 'PRAÇA'), (4.5, 8.35, 'DOS CONDES'), (8.45, L - .15, 'PRAÇA DOS CONDES')): m.bairros._toldo(D, f, a, b, 2.98, 1.3, bg, .55); caixa(D, f, a, b, 2.36, 2.43, 1.3, 1.34, (.82, .82, .80), .1, 'fcbed'); w = .15 * len(tx) + .2; _placa(m, *f.p(b - .12 - w / 2, 2.29, 1.235), f.n, w, .22, tx, _tinta(bg), (.10, .08, .07))
    v = g(e, e.L * .5 + .5); caixa(D, e, e.L * .5, e.L * .5 + 1., v + .02, v + 2.2, .03, .06, (.50, .50, .49), .2, 'fced')       # porta lateral
    caixa(D, f, .3, .42, 3.4, 4.3, .05, .75, (.12, .05, .04), .2, 'fctbed'); c = e.p(.4, 0, .2)[::2]; tubo(D, *c, y + 2.9, y + 7., .1, (.50, .51, .52), .5, 6); caixa(D, e, .3, .5, 2.9, 3.1, 0, .3, (.50, .51, .52), .5, 'fcbed')       # reclamo e chamine da cozinha
    # esplanada: mesas altas e bancos, encostados aos panos de parede para as portas ficarem livres
    vm, md = (.52, .05, .05), (.46, .29, .14); o = 1.; v = g(f, 3.55, o); caixa(D, f, 3.25, 3.85, v + 1.04, v + 1.08, o - .3, o + .3, md, .1, 'fctedb'); caixa(D, f, 3.52, 3.58, v, v + 1.04, o - .03, o + .03, vm, .2, 'fted'); [caixa(D, f, 3.55 - a, 3.55 + a, v - .02, v + .04, o - b, o + b, vm, .2, 'fcted') for a, b in ((.27, .025), (.025, .27))]
    v = g(f, 5.95, o); caixa(D, f, 5.45, 6.45, v + 1.04, v + 1.08, o - .3, o + .3, md, .1, 'fctedb'); _pes(D, f, 5.95, o, v - .04, v + 1.04, .46, .26, .02, vm)
    for u, s in ((2.9, -1), (4.2, 1), (5., -1), (6.9, 1), (7.75, -1), (8.4, 1)): _banco(D, f, u, o, g(f, u, o), s, vm)
def _banco(D, r, u, o, v, s, cor):
    """Banco alto com encosto do lado s, apoio para os pes e pernas ate ao chao v (um pouco enterradas, por causa da inclinacao)."""
    caixa(D, r, u - .19, u + .19, v + .74, v + .78, o - .19, o + .19, cor, .2, 'fctedb'); caixa(D, r, u + s * .18 - .015, u + s * .18 + .015, v + .78, v + 1.02, o - .19, o + .19, cor, .2, 'fctedb'); _pes(D, r, u, o, v - .03, v + .74, .17, .17, .016, cor)
    for b in (-1, 1): caixa(D, r, u - .17, u + .17, v + .28, v + .31, o + b * .17 - .012, o + b * .17 + .012, cor, .2, 'ftc')
def _cadeiras(D, f, u, o, cor=(.52, .05, .05)):
    caixa(D, f, u, u + .6, .68, .72, o - .3, o + .3, (.40, .22, .10), .1, 'fctedb'); caixa(D, f, u + .27, u + .33, 0, .68, o - .03, o + .03, (.15, .15, .15), .2, 'fted')
    for a in (-.5, .72): caixa(D, f, u + a, u + a + .38, .42, .46, o - .19, o + .19, cor, .1, 'fctedb'); b = u + a if a < 0 else u + a + .34; caixa(D, f, b, b + .04, 0, .86, o - .19, o + .19, cor, .1, 'fted')
def _pedra(m, B):
    y = _base(m, B, PEDRA, 5.4, (.60, .54, .44), (.44, .33, .28), .25, .5, 'muro_pedra'); r = _perto(m, PEDRA, C((1053, 398))[0]); _piso(m, r); D = B['detalhe']; caixa(D, r, r.L * .45, r.L * .45 + 1.2, 0, 2.3, 0, .06, (.30, .16, .10), .1, 'fced'); [_jan(D, r, u, 3.2, .9, 1.3, (.60, .58, .54)) for u in (1.2, r.L * .46, r.L - 2.2)]
def _escola(m, B):
    """Escola antiga: parede branca gasta, janelas largas em arco com molduras de granito."""
    y = _base(m, B, ESCOLA, 4.7, (.70, .69, .66), (.36, .29, .26), .4, .48); D = B['detalhe']
    for r in _lados(m, ESCOLA):
        if r.L < 5: continue
        _piso(m, r); r.y = max(r.y, y - .3); caixa(D, r, 0, r.L, -.4, .55, 0, .05, GRAN, 0, 'fc'); caixa(D, r, 0, r.L, 4.5, 4.7, 0, .1, (.60, .59, .56), .1, 'fcb'); n = max(1, int((r.L - 1.4) / 3.3)); [_arco(D, r, r.L * (k + .5) / n - 1.05, 1.35, 2.1, 2.2, (.30, .16, .10)) for k in range(n)]
def _igreja(m, B):
    D = B['detalhe']; c = _anel(IGREJA); hs = [_y(m, p) for p in c]; y = float(np.median(hs)) + .15; lo = min(hs) - 1; H = 9.; a, b = C((545, 1010), (510, 1167)); m.wall_ring(B, 'muro_reboco', c, lo, y + H, BRANCO, .1, y); T = (.45, .33, .28)
    nave = Polygon(C((545, 1010), (884, 1042), (860, 1244), (510, 1167))); nave = Polygon(C((545, 1006), (889, 1076 - 45), (845, 1240), (510, 1167))); m.gable(B, shapely.geometry.polygon.orient(nave, -1), nave.minimum_rotated_rectangle, y + H, .35, .5, np.array(T), .3, BRANCO, y, 'muro_reboco', .1); m.hip(B, Polygon(C((889, 1040), (966, 1056), (918, 1298), (808, 1274))), y + H - .6, .35, .5, np.array(T), .3); m.hip(B, Polygon(C((945, 1115), (1003, 1128), (977, 1248), (920, 1236))), y + H - 1.2, .3, .45, np.array(T), .3)
    f = lado(a, b, y, np.array([-1., .2])); L = f.L; pk = y + H; top = H + L / 2 * .5 + .5; q = [(0, 0), (L, 0), (L, H), (L / 2, top), (0, H)]; face(D, [f.p(q[i][0], q[i][1], .06) for i in (0, 1, 2, 4)], f.d3(0, 0, 1), (*AZUL, .4)); face(D, [f.p(0, H, .06), f.p(L, H, .06), f.p(L / 2, top, .06), f.p(L / 2, top, .06)], f.d3(0, 0, 1), (*AZUL, .4))
    for u in (0, L - .7): caixa(D, f, u, u + .7, -.4, H + .3, 0, .22, GRAN, 0, 'fced')
    caixa(D, f, 0, L, -.4, .7, 0, .16, GRAN, 0, 'fc'); caixa(D, f, 0, L, H - .25, H + .1, 0, .28, GRAN, 0, 'fcb')
    for s in (0, 1):       # cornija inclinada do frontao
        p, w = ((0, H), (L / 2, top)) if s == 0 else ((L / 2, top), (L, H)); [face(D, [f.p(p[0], p[1] - .1, o), f.p(w[0], w[1] - .1, o), f.p(w[0], w[1] + .3, o), f.p(p[0], p[1] + .3, o)], f.d3(0, 0, 1), (*GRAN, 0)) for o in (.3,)]; face(D, [f.p(p[0], p[1] + .3, .3), f.p(w[0], w[1] + .3, .3), f.p(w[0], w[1] + .3, -.3), f.p(p[0], p[1] + .3, -.3)], (0, 1, 0), (*GRAN, 0))
    u = L / 2; caixa(D, f, u - 1.45, u + 1.45, 0, 4.1, .06, .2, GRAN, 0, 'fced'); caixa(D, f, u - .95, u + .95, 0, 3.4, .2, .22, (.20, .10, .06), .2, 'f'); caixa(D, f, u - .02, u + .02, 0, 3.4, .22, .24, (.10, .05, .03), .1, 'f'); caixa(D, f, u - 1.8, u + 1.8, 4.1, 4.5, .06, .4, GRAN, 0, 'fcbed')
    for x in (u, u - L * .3, u + L * .3): _arco(D, Ref(f.a + f.n * .07, f.a + f.t * L + f.n * .07, y), x - .6, 5.4 if x == u else 5., 1.2, 2.3, (.76, .76, .74), VIDRO, GRAN)
    caixa(D, f, u - .1, u + .1, top + .2, top + 1.9, -.1, .1, GRAN, 0, 'fcted'); caixa(D, f, u - .5, u + .5, top + 1.1, top + 1.3, -.1, .1, GRAN, 0, 'fctbed')
    for r in _lados(m, IGREJA):
        if r.L > 6 and abs(r.n @ f.n) < .5: r.y = y; [_arco(D, r, x, 5., 1., 2., (.76, .76, .74)) for x in np.arange(2.4, r.L - 2, 4.6)]; caixa(D, r, 0, r.L, -.4, .6, 0, .08, GRAN, 0, 'fc'); caixa(D, r, 0, r.L, H - .3, H, 0, .2, GRAN, 0, 'fcb')
    # torre: base branca com cunhais, relogio, sineira de arcos, cupula com lanternim
    m.wall_ring(B, 'muro_reboco', _anel(Polygon(TORRE)), lo, y + 21.5, BRANCO, .1, y)
    for r in _lados(m, Polygon(TORRE)):
        r.y = y; W = r.L; [caixa(D, r, x, x + .5, -.4, 21.5, 0, .12, GRAN, 0, 'fced') for x in (0, W - .5)]; [caixa(D, r, -.25, W + .25, v, v + .45, 0, .35, GRAN, 0, 'fcbed') for v in (9., 14.2, 21.2)]; _arco(D, r, W / 2 - .75, 15.6, 1.5, 4.6, (.05, .05, .05), (.04, .04, .045)); caixa(D, r, W / 2 - .28, W / 2 + .28, 17.2, 17.9, .07, .35, (.34, .26, .10), .6, 'ftced'); _arco(D, r, W / 2 - .45, 10.4, .9, 1.4, (.60, .60, .58)); a = np.linspace(0, 2 * math.pi, 13)
        for R, o, cr in ((.85, .13, GRAN), (.68, .15, (.86, .86, .84))): [face(D, [r.p(W / 2, 13., o), r.p(W / 2 + R * math.cos(p), 13. + R * math.sin(p), o), r.p(W / 2 + R * math.cos(w), 13. + R * math.sin(w), o), r.p(W / 2 + R * math.cos(w), 13. + R * math.sin(w), o)], r.d3(0, 0, 1), (*cr, .1)) for p, w in zip(a[:-1], a[1:])]
        caixa(D, r, W / 2 - .03, W / 2 + .03, 13., 13.55, .16, .17, (.05, .05, .05), 0, 'f'); caixa(D, r, W / 2, W / 2 + .38, 12.97, 13.03, .16, .17, (.05, .05, .05), 0, 'f'); caixa(D, r, -.15, .45, 21.6, 22.9, -.45, .15, GRAN, 0, 'fcted')
    o = np.array(Polygon(TORRE).centroid.coords[0]); m.bairros._plano(m, B, Polygon(TORRE), y + 21.6, GRAN); a = np.arange(9) * math.pi / 4 + math.pi / 8; N = [(1.65, 21.6), (1.65, 22.3), (1.5, 23.1), (1.05, 23.9), (.5, 24.3), (.42, 24.4), (.42, 25.4), (.5, 25.5), (.25, 26.), (.03, 26.3)]
    for (r0, h0), (r1, h1) in zip(N[:-1], N[1:]):
        for i in range(8): q = lambda r, h, k: (o[0] + r * math.cos(a[k]), y + h, o[1] + r * math.sin(a[k])); w = a[i] + math.pi / 8; face(D, [q(r0, h0, i), q(r0, h0, i + 1), q(r1, h1, i + 1), q(r1, h1, i)], (math.cos(w), (r0 - r1) / max(h1 - h0, .1), math.sin(w)), (*BRANCO, .1))
    tubo(D, *o, y + 26.2, y + 27.6, .05, (.25, .25, .26), .4, 5)
def _bloco(m, B, qual):
    """Predio de lojas em baixo e habitacao em cima, em azulejo branco, com varandas nos cantos."""
    D = B['detalhe']; g = CASAS[qual]; n, H0, HP = {'lob_bw': (4, 3.6, 2.85), 'lob_bm': (3, 3.6, 2.85), 'lob_be': (3, 3.6, 2.85)}[qual]; cor = (.78, .78, .77) if qual == 'lob_bw' else (.64, .64, .63); H = H0 + n * HP + .5; y = _base(m, B, g, H, cor, None); m.hip(B, g.buffer(-.15, join_style=2), y + H - .45, 0, .16, np.array((.33, .28, .25)), .3); c = np.array(g.centroid.coords[0]); VC = (.70, .62, .60) if qual == 'lob_bw' else (.58, .58, .575)
    for r in _lados(m, g):
        if r.L < 8: continue
        r.y = y; L = r.L; frente = _livre(r, g); k = max(2, round(L / 4.4)); w = L / k
        if qual == 'lob_bw': [caixa(D, r, 0, L, v, v + .02, 0, .004, (.60, .60, .59), 0, 'f') for v in np.arange(H0, H, .95)]; [caixa(D, r, u, u + .02, H0, H, 0, .004, (.60, .60, .59), 0, 'f') for u in np.arange(1.1, L, 1.1)]
        caixa(D, r, 0, L, H0 - .3, H0 - .05, 0, .15, cor, .1, 'fcb'); caixa(D, r, 0, L, H - .12, H + .06, -.1, .1, (.50, .50, .49), .1, 'fcb')
        for j in range(k):
            u = j * w
            if frente: caixa(D, r, u + .35, u + w - .35, .15, 2.8, 0, .04, VIDRO, .9, 'f'); [caixa(D, r, x - .035, x + .035, .1, 2.85, .04, .08, (.78, .78, .77), .2, 'fed') for x in np.linspace(u + .35, u + w - .35, 4)]; (j % 3 == 1) and caixa(D, r, u + .3, u + w - .3, 2.8, 3.25, 0, .1, ((.10, .16, .34), (.40, .08, .10), (.14, .30, .20))[(j + k) % 3], .1, 'fcb')
            for z in range(n):
                v = H0 + z * HP; canto = j in (0, k - 1) if L > 14 else j == 0
                if canto: caixa(D, r, u + .4, u + w - .4, v + .08, v + 2.35, 0, .03, (.16, .17, .19) if qual != 'lob_bw' else (.62, .60, .58), .1, 'f'); _jan(D, r, u + w / 2 - .9, v + .08, 1.8, 2.15, estore=(.3, .9, .6)[(z + j) % 3]); _varanda(D, r, u + .15, u + w - .15, v + .02, VC, 1.2)
                else: _jan(D, r, u + w / 2 - .85, v + .95, 1.7, 1.2, (.72, .72, .71), 2, (.15, .9, .5, .7)[(z * 3 + j) % 4])
    q = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; t = (q[1] - q[0]) / math.dist(q[0], q[1]) if math.dist(q[0], q[1]) > math.dist(q[1], q[2]) else (q[2] - q[1]) / math.dist(q[1], q[2])
    for s in (-.24, .24): p = c + t * s * max(math.dist(q[0], q[1]), math.dist(q[1], q[2])); r = Ref(p - t * 2., p + t * 2., y); caixa(D, r, 0, 4., H - .4, H + 1.9, -1.6, 1.6, (.56, .56, .56), .1, 'fctbed')
def _livre(r, g):
    p = r.a + r.t * r.L / 2 + r.n * 2.; return not any(q.contains(Point(p)) for q in (L1, L2))
def _galeria(m, B, g):
    y = _base(m, B, g, 3.6, (.62, .62, .61), None); m.bairros._plano(m, B, g, y + 3.4, (.70, .69, .66)); D = B['detalhe']
    r = _perto(m, g, np.array(PARQ.centroid.coords[0])); r.y = y; caixa(D, r, .3, r.L - .3, .1, 2.7, 0, .04, VIDRO, .9, 'f'); [caixa(D, r, x - .04, x + .04, 0, 2.8, .04, .09, (.75, .75, .74), .2, 'fed') for x in np.linspace(.3, r.L - .3, 5)]; caixa(D, r, 0, r.L, 2.8, 3.5, 0, .9, (.30, .12, .16) if g is L2 else (.54, .54, .53), .1, 'fcbed'); _placa(m, *r.p(r.L / 2, 3.15, .93), r.n, min(3.6, r.L - .6), .4, 'CAFÉ' if g is L2 else 'LOJAS', (.30, .12, .16) if g is L2 else (.54, .54, .53), (.90, .88, .80))
# ---------------------------------------------------------------- a volta
def _candeeiro(m, p):
    """Candeeiro verde antigo de tres lanternas."""
    D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p); V = (.03, .13, .08); tubo(D, *p, y - .2, y + 3.6, .055, V, .3, 6); tubo(D, *p, y, y + .7, .12, V, .3, 6); r = Ref(p - [.5, 0], p + [.5, 0], y); caixa(D, r, 0, 1., 3.1, 3.16, -.03, .03, V, .4, 'fctbed')
    for u, v in ((.0, 3.2), (.5, 3.6), (1., 3.2)): caixa(D, r, u - .13, u + .13, v, v + .36, -.13, .13, (.84, .82, .70), .9, 'fted'); caixa(D, r, u - .18, u + .18, v + .36, v + .46, -.18, .18, V, .4, 'fctbed')
def _estatua(m):
    """Homem de fato com uma mala, em bronze, sobre uma pedra no canteiro redondo."""
    p = ESTATUA; y = _y(m, p); B = m.chunks[m.cid(*p)]; D = B['detalhe']; BZ = (.16, .17, .13); a = np.linspace(0, 2 * math.pi, 17); K = p + np.c_[np.cos(a), np.sin(a)] * 2.6
    for i in range(16): murete(m, K[i], K[i + 1], y - .6, y + .28, y + .28, (.50, .49, .46), .18)
    for R0, R1, h0, h1 in ((2.5, 1.7, .25, .75), (1.7, .2, .75, .95)):
        for i in range(16): w = (a[i] + a[i + 1]) / 2; f = lambda R, h, k: (p[0] + R * math.cos(a[k]), y + h, p[1] + R * math.sin(a[k])); face(D, [f(R0, h0, i), f(R0, h0, i + 1), f(R1, h1, i + 1), f(R1, h1, i)], (math.cos(w), 1.4, math.sin(w)), (.10, .17, .05, .3))
    d = np.array([.55, -.83]); r = Ref(p - d * .6, p + d * .6, y); caixa(B['muro_reboco'], r, 0, 1.2, .3, 1.5, -.55, .55, (.36, .35, .30), .1, 'fcted'); q = lambda u0, u1, v0, v1, o0, o1: caixa(D, r, u0, u1, 1.5 + v0, 1.5 + v1, o0, o1, BZ, .5, 'fctbed')
    q(.36, .54, 0, .85, -.12, .10); q(.64, .82, 0, .85, -.02, .22); q(.32, .86, .75, 1.45, -.16, .18); q(.22, .34, .78, 1.42, -.10, .10); q(.84, .97, .72, 1.42, -.08, .12); q(.47, .71, 1.48, 1.80, -.12, .14); q(.42, .76, 1.74, 1.80, -.18, .20); q(.46, .72, 1.80, 1.92, -.13, .15); q(.88, .98, .0, .42, -.30, .32)
def _totem(m, p):
    y = _y(m, p); r = Ref(p - np.array([.9, -.3]) * .6, p + np.array([.9, -.3]) * .6, y); D = m.chunks[m.cid(*p)]['mobil']; caixa(D, r, 0, r.L, -.4, 7., -.16, .16, (.10, .16, .36), .4, 'fcted')
    for i, c in enumerate(((.80, .80, .79), (.52, .07, .09), (.80, .80, .79), (.78, .60, .10), (.80, .80, .79))): [caixa(D, r, .1, r.L - .1, 6. - i * .95, 6.8 - i * .95, *(o if s else (-o[1], -o[0])), c, .2, 'ft') for s in (0, 1) for o in ((.16, .18),)]
def exteriores(m, CHAO):
    if not feito(m): return
    _lombas(m); m.OCUPADO += [*CASAS.values(), PRACA, LARGO, ADRO, PARQ, RAMPA, LAT, SUL_W, CAMPO]; tira = shapely.union_all([m.RALL.intersection(PARQ.buffer(90)).buffer(.05), m.BU.intersection(PARQ.buffer(90)), m.SW.intersection(PARQ.buffer(90)), *HORTA])
    CHAO += [(q, k, c) for g, k, c in ((PARQ, 170, 120), (RAMPA, 170, 125), (LAT, 170, 120), (SUL_W, 170, 110), (CAMPO, 0, 140)) for q in m.polys(g.difference(tira)) if q.area > .6]; livre = lambda p, d=.3: not ruas.alarga(m, d).contains(Point(p))
    _estatua(m); [_candeeiro(m, p) for p in C((1050, 562), (1160, 560), (1150, 690)) if livre(p, .4)]
    e = np.array(C((1198, 498), (1252, 650), (1318, 862))); h = [_y(m, p) for p in e]; _muro(m, e, .4, (.66, .65, .62), .22); [_guarda(m, a + (b - a) * k, a + (b - a) * (k + .5), 1.25, (.03, .13, .08), .28) for a, b in zip(e[:-1], e[1:]) for k in (0, .5)]
    for q in CANT:       # canteiros do largo, com o cruzeiro no do meio
        c = _anel(q); [murete(m, c[i], c[(i + 1) % len(c)], _y(m, c[i]) - .6, _y(m, c[i]) + .35, _y(m, c[(i + 1) % len(c)]) + .35, (.52, .42, .34), .2) for i in range(len(c))]
    from canedo import _cruzeiro
    _cruzeiro(m, np.array(CANT[1].centroid.coords[0]), np.array([.24, -.97])); a, b = P5((420, 516), (780, 384)); [_muro(m, [a, b], .35, (.60, .59, .56), .25)] if livre((a + b) / 2, .3) else None
    p = P5((850, 372))[0]; p = next((q for q in (p, p + [1, 3], p + [2, 5]) if livre(q, .8)), None); p is not None and _totem(m, p); [_haste(m, p, 7.5, (.60, .61, .62), .07) for p in P5((610, 470), (400, 640)) if livre(p, .6)]
    f = _perto(m, BW, P5((246, 757))[0]); _piso(m, f); f.y = max(f.y, _y(m, f.p(f.L / 2, 0, 1)[::2]) + .1); D = m.chunks[m.cid(*f.a)]['detalhe']; caixa(D, f, .5, f.L - .5, 3.0, 3.75, .02, .16, (.06, .07, .12), .2, 'fcbed'); _placa(m, *f.p(f.L / 2, 3.38, .2), f.n, 5.6, .4, 'SÃO TIAGO DE LOBÃO', (.06, .07, .12), (.86, .66, .16)); [_cadeiras(D, f, u, 2.2) for u in (2., 5., 8., 11.)]
def relvados(m): return [RELV_P, JARD, *CANT, *HORTA] if feito(m) else []
def arvores(m):
    if not feito(m): return []
    v = [(*p, k, s) for p, k, s in zip(C((1085, 540), (1088, 655), (1195, 700), (480, 800), (760, 880), (710, 690), (870, 735), (880, 910), (1080, 960), (450, 720), (570, 850), (160, 905), (1250, 760)), (2, 2, 2, 2, 0, 2, 2, 2, 2, 2, 2, 2, 2), (.5, .5, .35, .95, 1.1, .9, .85, .8, 1., .7, .5, .3, .4))]; return [q for q in v if not ruas.alarga(m, .6).contains(Point(q[:2]))]
