"""Posto da GNR, capelas e igreja de Canedo, pedidos pelo dono do projeto a 28/12/2026 (pontos 4 e 5). Chamado por bairros.py; a capela da Piedade entra por referencias.py e a de Santa Luzia esta em moradas.py.
Real: posicao e planta de cada edificio (Overture/OpenStreetMap) e alturas do terreno. Visto no local, so como referencia: forma, cores, vaos, muros, adros e plantas. Aproximado: as medidas em altura."""
import math
import ruas
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from ruas import Ref, caixa, face, tubo, INOX
from referencias import X, _placa, _tampa, dentro
from gassamar import lado, murete, parede
from bar75 import _y, _anel, VIDRO
from canedo import _jan, _varanda, _haste, _guarda, _muro
from capelas import _cruz
from moradas import _empena, _beirada, _frente, _alto

BR, BR2, GRAN, GRAN2, CIM = (.88, .88, .86), (.80, .80, .78), (.56, .53, .47), (.46, .44, .39), (.58, .57, .54)
TELHA, VERDE, PRETO, MAD = (.42, .27, .19), (.03, .15, .08), (.05, .05, .055), (.20, .095, .04)
P_ = lambda *p: Polygon(X(*p))

# ---- posto da GNR, Rua Principal 1586
GNR = P_((460.5, -226.3), (438.1, -218.9), (441.5, -207.2), (464.2, -214.3))
_a, _b, _c, _d = X((460.5, -226.3), (438.1, -218.9), (441.5, -207.2), (464.2, -214.3)); MEIO = .53       # parte alta a nascente, parte baixa a poente
GNR_A, GNR_B = Polygon([_a, _a + (_b - _a) * MEIO, _d + (_c - _d) * MEIO, _d]), Polygon([_a + (_b - _a) * MEIO, _b, _c, _d + (_c - _d) * MEIO])
ALPEN = P_((470.6, -201.5), (468.8, -207.3), (451.7, -201.9), (453.5, -196.1))
LOTE_G = P_((436, -230.2), (468.6, -240.6), (474, -205), (471, -198), (450, -192), (441, -205))
# ---- capela de Santa Ana, Sousanil
ANA = P_((1321.3, -1079.9), (1320.1, -1079.6), (1319.2, -1074.1), (1311.6, -1072.5), (1310.3, -1071.4), (1310.2, -1069.6), (1311, -1068.4), (1312.7, -1068.1), (1325.5, -1070), (1327.5, -1071.2), (1327.7, -1072.9), (1326.7, -1075))
ANA_N = P_((1310.2, -1070.6), (1311.6, -1072.5), (1319.2, -1074.1), (1326.7, -1075), (1327.6, -1072.6), (1325.5, -1070), (1312.7, -1068.1), (1311, -1068.4)).buffer(.9, quad_segs=5).buffer(-.9, quad_segs=5).buffer(-.6).buffer(.6, quad_segs=6)
ANA_C = P_((1321.3, -1079.9), (1320.1, -1079.6), (1319.2, -1074.1), (1324.4, -1074.7))
ADRO_A = P_((1308.5, -1076.5), (1320, -1081.5), (1331, -1079), (1332, -1068.6), (1310, -1066.4), (1307.6, -1068.5))
# ---- capela de Nossa Senhora das Dores, Rua das Capelas
DORES = P_((1800.2, -1833.6), (1796.4, -1836.7), (1792.4, -1831.9), (1796, -1828.4))
ADRO_D = P_((1807, -1836.2), (1812, -1846), (1806, -1857), (1792, -1851), (1787, -1838), (1789, -1831), (1796.5, -1824.5), (1801.5, -1823)); VELAS = X((1799.5, -1825.2))[0]
# ---- capela mortuaria, Rua do Jardim
MORT = P_((352.5, 153.3), (347.5, 150.2), (338.1, 156.1), (340.1, 160.1), (342.7, 162.1), (350.3, 164.9))
ADRO_M = P_((334, 153), (346, 146), (356, 151.5), (354.5, 168), (347, 168.5), (337.5, 163.5))
# ---- igreja matriz: u do adro para nascente, w da parede norte para sul
_e, _s = np.array([.955, .296]), np.array([-.296, .955]); M0 = X((62.6, -8.1))[0]
I = lambda u, w: M0 + _e * u + _s * w
_ret = lambda u0, u1, w0, w1: Polygon([I(u0, w0), I(u1, w0), I(u1, w1), I(u0, w1)])
NAVE, TORRE, ANEXO, CRUZEIRO_, CAPELA_M = _ret(0, 21.8, 0, 12.5), _ret(0, 5.4, 11.7, 17.), _ret(5.3, 11.1, 12.4, 14.4), _ret(21.7, 28.2, -2.7, 14.4), _ret(28.1, 33.4, 1.7, 10.2)
MATRIZ = shapely.union_all([NAVE, TORRE, ANEXO, CRUZEIRO_, CAPELA_M]).buffer(.05, join_style=2)
ADRO_I = Polygon([I(-9, -3.), I(34.5, -5.6), I(36.5, 12), I(29, 17.5), I(-9, 19.5)])
LARGO_I = P_((22, 4), (40, -7), (62, -9.5), (57.5, 9), (52, 22), (47.5, 21), (24, 28), (15, 17))

CASAS = {'cs_gnr': GNR, 'cs_ana': ANA, 'cs_dores': DORES, 'cs_mort': MORT, 'cs_matriz': MATRIZ}
NOMES = tuple(CASAS); LOTES = {'cs_gnr': LOTE_G, 'cs_ana': ADRO_A, 'cs_dores': ADRO_D, 'cs_mort': ADRO_M, 'cs_matriz': shapely.union_all([ADRO_I, LARGO_I])}

def tem(m, k): return dentro(m, LOTES[k].buffer(12))
def estradas(m, roads): pass
def pavimento(m):
    if tem(m, 'cs_dores'): m.RU[1] = shapely.union_all([m.RU[1], ADRO_D.difference(DORES.buffer(2.6, join_style=2)).difference(Point(VELAS).buffer(1.6))]).buffer(0)       # largo em alcatrao
def _livre(m, g): z = g.buffer(6); return g.difference(shapely.union_all([m.RALL.intersection(z).buffer(.05), m.SW.intersection(z), m.BU.intersection(z)]))
def passeios(m): return Polygon()
def limpo(): return shapely.union_all([*[g.buffer(4 if k in ('cs_dores', 'cs_matriz') else .4) for k, g in LOTES.items()], ALPEN])
def edificios(m, bld):
    for k, g in CASAS.items():
        if not tem(m, k): continue
        zona = shapely.union_all([g.buffer(1.2), ALPEN]) if k == 'cs_gnr' else g.buffer(1.2)
        m.centro.troca(m, bld, zona, ((g, k, (150, 86, 62) if k != 'cs_ana' else (60, 60, 62)),))
def relevo(m):
    """Os adros ficam quase planos; entre o edificio e a rua o terreno faz uma rampa direita, sem altos nem covas."""
    for k, g in (('cs_ana', ANA.buffer(1.6)), ('cs_dores', DORES.buffer(2.6)), ('cs_mort', MORT.buffer(1.2)), ('cs_matriz', MATRIZ.buffer(1.8)), ('cs_gnr', GNR.buffer(1.2))):
        if not tem(m, k): continue
        x0, z0, x1, z1 = g.buffer(18).bounds; s = np.s_[int((z0 + m.HALF) // m.G):int((z1 + m.HALF) // m.G) + 2, int((x0 + m.HALF) // m.G):int((x1 + m.HALF) // m.G) + 2]; P = shapely.points(m.X[s], m.Z[s]); d = shapely.distance(g, P); h = m.H[s]; y = float(np.median(h[d < .1])); rua = m.RALL.intersection(g.buffer(30))
        if rua.is_empty: e, yr = np.full(d.shape, 99.), np.full(d.shape, y)
        else: e = shapely.distance(rua, P); q = shapely.get_coordinates(shapely.line_interpolate_point(shapely.shortest_line(P, rua), 1, normalized=True)).reshape(*d.shape, 2); yr = m.bil(m.H, q[..., 0], q[..., 1])
        b = np.maximum(e - 3., 0); a = np.clip(d / np.maximum(d + b, .1), 0, 1); alvo = y + (yr - y) * a; w = np.clip((17 - d - e) / 5, 0, 1); w = np.maximum(w, np.clip(1 - d / 7, 0, 1)); w = w * w * (3 - 2 * w) * np.clip((e - .5) / 1.5, 0, 1); h += (alvo - h) * w
    if tem(m, 'cs_gnr'):       # descida do portao para o patio dos carros: sempre a mesma inclinacao (15 %), para qualquer carro voltar a subir
        c = X((465, -235), (465.3, -228), (467.8, -218), (467.5, -207)); L = LineString(c); x0, z0, x1, z1 = L.buffer(9).bounds; s = np.s_[int((z0 + m.HALF) // m.G):int((z1 + m.HALF) // m.G) + 2, int((x0 + m.HALF) // m.G):int((x1 + m.HALF) // m.G) + 2]; P = shapely.points(m.X[s], m.Z[s]); h = m.H[s]
        y0 = float(m.bil(m.H, *[np.array([v]) for v in c[0]])[0]); u = shapely.line_locate_point(L, P); alvo = y0 - 4.2 * u / L.length; w = np.clip((6.5 - shapely.distance(L, P)) / 3, 0, 1); w = w * w * (3 - 2 * w); e = shapely.distance(m.RALL.intersection(L.buffer(30)), P); h += (alvo - h) * w * np.clip((e - .5) / 1.5, 0, 1)

# ---------------------------------------------------------------- pecas
def _moldura(D, r, u, v, w, h, e=.2, cor=GRAN, o=.05): caixa(D, r, u - e, u + w + e, v - e, v + h + e, 0, o, cor, 0, 'fcbed')
def _janela(D, r, u, v, w, h, cor=GRAN, aro=BR, n=2, estore=0., grade=False):
    _moldura(D, r, u, v, w, h, cor=cor); caixa(D, r, u, u + w, v, v + h, .05, .07, aro, .1, 'fcbed'); k = (w - .06 * (n + 1)) / n
    for i in range(n): caixa(D, r, u + .06 + i * (k + .06), u + (i + 1) * (k + .06), v + .06, v + h - .06, .07, .075, VIDRO, .9, 'f')
    if estore: caixa(D, r, u + .04, u + w - .04, v + h * (1 - estore), v + h - .02, .075, .09, (.80, .79, .75), .1, 'fb')
    if grade: [caixa(D, r, x - .012, x + .012, v, v + h, .09, .115, PRETO, .3, 'fed') for x in np.linspace(u + .1, u + w - .1, max(3, int(w / .16)))]; [caixa(D, r, u, u + w, v + h * q, v + h * q + .025, .09, .115, PRETO, .3, 'fcb') for q in (.33, .66)]
def _arco(D, r, c, v, w, h, cor, o=.02, brilho=.1, n=8):
    """Vao cheio com a parte de cima em meia volta: h e a altura total."""
    R = w / 2; z = v + h - R; k = np.linspace(0, math.pi, n + 1); q = lambda t: r.p(c + R * math.cos(t), z + R * math.sin(t), o); face(D, [r.p(c - R, v, o), r.p(c + R, v, o), r.p(c + R, z, o), r.p(c - R, z, o)], r.d3(0, 0, 1), (*cor, brilho))
    for a, b in zip(k[:-1], k[1:]): face(D, [r.p(c, z, o), q(a), q(b), q(b)], r.d3(0, 0, 1), (*cor, brilho))
def _cunhais(D, r, h, cor=GRAN, w=.45): [caixa(D, r, a, b, 0, h, 0, .05, cor, 0, 'fed') for a, b in ((-.05, w), (r.L - w, r.L + .05))]
def _faixa(D, r, v0, v1, o, cor=GRAN, sobra=0.): caixa(D, r, -sobra, r.L + sobra, v0, v1, 0, o, cor, 0, 'fcbed')
def _pinaculo(D, p, y, h, cor=GRAN):
    r = Ref(p - np.array([.2, 0]), p + np.array([.2, 0]), y); caixa(D, r, 0, .4, 0, h * .3, -.2, .2, cor, 0, 'fctbed'); t = (p[0], y + h, p[1])
    for a, b in (((-.17, -.17), (.17, -.17)), ((.17, -.17), (.17, .17)), ((.17, .17), (-.17, .17)), ((-.17, .17), (-.17, -.17))): face(D, [(p[0] + a[0], y + h * .3, p[1] + a[1]), (p[0] + b[0], y + h * .3, p[1] + b[1]), t, t], (a[0] + b[0], .1, a[1] + b[1]), (*cor, 0))
def _ar(D, r, u, v): caixa(D, r, u, u + .85, v, v + .6, .05, .38, (.80, .80, .78), .1, 'fctbed'); caixa(D, r, u + .1, u + .55, v + .08, v + .52, .38, .385, (.22, .22, .23), .1, 'f')
def _banco(m, p, t, cor=GRAN, L=1.8):
    """Banco de pedra: assento e dois pes."""
    t = np.asarray(t, float) / np.hypot(*t); y = _y(m, p); r = Ref(p - t * L / 2, p + t * L / 2, y); D = m.chunks[m.cid(*p)]['mobil']; caixa(D, r, 0, L, .36, .48, -.24, .24, cor, 0, 'fctbed'); [caixa(D, r, u, u + .28, -.2, .36, -.2, .2, tuple(c * .9 for c in cor), 0, 'fted') for u in (.18, L - .46)]
def _papeleira(m, p, cor=VERDE): y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']; tubo(D, *p, y - .1, y + 1.1, .03, INOX, .5, 5); tubo(D, *p, y + .45, y + .95, .2, cor, .2, 8)
def _candeeiro(m, p, h=3.6, cor=(.70, .52, .10)):
    """Candeeiro de adro: poste e lanterna."""
    y = _y(m, p); D = m.chunks[m.cid(*p)]['detalhe']; tubo(D, *p, y - .2, y + .5, .1, cor, .2, 8); tubo(D, *p, y + .5, y + h, .05, cor, .2, 6); tubo(D, *p, y + h, y + h + .42, .17, (.90, .88, .78), .9, 6); tubo(D, *p, y + h + .42, y + h + .5, .22, cor, .2, 6); _tampa(m, D, [(p[0] + .22 * math.cos(a), p[1] + .22 * math.sin(a)) for a in np.arange(6) * math.pi / 3], y + h + .5, cor)
def _pilarete(m, p, h=.75, cor=GRAN, e=.16): y = _y(m, p); r = Ref(p - np.array([e, 0]), p + np.array([e, 0]), y); caixa(m.chunks[m.cid(*p)]['mobil'], r, 0, 2 * e, -.3, h, -e, e, cor, 0, 'fcted')
def _tecto_plano(m, B, g, y0, y1, cor, topo=None): m.wall_ring(B, 'beiral', _anel(g), y0, y1, cor, .1, y0); _tampa(m, B['detalhe'], _anel(g), y1, topo or cor); _tampa(m, B['detalhe'], _anel(g), y0, tuple(c * .85 for c in cor), True)
def _estrado(m, g, y, cor): m.wall_ring(m.chunks[m.cid(*g.centroid.coords[0])], 'muro_reboco', _anel(g), y - 1.6, y, cor, .1, y - 1); m.bairros._plano(m, {'cobertura': m.chunks[m.cid(*g.centroid.coords[0])]['muro_reboco']}, g, y, cor)
def _carro_gnr(m, p, d): m.props.append(dict(t='carro', x=round(float(p[0]), 2), y=round(_y(m, p) + .05, 2), z=round(float(p[1]), 2), r=round(math.atan2(d[0], d[1]), 3), mod=0, gnr=1))
def _refs(g, y): c = _anel(g); return [Ref(c[i], c[(i + 1) % len(c)], y) for i in range(len(c))]
def _paralela(m, nome, p, q, o):
    """Pontos de uma rua, entre p e q, a distancia o da berma, do lado desses pontos."""
    r = min((r for r in m.roads if r.name == nome), key=lambda r: r.g.distance(LineString([p, q]))); a, b = sorted((r.g.project(Point(p)), r.g.project(Point(q)))); k = []
    for s in np.linspace(a, b, max(2, round((b - a) / 3) + 1)): c = np.array(r.g.interpolate(s).coords[0]); f = np.array(r.g.interpolate(min(s + .5, r.g.length)).coords[0]) - np.array(r.g.interpolate(max(s - .5, 0)).coords[0]); f /= np.hypot(*f); n = np.array([-f[1], f[0]]); n = n if n @ (p - c) > 0 else -n; k.append(c + n * (r.w / 2 + o))
    k = np.array(k); return k if math.dist(k[0], p) < math.dist(k[0], q) else k[::-1]
def _seguro(m, p, folga=.6): return not ruas.alarga(m, folga).contains(Point(p))

# ---------------------------------------------------------------- edificios
def casa(m, g, qual): c = CASAS[qual].centroid; {'cs_gnr': _gnr, 'cs_ana': _ana, 'cs_dores': _dores, 'cs_mort': _mortuaria, 'cs_matriz': _matriz}[qual](m, m.chunks[m.cid(c.x, c.y)])
def _gnr(m, B):
    D = B['detalhe']; hi, lo = _alto(m, GNR); y = hi + .15; HA, HB = 6.1, 3.15; norte = np.array([-.31, -.95])
    for g, h in ((GNR_A, HA), (GNR_B, HB)): m.wall_ring(B, 'muro_reboco', _anel(g), lo - 1, y + h, BR, .1, y); m.hip(B, g, y + h, .40, .55, np.array(TELHA), .3)
    A, Z = _refs(GNR_A, y), _refs(GNR_B, y); f, b = _frente(A, norte), _frente(Z, norte); e, w = _frente(A, (.95, -.31)), _frente(Z, (-.95, .31)); ta, tb = _frente(A, -norte), _frente(Z, -norte)       # nas duas frentes u conta de nascente para poente
    for r in (f, b, e, w, ta, tb): _faixa(D, r, -1.5, .45, .03, (.60, .60, .58))
    _faixa(D, f, 2.95, 3.1, .04, BR2); L = f.L; x = [L * .16 - .55, L * .5 - .55, L * .84 - .55]
    for u in (x[0], x[2]): _janela(D, f, u, 3.95, 1.15, 1.3); _janela(D, f, u, 1., 1.15, 1.2, grade=True)
    for v, h in ((3.12, 2.15), (.05, 2.15)): _moldura(D, f, x[1], v, 1.1, h); caixa(D, f, x[1], x[1] + 1.1, v, v + h, .05, .08, BR, .1, 'fced'); caixa(D, f, x[1] + .14, x[1] + .96, v + .25, v + h - .15, .08, .085, VIDRO, .9, 'f')
    u0, u1 = x[1] - 1.1, x[1] + 2.2; _varanda(D, f, u0, u1, 3.08, (.72, .72, .70), 1.15, False, True)       # varanda da porta de cima
    M = B['mobil']; n = 17; p = .27       # escada exterior encostada a frente, a subir de nascente para a varanda
    for i in range(n): uu = u0 - (n - i) * p; uu > -1.5 and caixa(M, f, uu, uu + p + .02, 3.08 * i / n - .05, 3.08 * (i + 1) / n, .06, 1.05, CIM, .1, 'ftcbed'); uu > -1.5 and i % 2 == 0 and caixa(D, f, uu + .1, uu + .13, 3.08 * i / n, 3.08 * i / n + 1.05, 1.0, 1.03, (.35, .36, .37), .3, 'fted')
    a, z = (u0 - n * p, .9), (u0, 3.98); a = a if a[0] > -1.5 else (-1.5, 3.98 - 3.08 * (u0 + 1.5) / (n * p)); [face(D, [f.p(a[0], a[1], 1.01), f.p(z[0], z[1], 1.01), f.p(z[0], z[1] + .05, 1.01), f.p(a[0], a[1] + .05, 1.01)], f.d3(0, 0, s), (.35, .36, .37, .3)) for s in (1, -1)]
    L = b.L; _janela(D, b, L * .26, 1.0, 1.15, 1.2); [_janela(D, b, L * .56 + k * 1.28, 1.0, 1.1, 1.2) for k in range(3)]; [_ar(D, b, u, 2.3) for u in (.25, L * .26 + 1.5, L * .56 - 1.1, L * .56 + 4.1) if u < L - 1]
    [_janela(D, e, u, v, 1.05, 1.2) for u in (e.L * .2, e.L * .62) for v in (1., 3.95)]; [_janela(D, w, u, 1., 1.05, 1.2) for u in (w.L * .25, w.L * .65)]
    [_janela(D, ta, u, v, 1.1, 1.2, estore=.4 * k) for k, u in enumerate((1.4, 5.2, 9.)) for v in (1., 3.95) if u < ta.L - 1.3]; [_janela(D, tb, u, 1., 1.1, 1.2) for u in (1.6, 6.4)]; _moldura(D, tb, 4., 0, 1., 2.1); caixa(D, tb, 4., 5., 0, 2.1, .05, .08, BR2, .1, 'f')
    for r, u, t, h in ((f, f.L * .82, -7.6, HA + 2.3), (b, b.L * .42, -5.4, HB + 2.9)): q = r.p(u, 0, t); k = Ref((q[0] - .35, q[2]), (q[0] + .35, q[2]), y); caixa(D, k, 0, .7, h - 1.9, h, -.3, .3, BR2, .1, 'fted'); caixa(D, k, -.08, .78, h, h + .12, -.38, .38, TELHA, 0)
    q = b.p(b.L * .2, 0, -2.2); tubo(D, q[0], q[2], y + HB + .4, y + HB + 4.2, .03, INOX, .5, 5); q = f.p(.12, 0, .1); tubo(D, q[0], q[2], y, y + HA - .3, .05, BR2, .2, 6)
def _santo(D, r, c, v): _arco(D, r, c, v, .7, 1.3, GRAN, .05, 0); _arco(D, r, c, v + .08, .52, 1.12, (.30, .42, .52), .06, .2); caixa(D, r, c - .09, c + .09, v + .15, v + .85, .06, .12, (.86, .84, .80), .2, 'fced')
def _ana(m, B):
    """Capela moderna: corpo de pontas redondas, alto a poente e baixo a nascente, com frestas espalhadas."""
    D = B['detalhe']; hi, lo = _alto(m, ANA); y = hi + .08; d = np.array([-.985, -.17]); c = _anel(ANA_N); s = c @ d; s0, s1 = s.min(), s.max(); RB = (.90, .89, .86); H = lambda p: 3.1 + 5.3 * ((np.asarray(p) @ d - s0) / (s1 - s0))
    for a, b in zip(c, np.roll(c, -1, 0)): parede(B, a, b, lo - 1, y + H(a), y + H(b), RB, Ref(a, b, 0).n)
    g = ANA_N.buffer(.14); v, t = m.tri2d(shapely.geometry.polygon.orient(g, -1)); B['cobertura'].add(np.c_[v[:, 0], [y + H(p) + .06 for p in v], v[:, 1]], (-d[0] * .3, .95, -d[1] * .3), v, 0, (.10, .10, .11, .3), m.up(v, t)); q = _anel(g)
    for a, b in zip(q, np.roll(q, -1, 0)): n = Ref(a, b, 0).n; face(D, [(a[0], y + H(a) - .12, a[1]), (b[0], y + H(b) - .12, b[1]), (b[0], y + H(b) + .07, b[1]), (a[0], y + H(a) + .07, a[1])], (n[0], 0, n[1]), (.10, .10, .11, .4))
    R = [r for r in _refs(ANA_N, y) if r.L > 5]; sul = max(R, key=lambda r: r.n[1]); nor = min(R, key=lambda r: r.n[1])
    for r, sem in ((sul, 5), (nor, 9)):       # frestas ao alto, sem regra aparente
        rng = np.random.default_rng(sem); feitas = []
        for _ in range(60):
            u = rng.uniform(.6, r.L - .8); v = rng.uniform(1.2, 6.2); top = H((r.a + r.t * u)) - .5
            if v + .75 < top and len(feitas) < 11 and all(abs(u - p) > .75 or abs(v - k) > 1.1 for p, k in feitas) and not (r is sul and v < 2.9 and abs(u - r.L * .5) < 1.5): feitas.append((u, v)); caixa(D, r, u - .03, u + .21, v - .03, v + .73, 0, .012, (.62, .61, .58), 0, 'f'); caixa(D, r, u, u + .18, v, v + .7, .012, .016, (.10, .13, .17), .9, 'f')
    u = sul.L * .5; caixa(D, sul, u - .95, u + .95, 0, 2.5, 0, .05, (.10, .10, .11), .3, 'fced'); [caixa(D, sul, x - .02, x + .02, .06, 2.44, .05, .08, (.24, .24, .25), .4, 'fed') for x in np.linspace(u - .9, u + .9, 9)]; [caixa(D, sul, u - .9, u + .9, v, v + .04, .05, .08, (.24, .24, .25), .4, 'fcb') for v in np.arange(.3, 2.5, .3)]; [caixa(B['mobil'], sul, u - 1.3 - .15 * k, u + 1.3 + .15 * k, -1.8, -.17 * k, 0, 1.0 + .3 * k, (.12, .12, .13), .1, 'fced') for k in range(4)]
    cc = _anel(ANA_C.difference(ANA_N.buffer(-.1))) if ANA_C.difference(ANA_N).geom_type == 'Polygon' else _anel(ANA_C); m.wall_ring(B, 'muro_reboco', cc, lo - 1, y + 2.7, (.62, .61, .58), .1, y); _tampa(m, D, cc, y + 2.7, (.50, .49, .47)); k = max(_refs(Polygon(cc), y), key=lambda r: r.n @ np.array([.9, -.4]) * r.L); caixa(D, k, k.L * .3, k.L * .3 + 1.2, 0, 2.2, 0, .03, (.07, .07, .08), .1, 'f')
    p = c[int(np.argmax(s))] - d * 1.4; _cruz(D, p, y + H(p) + .05, 1.5, (.14, .14, .15), .04, Ref(p - np.array([.17, -.98]) * .5, p + np.array([.17, -.98]) * .5, y + H(p) + .05))
def _dores(m, B):
    """Capela pequena, mais alta a frente: laje branca grossa a subir para a entrada, telha por cima, alpendre em bico com pilares inclinados."""
    D = B['detalhe']; M = B['mobil']; lo = _alto(m, DORES)[1]; y = _alto(m, DORES.buffer(1.2))[0] + .1; R = _refs(DORES, y); f = _frente(R, (.63, -.77)); t = _frente(R, (-.63, .77)); W = f.L; c = W / 2; P = _refs(DORES, y); prof = next(r.L for r in P if abs(r.n @ f.n) < .4); HF, HT, BI = 3.7, 2.7, .62       # altura a frente, atras e do bico
    F = lambda u, v, o: f.p(u, v, o); alt = lambda o: HF + (HT - HF) * min(1, max(-.07, -o / prof))
    for r in R:
        if abs(r.n @ f.n) > .4: h = HF if r is f else HT; parede(B, r.a, r.a + r.t * r.L, lo - 1, y + h, y + h, BR, r.n); face(D, [r.p(0, h, 0), r.p(r.L, h, 0), r.p(r.L / 2, h + BI, 0), r.p(r.L / 2, h + BI, 0)], r.d3(0, 0, 1), (*BR, .1))
        else: k = r.t @ f.n > 0; parede(B, r.a, r.a + r.t * r.L, lo - 1, y + (HT if k else HF), y + (HF if k else HT), BR, r.n)
    oF, oT, E, e = .55, -prof - .3, .34, .35       # laje: sai .55 a frente, .3 atras e .35 de cada lado
    for s in (-1, 1):
        b = c + s * (c + e); q = lambda u, v, o: F(u, alt(o) + v, o); face(D, [q(b, E - .06, oF), q(b, E - .06, oT), q(c, BI + E, oT), q(c, BI + E, oF)], f.d3(s * .25, .95, 0), (*TELHA, .1)); face(D, [q(b, -.08, oF), q(b, -.08, oT), q(c, BI, oT), q(c, BI, oF)], f.d3(-s * .2, -.95, 0), (*BR2, .1)); face(D, [q(b, -.08, oF), q(b, -.08, oT), q(b, E, oT), q(b, E, oF)], f.d3(s, 0, 0), (*BR, .1))
        for o, z in ((oF, 1), (oT, -1)): face(D, [q(b, -.08, o), q(c, BI, o), q(c, BI + E + .05, o), q(b, E, o)], f.d3(0, 0, z), (*BR, .1))
        k, Hc = 1.45, 3.25; a0, b0, d0, e0 = (c + s * (k + .3), 2.2), (c, Hc), (c, Hc + .16), (c + s * (k + .3), 2.36)       # alpendre
        face(D, [F(*v, 1.7) for v in (a0, b0, d0, e0)], f.d3(0, 0, 1), (*BR, .1)); face(D, [F(*e0, 0), F(*d0, 0), F(*d0, 1.7), F(*e0, 1.7)], f.d3(s * .6, .8, 0), (*TELHA, .1)); face(D, [F(*a0, 0), F(*b0, 0), F(*b0, 1.7), F(*a0, 1.7)], f.d3(-s * .6, -.8, 0), (*BR2, .1)); face(D, [F(*a0, 0), F(*a0, 1.7), F(*e0, 1.7), F(*e0, 0)], f.d3(s, 0, 0), (*BR, .1))
        for g in (1, -1): face(M, [F(c + s * (k + .02), 0, .62), F(c + s * (k + .02), 0, 1.02), F(c + s * (k + .02), 2.5, 1.62), F(c + s * (k + .02), 2.5, 1.1)], f.d3(g, 0, 0), (*BR, .1))       # pilar largo, inclinado para a frente
        for o0, o1, z in ((1.02, 1.62, 1), (.62, 1.1, -1)): face(M, [F(c + s * (k - .1), 0, o0), F(c + s * (k + .12), 0, o0), F(c + s * (k + .12), 2.5, o1), F(c + s * (k - .1), 2.5, o1)], f.d3(0, 0, z), (*BR, .1))
        for u, z in ((c + s * (k - .1), -s), (c + s * (k + .12), s)): face(M, [F(u, 0, .62), F(u, 0, 1.02), F(u, 2.5, 1.62), F(u, 2.5, 1.1)], f.d3(z, 0, 0), (*BR, .1))
    _arco(D, f, c, 0, 1.5, 2.45, GRAN, .03, 0); _arco(D, f, c, 0, 1.24, 2.3, MAD, .05); [caixa(D, f, x - .01, x + .01, .05, 1.7, .05, .06, (.09, .04, .02), 0, 'f') for x in np.linspace(c - .5, c + .5, 6)]
    for r in R:
        _faixa(D, r, 0, .12, .03, CIM)
        if abs(r.n @ f.n) < .4: [(_arco(D, r, u, .95, .44, 1.6, MAD, .02, 0), _arco(D, r, u, 1., .34, 1.5, VIDRO, .03, .9)) for u in (r.L * .3, r.L * .68)]
    q = F(c, HF + BI + E, .2); p = np.array([q[0], q[2]]); _cruz(D, p, q[1], 1.05, PRETO, .03, Ref(p - f.t * .5, p + f.t * .5, q[1]))
def _mortuaria(m, B):
    D = B['detalhe']; hi, lo = _alto(m, MORT); y = min(hi, _y(m, X((342.2, 152.2))[0]) + .05) + .1; m.wall_ring(B, 'muro_reboco', _anel(MORT), lo - 1, y + 3.4, BR, .1, y); m.hip(B, MORT, y + 3.4, .34, .55, np.array(TELHA), .3); R = _refs(MORT, y)
    for r in R: _faixa(D, r, -2.5, .55, .05); _faixa(D, r, 3.15, 3.4, .1, BR2)
    f = _frente([r for r in R if r.L > 8], (-.53, -.85)); L = f.L; e = f.t[0] > 0; U = lambda x, w=0: x if e else L - x - w       # x a contar da ponta poente
    for x in (4.2, 5.5, 6.8): _moldura(D, f, U(x, .5), .9, .5, 2., .1); caixa(D, f, U(x, .5), U(x, .5) + .5, .9, 2.9, .05, .055, VIDRO, .9, 'f')
    x = 1.5; _moldura(D, f, U(x, 1.8), 0, 1.8, 2.5, .15); caixa(D, f, U(x, 1.8), U(x, 1.8) + 1.8, 0, 2.5, .05, .06, VIDRO, .9, 'f'); [caixa(D, f, U(x, 1.8) + u, U(x, 1.8) + u + .06, 0, 2.5, .06, .1, PRETO, .3, 'fed') for u in (0, .57, 1.17, 1.74)]; [caixa(D, f, U(x, 1.8), U(x, 1.8) + 1.8, v, v + .05, .06, .1, PRETO, .3, 'fcb') for v in (0, .9, 2.05, 2.45)]
    for x, h in ((-1.1, 4.3), (.1, 3.7)): caixa(B['mobil'], f, U(x, .8), U(x, .8) + .8, -1, h, .25, .5, (.50, .48, .44), 0, 'fcted')       # as duas lajes de granito ao alto
    for r in R:
        if r is not f and r.L > 5: [_janela(D, r, u, 1.3, .9, 1.1) for u in np.arange(1.4, r.L - 1.5, 3.)]
    q = f.p(L / 2, y * 0 + 3.4, -.3); _cruz(D, np.array([q[0], q[2]]), y + 3.55, 1., GRAN, .06, Ref(np.array([q[0], q[2]]) - f.t * .5, np.array([q[0], q[2]]) + f.t * .5, y + 3.55))
def _bico(D, r, h, inc, o, cor, u0=0., u1=None, esp=.22, sobra=.1):
    """Cornija de granito nas duas inclinacoes da empena."""
    u1 = r.L if u1 is None else u1; M = (u0 + u1) / 2; t = h + (M - u0) * inc
    for a in (u0 - sobra, u1 + sobra): b = h - sobra * inc; q = [(a, b), (M, t), (M, t + esp), (a, b + esp)]; face(D, [r.p(*p, o) for p in q], r.d3(0, 0, 1), (*cor, 0)); face(D, [r.p(*q[3], -.25), r.p(*q[2], -.25), r.p(*q[2], o), r.p(*q[3], o)], r.d3(0, 1, 0), (*cor, 0)); face(D, [r.p(*q[0], 0), r.p(*q[1], 0), r.p(*q[1], o), r.p(*q[0], o)], r.d3(0, -1, 0), (*cor, 0))
def _matriz(m, B):
    """Igreja matriz: nave com empena, torre sineira do lado sul, transepto, capela-mor e anexos."""
    D = B['detalhe']; hi, lo = _alto(m, MATRIZ); y = hi + .15; W = -_e; HN, HT, HC, INC = 8.2, 6.9, 7.2, .52
    def corpo(g, h): return _empena(m, B, g, y, lo - 1, h, BR, TELHA, INC, .12)
    R = corpo(NAVE, HN); f = _frente(R, W); e = f.t @ _s > 0; U = lambda x, w=0: x if e else f.L - x - w       # x da esquina norte para a torre
    LF = 11.7; c = U(LF / 2); fim = sorted((U(0), U(LF)))
    for x in (0, LF - .55): caixa(D, f, U(x, .55), U(x, .55) + .55, 0, HN, 0, .07, GRAN, 0, 'fed')
    _faixa(D, f, 0, .6, .09); caixa(D, f, fim[0], fim[1], HN - .3, HN, 0, .12, GRAN, 0, 'fcb'); _bico(D, f, HN, INC, .14, GRAN)
    # porta de granito com frontao, janela quadrada por cima e cruz na empena
    caixa(D, f, c - 1.35, c + 1.35, 0, 3.6, 0, .12, GRAN, 0, 'fced'); caixa(D, f, c - .95, c + .95, 0, 3.05, .12, .14, MAD, .1, 'f'); caixa(D, f, c - .015, c + .015, 0, 3.05, .14, .15, (.08, .04, .02), 0, 'f'); [caixa(D, f, c + s * .48 - .3, c + s * .48 + .3, v, v + .75, .14, .155, (.25, .12, .05), .1, 'f') for s in (-1, 1) for v in (.25, 1.2, 2.15)]
    caixa(D, f, c - 1.6, c + 1.6, 3.6, 3.85, 0, .28, GRAN, 0, 'fcbed'); face(D, [f.p(c - 1.6, 3.85, .2), f.p(c + 1.6, 3.85, .2), f.p(c, 4.7, .2), f.p(c, 4.7, .2)], f.d3(0, 0, 1), (*GRAN, 0)); _janela(D, f, c - .8, 5.4, 1.6, 1.6, n=3)
    p = np.array(f.p(f.L / 2, 0, -.15))[[0, 2]]; _cruz(D, p, y + HN + f.L / 2 * INC + .15, 1.7, GRAN, .11, Ref(p - f.t * .5, p + f.t * .5, y + HN + f.L / 2 * INC + .15)); q = np.array(f.p(U(.3), 0, -.2))[[0, 2]]; _pinaculo(D, q, y + HN + .1, 1.7)
    # torre
    TT = 14.2; m.wall_ring(B, 'muro_reboco', _anel(TORRE), lo - 1, y + TT, BR, .1, y); T = _refs(TORRE, y)
    for r in T:
        _cunhais(D, r, TT, w=.5); _faixa(D, r, 0, .6, .09); _faixa(D, r, HN + .4, HN + .75, .16, sobra=.16); _faixa(D, r, TT - .4, TT, .22, sobra=.22); M = r.L / 2
        _arco(D, r, M, HN + 1.6, 1.75, 3.3, GRAN, .04, 0); _arco(D, r, M, HN + 1.75, 1.3, 2.95, (.06, .06, .07), .05); caixa(D, r, M - .06, M + .06, HN + 3.6, HN + 4.3, .05, .1, PRETO, .2, 'fed'); [caixa(D, r, M - a, M + a, HN + v0, HN + v1, .05, .2, (.36, .27, .12), .5, 'fcbed') for a, v0, v1 in ((.45, 2.45, 2.65), (.36, 2.65, 3.1), (.24, 3.1, 3.6))]; r.n @ W > -.5 and caixa(D, r, M - .3, M + .3, 5.6, 6.7, .02, .03, VIDRO, .9, 'f')
    ct = np.array(TORRE.centroid.coords[0]); k = _anel(TORRE.buffer(.05, join_style=2)); tp = y + TT + 3.6
    for a, b in zip(k, np.roll(k, -1, 0)): n = Ref(a, b, 0).n; w = (a - ct) * .86 + ct, (b - ct) * .86 + ct; face(D, [(w[0][0], y + TT, w[0][1]), (w[1][0], y + TT, w[1][1]), (ct[0], tp, ct[1]), (ct[0], tp, ct[1])], (n[0], .7, n[1]), (.84, .84, .82, .1)); _pinaculo(D, (a - ct) * .93 + ct, y + TT, 1.9)
    _tampa(m, D, k, y + TT + .01, GRAN); _cruz(D, ct, tp - .1, 1.3, PRETO, .04, Ref(ct - _s * .5, ct + _s * .5, tp - .1))
    # corpos de tras
    for g, h in ((CRUZEIRO_, HT), (CAPELA_M, HC)):
        for r in corpo(g, h): _cunhais(D, r, h); _faixa(D, r, 0, .55, .08); r.L > 5 and [_janela(D, r, u, 3.2, 1., 1.7, grade=True) for u in ((r.L / 2 - .5,) if r.L < 9 else (2.2, r.L - 3.2))]
    a_ = ANEXO; m.wall_ring(B, 'muro_reboco', _anel(a_), lo - 1, y + 3.4, BR, .1, y); _tampa(m, D, _anel(a_.buffer(.15, join_style=2)), y + 3.42, TELHA)
    for r in R:
        if abs(r.n @ W) < .4:
            _faixa(D, r, 0, .55, .08); _faixa(D, r, HN - .3, HN, .1); nt = r.n @ -_s > 0; V = lambda x, w=0: x if r.t @ _e > 0 else r.L - x - w       # x a contar da frente
            [_janela(D, r, V(x, 1.1), 4.4, 1.1, 1.9) for x in ((5., 10.5, 16.) if nt else (13., 17.5))]
            x = 13.6 if nt else 15.; _moldura(D, r, V(x, 1.3), 0, 1.3, 2.7, .25, GRAN, .08); caixa(D, r, V(x, 1.3), V(x, 1.3) + 1.3, 0, 2.7, .08, .1, MAD, .1, 'f')
def piedade(m, B, g):
    """Capela da Senhora da Piedade: oito lados, galeria aberta em granito a volta, dois andares de telhado azul-esverdeado e pinaculos."""
    D, M = B['detalhe'], B['mobil']; c0 = X((433.6, -502.2))[0]; ZC = (.24, .36, .37); BC = (.93, .93, .91); oct_ = lambda R: Polygon([c0 + R * np.array([math.cos(a), math.sin(a)]) for a in np.arange(8) * math.pi / 4 + math.pi / 8 + .10]); RG, RN = 8.5, 5.4; H1, H2 = 4.1, 8.4
    base = oct_(RG + 1.5); ys = [_y(m, p) for p in _anel(base)]; y = max(ys) + .45; lo = min(ys) - 1; po = P_((431.9, -492.7), (425.2, -496.7), (426.8, -500.7), (435.3, -496.8)).union(oct_(RG))
    for k in range(3): q = oct_(RG + 1.5 - .45 * k); e = y - .3 + .15 * k; m.wall_ring(B, 'muro_reboco', _anel(q), lo, e, GRAN, .1, y); m.bairros._plano(m, {'cobertura': B['muro_reboco']}, q, e, tuple(v * (1. + .05 * k) for v in GRAN))       # degraus largos
    N, G = _anel(oct_(RN)), _anel(oct_(RG)); m.wall_ring(B, 'muro_reboco', N, lo, y + H2, BC, .1, y); sw = np.array([-.55, .83])
    porta = max(_refs(oct_(RN), y), key=lambda r: r.n @ sw)
    for r in _refs(oct_(RN), y):
        _cunhais(D, r, H2, w=.32); _faixa(D, r, 0, .5, .06); _faixa(D, r, H2 - .45, H2, .3, sobra=.12); _arco(D, r, r.L / 2, H1 + 1.7, 1.1, 1.9, GRAN, .04, 0); _arco(D, r, r.L / 2, H1 + 1.82, .84, 1.66, VIDRO, .05, .9)
        if r.a is not porta.a and math.dist(r.a, porta.a) > .1: _arco(D, r, r.L / 2, 1., 1.0, 2.2, GRAN, .04, 0); _arco(D, r, r.L / 2, 1.1, .76, 1.96, VIDRO, .05, .9)
    u = porta.L / 2; _arco(D, porta, u, 0, 2., 3.2, GRAN, .06, 0); _arco(D, porta, u, 0, 1.56, 2.95, MAD, .08); caixa(D, porta, u - .01, u + .01, 0, 2.8, .08, .1, (.08, .04, .02), 0, 'f')
    for r in _refs(oct_(RG), y):       # galeria: pilares, arquitrave e guarda baixa, aberta na frente
        n = 3
        for i in range(n): p = r.L * i / n; caixa(M, r, p - .2, p + .2, -.2, 3.55, -.42, -.02, GRAN, 0, 'fted'); caixa(D, r, p - .27, p + .27, 3.3, 3.55, -.49, .05, GRAN2, 0, 'fctbed'); caixa(D, r, p - .27, p + .27, 0, .25, -.49, .05, GRAN2, 0, 'fcted')
        caixa(D, r, -.1, r.L + .1, 3.55, 4.0, -.5, .06, GRAN, 0, 'fctb'); caixa(D, r, -.2, r.L + .2, 4.0, 4.2, -.3, .3, GRAN, 0, 'fcb')
    def saia(P, h0, Q, h1):
        for i in range(8): a, b, d, e = P[i], P[(i + 1) % 8], Q[(i + 1) % 8], Q[i]; n = Ref(a, b, 0).n; face(D, [(a[0], y + h0, a[1]), (b[0], y + h0, b[1]), (d[0], y + h1, d[1]), (e[0], y + h1, e[1])], (n[0] * .4, .9, n[1] * .4), (*ZC, .1))
    saia(_anel(oct_(RG + .3)), 4.2, N, 5.5); v, t = m.tri2d(shapely.geometry.polygon.orient(oct_(RG - .4), -1)); [face(D, [(z[0], y + 3.56, z[1]) for z in (v[a[0]], v[a[1]], v[a[2]], v[a[2]])], (0, -1, 0), (.78, .76, .72, .1)) for a in t.reshape(-1, 3)]
    K = _anel(oct_(RN + .3)); saia(K, H2, _anel(oct_(1.1)), H2 + 2.5); L_ = _anel(oct_(1.1)); saia(L_, H2 + 2.5, _anel(oct_(.12)), H2 + 3.2); [_pinaculo(D, (p - c0) * .97 + c0, y + H2, 1.6) for p in K]; _pinaculo(D, c0, y + H2 + 3.1, 1.5); _cruz(D, c0, y + H2 + 4.4, 1.1, GRAN, .05)
    # alpendre da frente, para sudoeste
    f = Ref(porta.a + porta.n * (RG - RN + .1), porta.a + porta.t * porta.L + porta.n * (RG - RN + .1), y); A, Z = f.L / 2 - 2.4, f.L / 2 + 2.4
    for u in (A, Z): caixa(M, f, u - .24, u + .24, -.6, 3.9, 2.4, 2.88, GRAN, 0, 'fted'); caixa(D, f, u - .2, u + .2, 3.55, 4.0, -.3, 2.8, GRAN, 0, 'fctbed')
    caixa(D, f, A - .4, Z + .4, 3.9, 4.3, 2.3, 3.0, GRAN, 0, 'fctbed'); h = 1.5; C_ = f.L / 2; face(D, [f.p(A - .4, 4.3, 2.95), f.p(Z + .4, 4.3, 2.95), f.p(C_, 4.3 + h, 2.95), f.p(C_, 4.3 + h, 2.95)], f.d3(0, 0, 1), (*BC, .1)); [face(D, [f.p(u, 4.25, 3.1), f.p(C_, 4.35 + h, 3.1), f.p(C_, 4.35 + h, -1.8), f.p(u, 4.25, -1.8)], f.d3(s, 1, 0), (*ZC, .1)) for u, s in ((A - .6, -1), (Z + .6, 1))]; _bico(D, f, 4.3, h / (Z - A + .8) * 2, 3.05, GRAN, A - .4, Z + .4, .16); [caixa(M, f, A - .3 - .35 * k, Z + .3 + .35 * k, -1.2, -.02 - .15 * k, 0, 3.1 + .4 * k, tuple(q * (1 - .04 * k) for q in GRAN), 0, 'fced') for k in range(3)]
    p = np.array(f.p(C_, 0, 2.9))[[0, 2]]; _cruz(D, p, y + 4.35 + h, .9, GRAN, .06, Ref(p - f.t * .5, p + f.t * .5, y + 4.35 + h))

# ---------------------------------------------------------------- a volta
def exteriores(m, CHAO):
    for k, f in (('cs_gnr', _ext_gnr), ('cs_ana', _ext_ana), ('cs_dores', _ext_dores), ('cs_mort', _ext_mort), ('cs_matriz', _ext_matriz)):
        if tem(m, k): f(m, CHAO); m.OCUPADO.append(LOTES[k])
    if dentro(m, P_((404, -517), (451, -517), (451, -470))): _ext_piedade(m)
def _grade_verde(m, pts, h=1.25, base=.28):
    from escolas_canedo import _gradil
    _gradil(m, pts, base, h, VERDE, CIM)
def _ext_gnr(m, CHAO):
    F = _paralela(m, 'Rua Principal', X((436.5, -225))[0], X((468.4, -236))[0], 1.75); L = LineString(F); T = (F[-1] - F[0]) / math.dist(F[0], F[-1]); N = np.array([-T[1], T[0]]); N = N if N @ (np.array(GNR.centroid.coords[0]) - F[0]) > 0 else -N; s = L.length
    pt = lambda u, o=0.: np.array(L.interpolate(u).coords[0]) + N * o; corte = lambda a, b: np.array([pt(u) for u in np.linspace(a, b, max(2, round((b - a) / 3) + 1))])
    # vedacao verde em cima do murete, com o portao de correr aberto do lado nascente
    g0, g1 = s - 6.2, s - 1.2; _grade_verde(m, corte(.2, g0 - .2)); D = m.chunks[m.cid(*pt(g0))]
    for u in (g0, g1): q = pt(u); r = Ref(q - T * .2, q + T * .2, _y(m, q)); caixa(D['mobil'], r, 0, .4, -.5, 1.75, -.2, .2, BR, .1, 'fcted'); caixa(D['detalhe'], r, -.05, .45, 1.75, 1.83, -.25, .25, CIM, 0)
    a, b = pt(g0 - 4.6, .45), pt(g0 - .3, .45); r = Ref(a, b, max(_y(m, a), _y(m, b))); [caixa(D['detalhe'], r, u, u + .035, .08, 1.5, -.018, .018, VERDE, .3, 'fted') for u in np.arange(0, r.L, .16)]; [caixa(D['detalhe'], r, 0, r.L, v, v + .06, -.03, .03, VERDE, .3, 'ftcb') for v in (.08, 1.44)]
    # letreiro verde num poste, bandeira e marco antigo da estrada
    q = pt(s * .62, .9); _haste(m, q, 3.9, INOX, .05); y = _y(m, q); E = m.chunks[m.cid(*q)]['detalhe']
    r = Ref(q - N * 1.25, q + N * 1.25, y); k = r.n; caixa(E, r, 0, 2.5, 2.85, 3.85, -.09, .09, (.02, .22, .10), .3, 'fctbed'); [(_placa(m, *(np.array([q[0], 0, q[1]]) + np.array([k[0] * z * .1, y + v, k[1] * z * .1])), k * z, 2.3, h, tx, (.02, .22, .10))) for z in (1, -1) for v, h, tx in ((3.58, .30, 'GUARDA NACIONAL'), (3.22, .30, 'REPUBLICANA'))]
    q = pt(s * .45, 1.6); y = _y(m, q); _haste(m, q, 7.5, (.80, .80, .79), .045); r = Ref(q, q + T * 1.6, y); [caixa(E, r, u0, u1, 6.2, 7.3, -.015, .015, c, .1, 'fctbed') for u0, u1, c in ((.05, .68, (.02, .24, .08)), (.68, 1.6, (.62, .03, .04)))]; [face(E, [r.p(.68 + .2 * math.cos(w), 6.75 + .2 * math.sin(w), z) for w in (a, a + .785, a + 1.571, a + 1.571)] , r.d3(0, 0, z), (.80, .62, .06, .1)) or face(E, [r.p(.68, 6.75, z), *[r.p(.68 + .2 * math.cos(w), 6.75 + .2 * math.sin(w), z) for w in (a, a + 1.571, a + 1.571)]], r.d3(0, 0, z), (.80, .62, .06, .1)) for z in (-.022, .022) for a in np.arange(4) * 1.571]
    q = pt(2.6, -.35); y = _y(m, q); r = Ref(q - T * .24, q + T * .24, y); caixa(m.chunks[m.cid(*q)]['mobil'], r, 0, .48, -.3, .72, -.17, .17, (.74, .72, .66), 0, 'fted'); caixa(E, r, .05, .43, .72, .86, -.17, .17, (.74, .72, .66), 0, 'fctbed')
    # patio da frente, entrada para tras e patio dos carros
    CHAO += [(q, k, c) for g, k, c in ((Polygon([*F, *X((460.5, -226.3), (438.1, -218.9))[[0, 1]]]).convex_hull, 85, 150), (Polygon([pt(g0), pt(g1), *X((473, -206), (464.6, -213.6), (460.9, -226.6))]), 0, 118), (P_((441.5, -206.6), (464.6, -213.8), (473.4, -206), (470.4, -198.2), (451, -193), (443, -203)), 0, 95)) for q in m.polys(_livre(m, g)) if q.area > .5]
    # telheiro dos carros
    c = np.array(ALPEN.exterior.coords)[:-1]; y = max(_y(m, p) for p in c); B = m.chunks[m.cid(*c.mean(0))]; _tecto_plano(m, B, ALPEN, y + 2.6, y + 2.78, (.74, .75, .75), (.80, .80, .79)); [tubo(B['detalhe'], *(p + (c.mean(0) - p) * .04), _y(m, p) - .3, y + 2.6, .06, (.60, .61, .61), .3, 6) for p in [*c, (c[1] + c[2]) / 2, (c[3] + c[0]) / 2]]
    t = (c[2] - c[1]) / math.dist(c[1], c[2]); n = (c[0] - c[1]) / math.dist(c[0], c[1]); [_carro_gnr(m, c[1] + t * u + n * 3., -n) for u in (3., 6., 12.)]; q = pt(g0 - 3.2, 3.0); _carro_gnr(m, q, T)
    [_candeeiro(m, p, 3.4, (.25, .26, .27)) for p in (pt(s * .25, 2.2), X((468.5, -210.5))[0])]
def _ext_ana(m, CHAO):
    XI = (.30, .30, .31); CHAO += [(q, 255, 95) for q in m.polys(_livre(m, ADRO_A)) if q.area > .4]
    for pts, h in ((((1330.8, -1078.8), (1331.6, -1069.2)), .55), (((1320.4, -1081), (1330.4, -1078.9)), .55), (((1309, -1076), (1318.6, -1080.6)), .5)):
        for l in m.lines(LineString(X(*pts)).difference(ruas.alarga(m, .3))): l.length > 1 and _muro(m, l.coords, h, XI, .35)
    for k in range(3):       # bancos em degraus, em lousa, virados a porta
        a, b = X((1329.6 - k * .55, -1077.6), (1330.2 - k * .55, -1071.4)); _seguro(m, a) and _seguro(m, b) and (lambda y: caixa(m.chunks[m.cid(*a)]['mobil'], Ref(a, b, y), 0, math.dist(a, b), -.5, .95 - .3 * k, -.28, .28, tuple(c * (1 + .1 * k) for c in XI), 0, 'fcted'))(_y(m, (a + b) / 2))
    [_banco(m, p, (1, .13), (.34, .34, .35)) for p in X((1314.5, -1066.7), (1328.6, -1068.9)) if _seguro(m, p, .4)]; p = X((1309.2, -1074.6))[0]; _seguro(m, p) and _papeleira(m, p)
def _ext_dores(m, CHAO):
    TJ, LC = (.44, .17, .12), (.80, .79, .75); f = _frente(_refs(DORES, 0), (.63, -.77)); g = DORES.buffer(1.15, join_style=2).union(Polygon([np.array(f.p(u, 0, o))[[0, 2]] for u, o in ((-.6, 0), (-.6, 2.3), (f.L + .6, 2.3), (f.L + .6, 0))])).difference(ruas.alarga(m, .2)); g = max(m.polys(g), key=lambda q: q.area)
    y = _alto(m, DORES.buffer(1.2))[0] + .1; B = m.chunks[m.cid(*DORES.centroid.coords[0])]; m.wall_ring(B, 'muro_reboco', _anel(g), y - 2, y, LC, .1, y); m.bairros._plano(m, {'cobertura': B['muro_reboco']}, g, y, TJ)       # estrado em mosaico vermelho e branco
    # faixas claras no mosaico, ao alto e ao atravessado
    A, Z = np.array(f.p(-6, 0, 3))[[0, 2]], np.array(f.p(f.L + 6, 0, 3))[[0, 2]]; faixas = [LineString([A - f.n * k, Z - f.n * k]).buffer(.09, cap_style=2) for k in np.arange(0, 14, .95)] + [LineString([A + f.t * k, A + f.t * k - f.n * 14]).buffer(.09, cap_style=2) for k in np.arange(0, 16, .95)]
    for h in faixas:
        for v in m.polys(h.intersection(g.buffer(-.1)).difference(DORES)): v.area > .03 and _tampa(m, B['detalhe'], _anel(v), y + .006, LC)
    CHAO += [(h, 0, 92) for h in m.polys(_livre(m, ADRO_D)) if h.area > .4]
    p = VELAS; r = lado(p - np.array([.6, .5]), p + np.array([.6, -.5]) * np.array([1, -1]), _y(m, p), np.array([.6, -.8])); M = B['mobil']; W = r.L       # abrigo das velas
    if _seguro(m, p, 1.): caixa(M, r, 0, W, -.4, .8, -.35, .35, BR, .1, 'fcted'); caixa(M, r, 0, W, .8, 1.75, -.35, -.25, BR, .1, 'fted'); [caixa(M, r, u, u + .1, .8, 1.75, -.35, .35, BR, .1, 'fted') for u in (0, W - .1)]; caixa(B['detalhe'], r, -.12, W + .12, 1.75, 1.87, -.45, .45, TELHA, .1, 'fctbed'); [tubo(B['detalhe'], *np.array(r.p(u, 0, .05))[[0, 2]], r.y + .8, r.y + 1.0, .03, (.70, .10, .08), .3, 6) for u in np.linspace(.3, W - .3, 4)]
    p = np.array(f.p(-1.7, 0, .6))[[0, 2]]; _seguro(m, p) and _banco(m, p, f.n, (.36, .20, .10), 1.6); p = np.array(f.p(f.L + 1.6, 0, .8))[[0, 2]]; _seguro(m, p) and _papeleira(m, p, (.20, .21, .22))
def _ext_mort(m, CHAO):
    CHAO += [(q, 85, 205) for q in m.polys(_livre(m, ADRO_M)) if q.area > .4]; [_banco(m, p, t) for p, t in zip(X((341.6, 151.7), (355.2, 156)), ((-.85, .53), (0, 1))) if _seguro(m, p, .4)]; p = X((336.8, 156.4))[0]; _seguro(m, p) and _papeleira(m, p)
    a = [p for p in X((338.4, 164.2), (346.6, 168.2), (354, 167.4))]; [_guarda(m, u, v, 1., (.22, .23, .24)) for u, v in zip(a[:-1], a[1:])]; [_seguro(m, p, .3) and _candeeiro(m, p, 3.4, (.25, .26, .27)) for p in X((337.2, 159), (353.9, 152.6))]
def _ext_matriz(m, CHAO):
    lg = LARGO_I.union(LARGO_I.buffer(5).intersection(m.RALL.intersection(LARGO_I.buffer(12)).buffer(5.5)))       # a calcada chega a berma da rua
    CHAO += [(q, k, c) for g, k, c in ((ADRO_I.difference(lg), 255, 165), (lg, 85, 145)) for q in m.polys(_livre(m, g)) if q.area > .4]
    y = _alto(m, MATRIZ)[0] + .15; B = m.chunks[m.cid(*I(0, 6))]; f = Ref(I(0, 5.85 + 2.2), I(0, 5.85 - 2.2), y); f = f if f.n @ -_e > 0 else Ref(I(0, 5.85 - 2.2), I(0, 5.85 + 2.2), y)
    [caixa(B['mobil'], f, -.38 * k, f.L + .38 * k, -1.6, -.02 - .17 * k, 0, 1.1 + .38 * k, tuple(c * (1.04 - .03 * k) for c in GRAN), 0, 'fced') for k in range(5)]       # degraus da entrada
    [_banco(m, p, t) for p, t in zip(X((30, 6), (38, 3.4), (47.2, 4), (44.5, 12.5), (27, 20)), ((.95, -.3), (.95, -.3), (-.3, .95), (-.3, .95), (.95, -.3))) if _seguro(m, p, .5)]; [_seguro(m, p, .5) and _candeeiro(m, p, 3.8, (.18, .19, .20)) for p in [*X((26, 9), (43, 17), (45, -1.5)), I(-5, 14.5), I(-5, -1.), I(18, 16.5)]]
    p = X((24.5, 13))[0]; _seguro(m, p) and _papeleira(m, p)
def _ext_piedade(m):
    c0 = X((433.6, -502.2))[0]; A = 2 * math.pi / 16
    [_pilarete(m, p, .55, GRAN, .2) for k in range(16) if _seguro(m, p := c0 + 12.6 * np.array([math.cos(k * A), math.sin(k * A)]), .1) and Polygon(X((404, -517), (451, -517), (451, -470), (404, -470))).contains(Point(p))]
    [_candeeiro(m, p) for p in X((419, -505), (425, -487.5), (440, -487), (447.5, -499), (436, -474.5)) if _seguro(m, p, .1)]; [_banco(m, p, t) for p, t in zip(X((414, -493), (421, -481), (431, -476.5), (444.5, -486)), ((.35, -.9), (.8, .5), (.9, .4), (.5, -.85)))]; [_papeleira(m, p) for p in X((417, -488), (441.5, -482))]
def relvados(m):
    o = []
    if tem(m, 'cs_mort'): o.append(P_((352.8, 154.5), (355.6, 153), (355, 166), (351, 164.6)))
    return [q for g in o for q in m.polys(_livre(m, g))]
def arvores(m):
    o = []
    if tem(m, 'cs_ana'): o += [(*X((1313.4, -1076.6))[0], 2, .5), (*X((1328.9, -1067.4))[0], 2, .45)]
    if tem(m, 'cs_mort'): o += [(*p, 2, .62) for p in X((336, 153.4), (343.4, 148.7), (354.6, 150.6))]
    if tem(m, 'cs_matriz'): o += [(*p, 2, .5) for p in X((28, 10), (35, 12.5), (41.5, 8.5), (33, 20))] + [(*I(u, -3.2), 3, .55) for u in (2, 5.5, 9, 18.5, 23)]
    if dentro(m, P_((404, -517), (451, -517), (451, -470))): o += [(*p, 2, .8 + .06 * math.sin(p[0])) for p in X((410, -494), (416.5, -484.5), (424.5, -478.5), (434.5, -473.5), (442.5, -481.5), (448.8, -489.5), (449, -505), (443, -513), (420, -513))]
    return [q for q in o if _seguro(m, q[:2], .7)]
