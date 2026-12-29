"""Guisande: Campo de Jogos "Oliveira e Santos", a volta em terra e a Capelinha do Senhor do Bonfim. Pedido e aprovado pelo dono do projeto a 29/12/2026. Chamado por bairros.py.
Real (OpenStreetMap, por Overture): ruas, contorno dos muros, campo, bancada, balnearios, capelinha e casas. Visto no Street View de 2020 e 2025, so como referencia e sem copiar nada: piso, cores, muros, portao, redes, postes e azulejos.
Aproximado, feito a olho: alturas, degraus, portas, abrigos, arvores e a altura do campo em relacao as ruas (o modelo de relevo tem pontos de 30 m e apanha as copas). Os paineis nao tem marcas e o escudo do portao e so um triangulo.
Referencial do campo: u ao longo (de poente para nascente), v atravessado (de norte para sul), a contar do canto noroeste do campo."""
import math
import desporto
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo
from referencias import X, _placa, _tampa, dentro
from gassamar import lado, murete, rede
from bar75 import _y, _anel
from estadio_lobao import _b, _D, _liso
from canedo_sitios import _arco

O = X((-194, 3547.7))[0]; T, E = np.array([.8745, .4850]), np.array([-.4850, .8745]); CU, CV = 112.2, 69.6
P = lambda u, v: O + T * u + E * v
UV = lambda p: ((np.asarray(p) - O) @ T, (np.asarray(p) - O) @ E)
R = lambda u0, u1, v0, v1: Polygon([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
FORA = Polygon(X((-240.7, 3614.9), (-216.4, 3627.8), (-165.5, 3654.8), (-131.9, 3672.7), (-128.5, 3672.9), (-125.8, 3672), (-121.7, 3664.8), (-88.5, 3606.2), (-88.2, 3598.3), (-113.3, 3580.2), (-153.8, 3556.6), (-189.6, 3538.1), (-192.1, 3537.7), (-194.7, 3538.1), (-197.3, 3540.5), (-230.5, 3593.8), (-242.9, 3608.6)))
CAMPO = R(0, CU, 0, CV); BANC, BALN = R(25, 80, 70.6, 79.2), R(40, 86, -10.6, -4.2)
ENTRO = X((-582, 3693.7))[0]; PORTAO = X((-242.9, 3608.6), (-240.7, 3614.9)); LARGO = Polygon(X((-262, 3607), (-250, 3597), (-238, 3606), (-236, 3620), (-246, 3617)))
CAPELA = Polygon(X((-598.6, 3608.2), (-601.6, 3610.6), (-599.1, 3613.7), (-596.1, 3611.3))); ILHA = CAPELA.buffer(.7, join_style=1); TRI = Polygon(X((-611.1, 3601.2), (-599.4, 3603.5), (-587.1, 3602.6), (-597.9, 3618.8), (-603, 3631.2), (-604.8, 3617.7)))
RELVA = [R(113.6, 118.4, 3, 72), R(83, 117, 71.6, 77.5), R(89, 112, -7, -2.6)]
SEM_MURO = FORA.buffer(3)       # o muro da fonte ja esta feito aqui a mao
NOMES = ('gf_balnearios', 'gf_bancada', 'gf_capelinha'); VOLTA, FC = [], []
CREME, PRETO, OCRE, BR, BLOCO, CIM, TERRA = (.86, .80, .62), (.10, .10, .11), (.80, .54, .12), (.86, .86, .83), (.47, .46, .43), (.60, .59, .56), (.66, .58, .46)
FC_NOME = 'Rua do Guisande Futebol Clube'

def feito(m): return dentro(m, FORA) and dentro(m, ILHA)
def estradas(m, roads):
    VOLTA.clear(); FC.clear()
    if not feito(m): return
    for r in roads:
        if r.name == 'Rua do Viso': k = np.hypot(*(r.xz - ENTRO).T) < 13; r.br = r.br & ~k; r.lv = np.where(k, 0, r.lv)       # a guarda do pontao acaba antes do entroncamento, para se entrar a curva
        if r.name == 'Rua do Reguengo' and r.L < 45 and r.g.distance(CAPELA) < 5:       # os dois bracos a volta da capelinha: estreitos e um nada desviados, para a faixa nao lhe tocar
            r.w = r.wantes = 4.8; q = shapely.points(r.xz); d = shapely.distance(q, CAPELA); u = r.xz - np.array(CAPELA.centroid.coords[0]); u /= np.hypot(*u.T)[:, None]; k = np.clip(3.4 - d, 0, 1.2); k[[0, -1]] = 0; m.locais._mexe(r, u * k[:, None])
        if r.name == 'Rua Américo Pinto Santos' or r.name == FC_NOME and r.g.centroid.distance(FORA) < 20: r.surf = 3; r.w = r.wantes = 3.8; r.speed = 30; VOLTA.append(r)
        elif r.name == FC_NOME: r.w = r.wantes = 4.6; r.marca = False; FC.append(r)       # alcatrao ate ao portao; estreita, sem transito
def _patio(m):
    """O contorno dos muros, sem tocar na rua a volta."""
    return max(m.polys(FORA.difference(shapely.union_all([r.g.buffer(r.w / 2 + .35) for r in VOLTA]))), key=lambda q: q.area).simplify(.05)
def pavimento(m):
    if not feito(m): return
    m.RU[1] = shapely.union_all([m.RU[1], TRI]).difference(ILHA); m.RU[3] = shapely.union_all([m.RU[3], LARGO.difference(FORA), _patio(m).buffer(-.6).difference(shapely.union_all([*RELVA, BANC, BALN]))]).difference(shapely.union_all([m.RU[1], m.RU[2]])).buffer(0)
def passeios(m): return Polygon()
def sem_passeio(): return shapely.union_all([FORA.buffer(9), TRI.buffer(5)])
def limpo(): return shapely.union_all([FORA.buffer(3), LARGO, TRI.buffer(1), *[r.g.buffer(r.w / 2 + 1.5) for r in VOLTA + FC]])
def edificios(m, bld):
    if feito(m): m.centro.troca(m, bld, shapely.union_all([BALN, BANC, FORA, CAPELA.buffer(.5)]), ((BALN, 'gf_balnearios', (150, 60, 50)), (BANC, 'gf_bancada', (205, 206, 204)), (CAPELA, 'gf_capelinha', (225, 226, 224))))
def relevo(m):
    """O campo e plano. A rua a volta sobe pouco mais de um metro do portao para nascente; o monte a sul fica como esta, com um talude."""
    if not feito(m): return
    c = X((-249.8, 3614.2))[0]; y0 = float(m.bil(m.H, *[np.array([v]) for v in c])[0]); m.GF_Y = y0 + .3
    K = [(X(p)[0], y0 + d) for p, d in (((-249.8, 3614.2), 0), ((-185, 3650), 1.0), ((-125.3, 3682.9), 1.3), ((-81.9, 3606.6), 1.), ((-85.3, 3591.6), .95), ((-135, 3564), .7), ((-195.6, 3533.3), .4), ((-225, 3575), .1), ((-249.8, 3614.2), 0))]
    a = next(r for r in VOLTA if r.name == FC_NOME); b = next(r for r in VOLTA if r is not a); f = lambda q, i: q.xz if math.dist(q.xz[0], i) < 1 else q.xz[::-1]; l = np.r_[f(a, c), f(b, X((-125.3, 3682.9))[0])[1:]]; L = LineString(l); s = [L.project(Point(p)) for p, _ in K]; s[0], s[-1] = 0., L.length; h = [k[1] for k in K]
    z = L.buffer(48); x0, z0, x1, z1 = z.bounds; w = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; w = tuple(slice(max(q.start, 0), min(q.stop, n)) for q, n in zip(w, m.H.shape)); q = shapely.points(m.X[w], m.Z[w]); H = m.H[w].copy(); d = shapely.distance(L, q); u = shapely.line_locate_point(L, q)
    S = np.arange(0, L.length, 2.); y = m.bil(m.H, *np.array([L.interpolate(v).coords[0] for v in S]).T); k = np.clip((46 - d) / 42, 0, 1); H += (np.interp(u, s, h) - np.interp(u, S, y)) * k * k * (3 - 2 * k)
    C = _patio(m); g = -shapely.distance(C, q) + np.where(shapely.contains(C, q), shapely.distance(C.exterior, q), 0); k = np.clip((g - .1) / 1.9, 0, 1); m.H[w] = np.where(g > .1, H + (m.GF_Y - H) * k, H)

# ---------------------------------------------------------------- edificios
def casa(m, g, qual): {'gf_balnearios': _balnearios, 'gf_bancada': _bancada, 'gf_capelinha': _capelinha}[qual](m)
def _chapa(m, a, b, c, d, cor, baixo=(.30, .29, .28)):
    """Telhado de chapa de uma agua: quatro pontos (x, y, z)."""
    B = m.chunks[m.cid(a[0], a[2])]; p = [np.array(v) for v in (a, b, c, d)]; n = np.cross(p[1] - p[0], p[3] - p[0]); n = n if n[1] > 0 else -n; L, W = np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[3] - p[0])
    face(B['cobertura'], p, n, (*cor, .1), ((0, 0), (L, 0), (L, W), (0, W))); face(B['detalhe'], [v - [0, .05, 0] for v in p], -n, (*baixo, .1)); D = B['detalhe']; N = int(L / .55)
    for i in range(N): u = (i + .5) / N; e, f = p[0] + (p[1] - p[0]) * u, p[3] + (p[2] - p[3]) * u; t = (p[1] - p[0]) / L * .05; o = np.array([0, .02, 0]); face(D, [e - t + o, e + t + o, f + t + o, f - t + o], n, (*[x * .82 for x in cor], .1))
def _balnearios(m):
    """Corpo comprido e baixo, encostado a rua: costas em ocre com cinta de cimento, telhado de chapa branca e vermelha."""
    y = m.GF_Y; c = _anel(BALN); B = m.chunks[m.cid(*BALN.centroid.coords[0])]; m.wall_ring(B, 'muro_reboco', c, y - 1.2, y + 2.5, CREME, .1, y); at, fr = y + 2.85, y + 2.55; q = lambda u, v, h: (P(u, v)[0], h, P(u, v)[1])
    for u0, u1, cor in ((39.7, 48.5, (.80, .81, .80)), (48.5, 57.5, (.80, .81, .80)), (57.5, 67, (.56, .13, .11)), (67, 76.5, (.56, .13, .11)), (76.5, 86.3, (.56, .13, .11))): _chapa(m, q(u0, -11., at), q(u1, -11., at), q(u1, -3.4, fr), q(u0, -3.4, fr), cor)
    for u0, u1 in ((40, 55.3), (55.3, 70.6), (70.6, 86)):
        r = lado(P(u0, -10.6), P(u1, -10.6), y, -E); D = _D(m, r, r.L / 2); caixa(D, r, 0, r.L, -1, 2.25, 0, .02, OCRE, .1, 'f'); caixa(D, r, 0, r.L, 2.25, 2.8, 0, .05, CIM, 0, 'fcb'); caixa(D, r, 0, r.L, -1, .55, .02, .04, (.24, .22, .20), 0, 'fc')
        r = lado(P(u0, -4.2), P(u1, -4.2), y, E); D = _D(m, r, r.L / 2); caixa(D, r, 0, r.L, 0, .8, 0, .02, PRETO, .1, 'fc')
        for x in np.arange(1.2, r.L - 3, 4.8): caixa(D, r, x, x + .95, .02, 2.05, .02, .06, (.20, .20, .21), .2, 'fced'); caixa(D, r, x + 1.8, x + 3.2, 1.45, 2.05, .02, .05, (.72, .72, .70), .1, 'fcbed'); caixa(D, r, x + 1.86, x + 3.14, 1.51, 1.99, .05, .055, (.08, .10, .12), .9, 'f')
    for u, g in ((40, -T), (86, T)): r = lado(P(u, -10.6), P(u, -4.2), y, g); caixa(_D(m, r, 3), r, 0, r.L, -1, 2.25, 0, .02, OCRE, .1, 'f')
def _bancada(m):
    """Bancada coberta: quatro degraus de cimento, murete a frente com riscas amarelas e pretas e cobertura de chapa branca."""
    y = m.GF_Y; U = np.linspace(25, 80, 6); AM = (.80, .62, .08)
    for i, (a, b) in enumerate(zip(U[:-1], U[1:])):
        r = lado(P(a, 71.4), P(b, 71.4), y, -E); L = r.L; D = _D(m, r, L / 2); _b(m, r, 0, L, -.4, .95, -.2, 0, BR, 'ftc')
        for k, x in enumerate(np.arange(0, L - .1, L / 6)): caixa(D, r, x, x + L / 6, .55, .9, 0, .015, AM if k % 2 else PRETO, .1, 'f')
        for k in range(4): _b(m, r, 0, L, .4 * k, .4 * k + .4, -2.2 - 1.1 * k, -1.2 - 1.1 * k, CIM, 'fc')
        _b(m, r, 0, L, -.4, 1.6, -7.7, -5.5, CIM, 'ct'); _b(m, r, 0, L, 1.6, 4.2, -7.7, -7.55, CREME, 'ft'); q = lambda x, h, o: r.p(x, h, o); _chapa(m, q(0, 4.75, .7), q(L, 4.75, .7), q(L, 4.2, -7.9), q(0, 4.2, -7.9), (.82, .83, .82) if i > 1 else (.76, .74, .71)); caixa(D, r, 0, L, 4.45, 4.75, .68, .72, (.70, .71, .70), .1, 'ftb')
        for x in ((0, L) if i in (0, 4) else (0,)): z = r.p(min(max(x, .1), L - .1), 0, -.35); tubo(m.chunks[m.cid(z[0], z[2])]['rail'], z[0], z[2], y, y + 4.6, .07, (.24, .25, .26), .3, 6)
    for u, g in ((25, -T), (80, T)): r = lado(P(u, 72.4), P(u, 79), y, g); _b(m, r, 0, r.L, -.4, 4.2, -.12, 0, CREME, 'fted')
    r = lado(P(9, 73), P(25, 73), y, -E); [_b(m, r, 0, r.L, -.4 if k == 0 else .4 * k, .4 * k + .4, -1.1 * (k + 1), -1.1 * k, CIM, 'fced') for k in range(4)]; _b(m, r, 0, r.L, -.4, 1.6, -4.6, -4.4, CIM, 'fted')       # degraus sem cobertura
def _capelinha(m):
    """Capelinha quadrada com azulejo azul e branco, cunhais de granito, porta em arco e telhado branco em piramide, com cruz."""
    c = _anel(CAPELA); B = m.chunks[m.cid(*CAPELA.centroid.coords[0])]; D = B['detalhe']; y = max(_y(m, p) for p in c) + .12; AZ, AZ2, GR = (.66, .73, .82), (.28, .38, .60), (.66, .63, .57); m.wall_ring(B, 'muro_reboco', c, y - 1.2, y + 3.05, AZ, .3, y); R4 = [Ref(c[i], c[(i + 1) % 4], y) for i in range(4)]; porta = max(R4, key=lambda r: r.n @ np.array([-.6, -.8]))
    for r in R4:
        L = r.L; [caixa(D, r, a, b, -.6, 3.05, 0, .05, GR, 0, 'fed') for a, b in ((-.05, .28), (L - .28, L + .05))]; caixa(D, r, .28, L - .28, -.6, .5, 0, .035, (.84, .84, .80), .3, 'fc')
        for i in range(int((L - .56) / .16)): [caixa(D, r, .28 + .16 * i, .44 + .16 * i, .02 + .16 * j, .18 + .16 * j, .035, .038, AZ2, .4, 'f') for j in range(3) if (i + j) % 2]
        for x in np.arange(.44, L - .3, .32): caixa(D, r, x, x + .035, .5, 3.05, 0, .006, AZ2, .4, 'f')
        for v in np.arange(.66, 3., .32): caixa(D, r, .28, L - .28, v, v + .035, 0, .006, AZ2, .4, 'f')
        caixa(D, r, -.22, L + .22, 3.05, 3.2, -.1, .22, GR, 0, 'fcbed')
        if r is porta: _arco(D, r, L / 2, 0, 1.5, 2.55, GR, .06, 0); _arco(D, r, L / 2, 0, 1.15, 2.35, (.07, .08, .10), .08); [caixa(D, r, L / 2 - .5 + k * .2, L / 2 - .47 + k * .2, 0, 2.0, .08, .11, (.80, .80, .78), .3, 'fed') for k in range(6)]; caixa(D, r, L / 2 - .57, L / 2 + .57, 0, .75, .08, .1, (.82, .82, .80), .1, 'fc')
        elif r.n @ np.array([-.8, .6]) > .5: caixa(D, r, L / 2 - .2, L / 2 + .2, 1.75, 2.3, .01, .03, (.86, .80, .62), .3, 'fcbed'); caixa(D, r, L / 2 - .1, L / 2 + .1, 1.83, 2.2, .03, .035, (.55, .22, .18), .2, 'f')
    q = _anel(CAPELA.buffer(.24, join_style=2)); p = np.array(CAPELA.centroid.coords[0])
    for a, b in zip(q, np.roll(q, -1, 0)): n = (a + b) / 2 - p; face(B['cobertura'], [(a[0], y + 3.2, a[1]), (b[0], y + 3.2, b[1]), (p[0], y + 4.35, p[1]), (p[0], y + 4.35, p[1])], (n[0], 1.6, n[1]), (.84, .85, .85, .1))
    r = Ref(p - porta.t * .25, p + porta.t * .25, y + 4.25); caixa(D, r, .21, .29, 0, .85, -.04, .04, (.16, .17, .19), .2); caixa(D, r, .02, .48, .48, .56, -.04, .04, (.16, .17, .19), .2)

# ---------------------------------------------------------------- muros e campo
def _rede(m, r, h0, h1, h, cor=(.36, .40, .38)):
    B = m.chunks[m.cid(*(r.a + r.t * r.L / 2))]; tubo(B['detalhe'], *r.a, h0 - .1, h0 + h, .03, cor, .2, 5)
    for g in (1, -1): face(B['gradil'], [r.p(0, h0, 0), r.p(r.L, h1, 0), r.p(r.L, h1 + h, 0), r.p(0, h0 + h, 0)], r.d3(0, 0, g), (.55, .60, .57, 1), ((0, 0), (r.L * 1.2, 0), (r.L * 1.2, 1), (0, 1)))
def _muros(m, C):
    """A volta: creme com barra preta do portao ate ao fim da bancada, branco mais baixo com rede a seguir, blocos de cimento com rede a nascente e a norte."""
    L = C.exterior; N = round(L.length / 2.5); S = np.linspace(0, L.length, N + 1); A = np.array([L.interpolate(s % L.length).coords[0] for s in S]); vao = LineString(PORTAO).buffer(1.); BA = BALN.buffer(.9)
    for a, b in zip(A[:-1], A[1:]):
        md = (a + b) / 2
        if vao.contains(Point(md)) or BA.contains(Point(md)): continue
        r = Ref(a, b, 0.); n = r.n if not C.contains(Point(md + r.n * .5)) else -r.n; r = lado(a, b, 0., n); u, v = UV(md); e = r.a, r.a + r.t * r.L; g = [float(_y(m, p + n * .9)) for p in e]; tipo = 'creme' if v > 68 and u < 82 or u < 0 and v > 44 else 'branco' if v > 68 else 'bloco'; net = tipo != 'creme'
        alto = lambda p: 2.6 if UV(p)[1] > 68 else float(np.interp(UV(p)[1], (44, 68), (1.5, 2.6)))
        h = [alto(p) if tipo == 'creme' else 1.45 if tipo == 'branco' else 1.3 if u > 100 else 1.75 for p in e]; t = [x + y for x, y in zip(g, h)]; murete(m, *e, min(*g, m.GF_Y) - .7, *t, dict(creme=CREME, branco=BR, bloco=BLOCO)[tipo], .24); D = _D(m, r, r.L / 2)
        if tipo != 'bloco': face(D, [r.p(0, g[0] - .5, .13), r.p(r.L, g[1] - .5, .13), r.p(r.L, g[1] + (.95 if tipo == 'creme' else .5), .13), r.p(0, g[0] + (.95 if tipo == 'creme' else .5), .13)], r.d3(0, 0, 1), (*PRETO, .1))
        else:
            for y in np.arange(.2, min(h) - .05, .2): face(D, [r.p(0, g[0] + y, .125), r.p(r.L, g[1] + y, .125), r.p(r.L, g[1] + y + .016, .125), r.p(0, g[0] + y + .016, .125)], r.d3(0, 0, 1), (.33, .32, .30, 0))
            caixa(D, r, 0, .22, min(g) - .3, min(t), .12, .16, CIM, 0, 'fed')
        if net: _rede(m, r, *t, 1.3)
def _portao(m, C):
    """Frente do portao, mais alta, com o nome do campo. As folhas estao abertas para dentro: da para entrar de carro."""
    a, b = PORTAO; n = np.array([a[1] - b[1], b[0] - a[0]]); n = n / np.hypot(*n); n = n if n @ (LARGO.centroid.coords[0] - a) > 0 else -n; t = (b - a) / math.dist(a, b); y = max(_y(m, p + n) for p in (a, b)); r = lado(a - t * .7, b + t * .7, y, n); L = r.L; D = _D(m, r, L / 2); w = 4.; u0 = (L - w) / 2; u1 = u0 + w
    for x0, x1, v0, v1 in ((0, u0, -.8, 3.1), (u1, L, -.8, 3.1), (u0, u1, 2.75, 3.75), (u0 - .5, u0, 3.1, 3.75), (u1, u1 + .5, 3.1, 3.75)): _b(m, r, x0, x1, v0, v1, -.3, 0, CREME, 'fcbted')
    for x0, x1 in ((0, u0), (u1, L)): caixa(D, r, x0, x1, -.6, .95, 0, .012, PRETO, .1, 'f')
    _placa(m, *r.p(L / 2, 3.2, .03), r.n, 3.6, .24, 'GUISANDE FUTEBOL CLUBE', CREME, (.12, .11, .09)); _placa(m, *r.p(L / 2, 2.92, .03), r.n, 3.2, .2, 'ESTÁDIO OLIVEIRA SANTOS', CREME, (.12, .11, .09)); face(D, [r.p(L / 2 - .28, 3.72, .02), r.p(L / 2 + .28, 3.72, .02), r.p(L / 2, 3.36, .02), r.p(L / 2, 3.36, .02)], r.d3(0, 0, 1), (*PRETO, .1))
    for u, g in ((u0, 1), (u1, -1)): p = r.a + r.t * u - r.n * .35; q = Ref(p, p - r.n * 1.95, y); M = m.chunks[m.cid(*p)]['mobil']; caixa(M, q, 0, q.L, .12, .95, -.03, .03, PRETO, .2, 'ftced'); caixa(M, q, 0, q.L, .95, 2.6, -.03, .03, (.84, .81, .70), .2, 'ftced')
def _luz(m, p, h=13.):
    B = m.chunks[m.cid(*p)]['rail']; y = _y(m, p) - .4; A = (.46, .44, .40); tubo(B, *p, y, y + h, .13, A, .1, 7); d = P(CU / 2, CV / 2) - p; d /= np.hypot(*d); t = np.array([-d[1], d[0]]); r = lado(p - t * .8, p + t * .8, y + h, d); caixa(B, r, 0, 1.6, -.4, -.3, -.05, .05, A, .3); [caixa(B, r, k, k + .5, -.3, .1, 0, .25, (.80, .81, .80), .7) for k in (.1, 1.)]
def _campo(m):
    y = m.GF_Y; [_liso(m, R(CU * i / 8, CU * (i + 1) / 8, CV * j / 4, CV * (j + 1) / 4), y + .035, tuple(np.array(TERRA) * k)) for i in range(8) for j in range(4) for k in (1 + 0.008 * ((i * 3 + j * 5) % 4 - 1.5) / 1.5,)]
    a, c = 4., 3.; L, W = CU - 2 * a, CV - 2 * c; Q = lambda s, t: P(a + s, c + t); l = [LineString([Q(0, 0), Q(L, 0), Q(L, W), Q(0, W), Q(0, 0)]), LineString([Q(L / 2, 0), Q(L / 2, W)]), Point(Q(L / 2, W / 2)).buffer(9.15, quad_segs=9).exterior]
    for x in (lambda s: s, lambda s: L - s):
        l += [LineString([Q(x(0), W / 2 - w / 2), Q(x(p), W / 2 - w / 2), Q(x(p), W / 2 + w / 2), Q(x(0), W / 2 + w / 2)]) for p, w in ((16.5, 40.3), (5.5, 18.3))]; l.append(Point(Q(x(11), W / 2)).buffer(9.15, quad_segs=9).exterior.difference(Polygon([Q(x(-9), -9), Q(x(16.5), -9), Q(x(16.5), W + 9), Q(x(-9), W + 9)])))
    g = shapely.union_all([q.buffer(.06, cap_style=2) for q in l]); [_liso(m, g.intersection(R(k * CU / 6, (k + 1) * CU / 6, 0, CV)), y + .05, (.80, .77, .70)) for k in range(6)]; [desporto._baliza(m, Q(s, W / 2), e, y + .04, (.88, .88, .86), 7.32, 2.44) for s, e in ((0, T), (L, -T))]
    def murete_(a, b):       # vedacao baixa a volta do campo
        a, b = np.asarray(a), np.asarray(b); n = max(1, round(math.dist(a, b) / 8)); K = [a + (b - a) * k / n for k in range(n + 1)]
        for p, q in zip(K[:-1], K[1:]): r = Ref(p, q, y); _b(m, r, 0, r.L, -.3, .55, -.07, .07, BR, 'ftced'); D = _D(m, r, r.L / 2); caixa(D, r, 0, r.L, .95, 1., -.03, .03, (.42, .43, .43), .3); [caixa(D, r, u, u + .05, .55, .97, -.025, .025, (.42, .43, .43), .3, 'fted') for u in np.arange(0, r.L - .1, 2.)]
    o = 1.6; [murete_(P(*p), P(*q)) for p, q in (((-o, -o), (CU + o, -o)), ((CU + o, -o), (CU + o, CV + .6)), ((CU + o, CV + .6), (81, CV + .6)), ((8, CV + .6), (-o, CV + .6)), ((-o, -o), (-o, 50)), ((-o, 57), (-o, CV + .6)))]       # aberta a poente, em frente ao portao
    for u in (-2.3, CU + 2.2):       # redes altas atras das balizas
        K = [P(u, v) for v in np.linspace(20, 50, 6)]
        for p, q in zip(K[:-1], K[1:]): r = Ref(p, q, y); _rede(m, r, y + .2, y + .2, 5.5)
        tubo(_D(m, Ref(K[-1], K[-1] + T, y)), *K[-1], y, y + 5.7, .03, (.36, .40, .38), .2, 5)
    for u0 in (30, 74):       # abrigos dos suplentes
        r = lado(P(u0, -2.2), P(u0 + 5, -2.2), y, E); D = _D(m, r, 2); caixa(D, r, 0, r.L, 0, 1.8, -1., -.95, (.74, .60, .16), .1, 'ft'); caixa(D, r, -.05, r.L + .05, 1.8, 1.86, -1.05, .2, (.72, .73, .72), .2); [caixa(D, r, x, x + .05, 0, 1.8, o_, o_ + .05, PRETO, .2, 'fted') for x in (0, r.L - .05) for o_ in (-1., .1)]; caixa(D, r, .2, r.L - .2, .38, .44, -.85, -.45, CIM, 0, 'fcb')
def _rua(m):
    """Rua do Guisande Futebol Clube: muro de blocos do lado norte, ja perto do campo, e marcos brancos do lado sul."""
    r = FC[0]; s = np.arange(0, r.L, 2.6); x = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]; _, n = m.frame(x); n = n * np.where(n[:, 1] < 0, 1, -1)[:, None]; ox = X((0, 0))[0, 0]; vias = m.RALL.buffer(.25)
    for i in range(len(s) - 1):
        a, b = x[i] + n[i] * (r.w / 2 + 1.), x[i + 1] + n[i + 1] * (r.w / 2 + 1.); k = x[i][0] - ox
        if -335 < k < -262 and not LineString([a, b]).intersects(vias): murete(m, a, b, min(_y(m, a), _y(m, b)) - .7, _y(m, a) + 1.15, _y(m, b) + 1.15, BLOCO, .2)
        if -520 < k < -350 and i % 3 == 0: p = x[i] - n[i] * (r.w / 2 + .8); y = _y(m, p); q = Ref(p - [.07, 0], p + [.07, 0], y); D = _D(m, q); caixa(D, q, 0, .14, -.2, .75, -.07, .07, (.84, .84, .81), .1, 'fcted')
def exteriores(m, CHAO):
    if not feito(m): return
    C = _patio(m); _muros(m, C); _portao(m, C); _campo(m); _rua(m); m.drape(ILHA.difference(CAPELA.buffer(-.1)), 'detalhe', .05, attr=lambda v: (.74, .73, .69, 0)); [_luz(m, P(u, v)) for u, v in ((-3.5, 79), (22, 79.3), (84, 78.8), (8, -5.5), (92, -8.), (116.5, 40))]; m.OCUPADO += [FORA, ILHA]
def relvados(m): return [g.intersection(_patio(m).buffer(-.5)) for g in RELVA] if feito(m) else []
def arvores(m): return [(*P(u, v), 3, s) for u, v, s in ((116, 8, .9), (116.4, 20, 1.1), (115.8, 33, 1.), (116, 50, 1.1), (115.6, 63, .9), (95, 75, .8), (107, 75.4, 1.), (100, -5, .8), (109, -4.4, .9))] if feito(m) else []
