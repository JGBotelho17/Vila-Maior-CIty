"""Gaeta: ponte sobre o rio Uima, moinhos e casa em castelo da Travessa da Agrela de Baixo. Pedido pelo dono do projeto a 28/12/2026 (ponto 8). Chamado por bairros.py.
Real: posicao e planta da casa, ruas, linha do rio e moinhos (Overture/OpenStreetMap) e alturas do terreno. Visto no local, so como referencia: forma dos muros, ameias, torres, cores, portoes, guardas da ponte e piso.
Aproximado: medidas em altura, a forma do arco da ponte por baixo (nao se ve da rua), a largura e o nivel do rio. A tabuleta da casa fica sem nome."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo, INOX
from referencias import X, _tampa, dentro
from gassamar import lado, murete
from bar75 import _y, _anel, VIDRO
from moradas import _empena
from canedo_sitios import _arco, _refs, _papeleira

PEDRA, OCRE, BLOCO, CIM, RUBRO, FERRO_B = (.80, .76, .68), (.92, .82, .64), (.40, .40, .38), (.52, .51, .48), (.52, .05, .035), (.84, .84, .82)
BARRO, TELHA, PRETO, MAD = (.62, .24, .12), (.42, .27, .19), (.05, .05, .055), (.11, .06, .035)
# ---- casa em castelo: a canto do portao, b canto da torre redonda, F fim do muro da Agrela, T fim do muro da Travessa, AP bico do canteiro
A_, B_, F_, T_, AP = X((-3547.9, 434.2), (-3539.7, 430.7), (-3522.4, 377.2), (-3562.6, 405.), (-3544.7, 442.9))
LOTE = Polygon([A_, B_, F_, T_]); CASA = Polygon(X((-3555.3, 414.4), (-3541.2, 418.9), (-3538.4, 410.1), (-3549.5, 406.6))); ANEXO = Polygon(X((-3548.2, 402.7), (-3554., 400.9), (-3555.6, 405.8), (-3549.5, 406.6)))
BICO = Polygon([A_, B_, AP]); TA = (F_ - B_) / math.dist(F_, B_); LA = math.dist(F_, B_); G0, G1 = 48.6, 54.       # garagem ao fundo do muro da Agrela
topo = lambda s: 137. - np.maximum(np.asarray(s, float) - 10, 0) * .025       # altitude do muro da Agrela, sem ameias
patio = lambda p: topo((np.asarray(p, float) - B_) @ TA) - 1.
# ---- ponte e rio
RIO = LineString(X((-3478, 900), (-3476, 897.5), (-3475.4, 866), (-3469, 842.6), (-3449, 780.6), (-3451, 743))); ACUDE = 61.; NB, NA = 110.4, 111.7       # metros ao longo do rio, para jusante; niveis abaixo e acima do acude
MOI_A = Polygon(X((-3460.2, 834.6), (-3458.4, 839.6), (-3452.8, 837.5), (-3454.7, 832.6))); MOI_B = Polygon(X((-3449.8, 845.1), (-3448, 848.4), (-3442.5, 845.6), (-3444.2, 842.2))); MEIO = X((-3462.2, 821.7))[0]
CASAS = {'gt_castelo': CASA, 'gt_anexo': ANEXO, 'gt_moinho_a': MOI_A, 'gt_moinho_b': MOI_B}; NOMES = tuple(CASAS)
VIA = []
nivel = lambda s: np.where(np.asarray(s) < ACUDE, NA + np.maximum(ACUDE - np.asarray(s, float), 0) * .014, NB)
larg = lambda s: 2.7 * np.clip(np.minimum(np.asarray(s, float), RIO.length - s) / 14, .12, 1)       # meia largura da agua

def castelo(m): return dentro(m, LOTE.buffer(12))
def ponte(m): return dentro(m, RIO.buffer(12))
def estradas(m, roads):
    VIA.clear()
    if not ponte(m): return
    for r in roads:
        if r.name == 'Rua do Monte-Meão' and r.g.distance(Point(MEIO)) < 6: r.w = r.wantes = 4.6; r.surf = 2; r.passeio = .1; r.sem_pilares = True; VIA.append(r)       # so passa um carro de cada vez; empedrado
def pavimento(m): pass
def _bermas(m):
    """Passeio entre os muros da casa e a rua, dos dois lados."""
    o = []
    for a, b in ((B_ - TA * .3, F_), (A_, T_)):
        l = LineString([a, b]); n = Ref(a, b, 0).n * 5.2; n = -n if LOTE.contains(Point((a + b) / 2 + n * .1)) else n; k = Polygon([a, b, b + n, a + n]).difference(shapely.union_all([LOTE.buffer(.02), m.RALL.intersection(LOTE.buffer(30))])); o += [q for q in m.polys(k) if q.distance(l) < .1 and q.area > 1]
    return shapely.union_all(o).difference(BICO.buffer(.1))
def passeios(m): return _bermas(m) if castelo(m) else Polygon()
def sem_passeio(): return BICO.buffer(1.5)       # no canteiro nao ha passeio
def limpo(): return shapely.union_all([LOTE.buffer(1.5), BICO.buffer(1), RIO.buffer(8), Point(MEIO).buffer(17), *[g.buffer(2.5) for g in (MOI_A, MOI_B)]])
def edificios(m, bld):
    if castelo(m): m.centro.troca(m, bld, shapely.union_all([CASA, ANEXO]).buffer(1), ((CASA, 'gt_castelo', (60, 60, 62)), (ANEXO, 'gt_anexo', (150, 86, 62))))
    if ponte(m): [m.centro.troca(m, bld, g.buffer(1), ((g, k, (150, 86, 62)),)) for k, g in (('gt_moinho_a', MOI_A), ('gt_moinho_b', MOI_B))]
def _janela_grelha(m, g): x0, z0, x1, z1 = g.bounds; return np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]
def relevo(m):
    if castelo(m):
        s = _janela_grelha(m, shapely.union_all([LOTE, BICO]).buffer(9)); Q = np.stack([m.X[s], m.Z[s]], -1); P = shapely.points(Q); h = m.H[s].copy(); h0 = h.copy(); rua = m.RALL.intersection(LOTE.buffer(40)); e = shapely.distance(rua, P); dentro_ = shapely.contains(LOTE, P)
        muro = LineString([B_, F_]); d = shapely.distance(muro, P); u = shapely.get_coordinates(shapely.line_interpolate_point(shapely.shortest_line(P, rua), 1, normalized=True)).reshape(*d.shape, 2); yr = m.bil(m.H, u[..., 0], u[..., 1])
        y = patio(Q) - .04; dt = shapely.distance(LineString([A_, T_]), P); w = np.clip((dt - 1.5) / 3, 0, 1); h = np.where(dentro_, h0 * (1 - w) + np.minimum(h0, y) * w, h)       # patio: so desce, e junto a Travessa fica como estava
        k = ~dentro_ & (d < 7); w = np.clip((7 - d) / 3, 0, 1); h = np.where(k, h0 * (1 - w) + (yr + .02) * w, h); h = np.where(dentro_ & (d < 2.4), yr + .02, h)       # o talude da malha fica do lado de dentro do muro, tapado pela laje do patio
        M = np.linalg.inv(np.array([[*A_, 1], [*B_, 1], [*AP, 1]]).T); w = np.einsum('ij,...j', M, np.dstack([Q, np.ones(d.shape)])); t = np.clip(w, 0, 1); t = t / t.sum(-1, keepdims=True); yb = t @ np.array([135.9, 133.0, 133.2]); db = shapely.distance(BICO, P); q = np.clip(1 - db / 2.4, 0, 1)
        k = (db < 2.4) & ((w[..., 2] > -.35)); h = np.where(k, h * (1 - q) + yb * q, h); m.H[s] = h0 + (h - h0) * np.clip((e - .3) / .7, 0, 1)
    if ponte(m):
        s = _janela_grelha(m, RIO.buffer(14)); P = shapely.points(m.X[s], m.Z[s]); d = shapely.distance(RIO, P); u = shapely.line_locate_point(RIO, P); n = nivel(u); a = larg(u); f = np.where(d < a, n - .75 * np.clip((a - d) / 1.2 + .25, 0, 1), n + .12 + np.maximum(d - a - .3, 0) * .8)
        est = m.RALL.intersection(RIO.buffer(30)).difference(m.DECKS.intersection(RIO.buffer(30)).buffer(.6)); e = shapely.distance(est, P) if not est.is_empty else np.full(d.shape, 99.); h = m.H[s]; f = np.where(d < a, np.minimum(h, f), np.where(d < 14, np.minimum(h, f), h)); m.H[s] = h + (f - h) * np.clip((e - .5) / 2., 0, 1)

# ---------------------------------------------------------------- pecas
def _pano(B, camada, a, b, y0, ya, yb, cor, fora, z0=None, u=0.):
    """Pano de muro com o topo (e o fundo) inclinado, com a textura em metros."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = math.dist(a, b); z0 = y0 if z0 is None else z0
    if L > .02: face(B[camada], [(a[0], y0, a[1]), (b[0], z0, b[1]), (b[0], yb, b[1]), (a[0], ya, a[1])], (fora[0], 0, fora[1]), (*cor, 1), ((u, y0), (u + L, z0), (u + L, yb), (u, ya)))
def _macico(m, a, b, y0, ya, yb, cor, e, camada, ponta=(True, True)):
    a, b = np.asarray(a, float), np.asarray(b, float); B = m.chunks[m.cid(*((a + b) / 2))]; r = Ref(a, b, 0); d = r.n * e / 2; L = r.L
    for g in (1, -1): _pano(B, camada, a + d * g, b + d * g, y0, ya, yb, cor, r.n * g)
    for q, y, g, k in ((a, ya, -1, ponta[0]), (b, yb, 1, ponta[1])): k and _pano(B, camada, q + d, q - d, y0, y, y, cor, r.t * g)
    face(B[camada], [(*p[:1], y, p[1]) for p, y in ((a + d, ya), (b + d, yb), (b - d, yb), (a - d, ya))], (0, 1, 0), (*cor, 1), ((0, 0), (L, 0), (L, e), (0, e)))
def _ameias(m, a, b, ya, yb, cor, e, camada, w=.62, vao=.58, h=.55):
    """Muro com ameias: blocos com intervalos certos, a acompanhar o topo."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = math.dist(a, b); n = max(1, round((L + vao) / (w + vao))); p = (L + vao) / n; t = (b - a) / L; Y = lambda u: ya + (yb - ya) * u / L
    for i in range(n): u0 = i * p; u1 = u0 + p - vao; y = (Y(u0) + Y(u1)) / 2; _macico(m, a + t * u0, a + t * u1, min(Y(u0), Y(u1)) - .05, y + h, y + h, cor, e, camada)
def _redonda(B, c, y0, y1, R, cor, camada='muro_pedra', n=14, R0=None):
    R0 = R if R0 is None else R0; k = np.arange(n + 1) * 2 * math.pi / n; q = lambda i, rr: c + rr * np.array([math.cos(k[i]), math.sin(k[i])]); w = 2 * math.pi * R / n
    for i in range(n): a, b, d, e = q(i, R0), q(i + 1, R0), q(i + 1, R), q(i, R); x = (k[i] + k[i + 1]) / 2; face(B[camada], [(a[0], y0, a[1]), (b[0], y0, b[1]), (d[0], y1, d[1]), (e[0], y1, e[1])], (math.cos(x), (R0 - R) / max(y1 - y0, .1), math.sin(x)), (*cor, 1), ((i * w, y0), (i * w + w, y0), (i * w + w, y1), (i * w, y1)))
def _barra(D, r, p, q, w, o, cor):
    p, q = np.asarray(p, float), np.asarray(q, float); t = (q - p) / math.dist(p, q); n = np.array([-t[1], t[0]]) * w / 2; [face(D, [r.p(*v, o) for v in (p - n, q - n, q + n, p + n)], r.d3(0, 0, s), (*cor, .3)) for s in (1, -1)]
def _escudo(D, r, u, v, w, h, o, cor=FERRO_B, cheio=None):
    """Escudo de ferro com rede: v e o bico de baixo."""
    c = [(-.5, 1), (.5, 1), (.5, .5), (.36, .24), (0, 0), (-.36, .24), (-.5, .5)]; P = [(u + x * w, v + y * h) for x, y in c]
    if cheio: face(D, [r.p(*P[i], o - .02) for i in (0, 1, 2, 6)], r.d3(0, 0, 1), (*cheio, .1)); face(D, [r.p(*P[i], o - .02) for i in (6, 2, 3, 5)], r.d3(0, 0, 1), (*cheio, .1)); face(D, [r.p(*P[i], o - .02) for i in (5, 3, 4, 4)], r.d3(0, 0, 1), (*cheio, .1))
    for a, b in zip(P, P[1:] + P[:1]): _barra(D, r, a, b, .07, o, cor)
    for x in (-.25, 0, .25): _barra(D, r, (u + x * w, v + h * (.02 + abs(x) * .7)), (u + x * w, v + h), .02, o - .01, PRETO)
    for y in (.4, .6, .8): _barra(D, r, (u - .47 * w, v + y * h), (u + .47 * w, v + y * h), .02, o - .01, PRETO)
def _moldura_janela(D, r, u, v, w, h, arco=False):
    if arco: _arco(D, r, u, v - .1, w + .3, h + .25, PEDRA, .03, 0); _arco(D, r, u, v, w, h, RUBRO, .05); _arco(D, r, u, v + .1, w * .72, h * .82, VIDRO, .06, .9); caixa(D, r, u - .03, u + .03, v + .05, v + h - .1, .06, .08, RUBRO, .1, 'fed')
    else: caixa(D, r, u - w / 2 - .12, u + w / 2 + .12, v - .12, v + h + .12, 0, .03, PEDRA, 0, 'fcbed'); caixa(D, r, u - w / 2, u + w / 2, v, v + h, .03, .05, RUBRO, .1, 'f'); [caixa(D, r, u + s * w / 4 - w * .2, u + s * w / 4 + w * .2, v + .08, v + h - .08, .05, .055, VIDRO, .9, 'f') for s in (-1, 1)]
def _palmeira(m, p, h):
    D = m.chunks[m.cid(*p)]['detalhe']; y = _y(m, p); tubo(D, *p, y - .3, y + h, .2, (.28, .21, .14), 0, 8); [m.locais.cica(D, *p, y + h - .5 * k, k) for k in (1.9, 2.4)]
def _planta(D, p, y, n=26, R=.9):
    """Tufo de folhas compridas e bicudas."""
    for k in range(n): a = k * 2.399; e = .35 + .9 * ((k * 7) % 10) / 10; d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); l = np.array([-math.sin(a), 0, math.cos(a)]) * .05; b = np.array([p[0], y, p[1]]); c = b + d * R * .5; u = b + d * R - np.array([0, .12, 0]); [face(D, (b - l * .5, c - l, u, c + l), np.cross(l, d) * s, (.13, .22 + .04 * (k % 3), .07, 0)) for s in (1, -1)]

# ---------------------------------------------------------------- edificios
def casa(m, g, qual):
    c = CASAS[qual].centroid; B = m.chunks[m.cid(c.x, c.y)]
    if qual.startswith('gt_moinho'): return _moinho(m, B, CASAS[qual], qual[-1] == 'a')
    (_castelo if qual == 'gt_castelo' else _anexo)(m, B)
def _moinho(m, B, g, grande):
    c = _anel(g); ys = [_y(m, p) for p in c]; y = max(ys) + .1; R = _empena(m, B, g, y, min(ys) - 1.5, 3.3 if grande else 2.5, PEDRA, TELHA, .5, .3, 'muro_pedra'); D = B['detalhe']
    R = sorted([r for r in (R or _refs(g, y))], key=lambda r: -r.L); r = R[0]; caixa(D, r, r.L * .5 - .5, r.L * .5 + .5, 0, 2., 0, .04, MAD, .1, 'fced'); [caixa(D, q, q.L * .3 - .3, q.L * .3 + .3, 1.2, 1.9, 0, .03, VIDRO, .8, 'f') for q in R[1:]]
def _anexo(m, B):
    y0 = min(_y(m, p) for p in _anel(ANEXO)) - 1.5; y = float(patio(ANEXO.centroid.coords[0])); h = 139.8 - y + 2.6; m.wall_ring(B, 'muro_reboco', _anel(ANEXO), y0, y + h, (.88, .87, .83), .1, y); m.hip(B, ANEXO, y + h, .3, .35, np.array(TELHA), .3); D = B['detalhe']
    for r in _refs(ANEXO, y):
        if r.L > 3 and r.n[1] < .5: _moldura_janela(D, r, r.L / 2, h - 1.8, 1.1, 1.1)
def _castelo(m, B):
    """Dois pisos em pedra e reboco ocre; em cima, uma faixa saliente com ameias a volta do telhado escuro. Varanda vermelha virada a sul e a nascente."""
    D = B['detalhe']; c = _anel(CASA); y = float(patio(CASA.centroid.coords[0])) + .1; y0 = min(_y(m, p) for p in c) - 1.5; P1, PA, TP = 139.8, 143.4, 144.8
    m.wall_ring(B, 'muro_pedra', c, y0, P1, PEDRA, 1, y); m.wall_ring(B, 'muro_reboco', c, P1, PA, (.66, .57, .43), .1, P1); f = Polygon(CASA).buffer(.4, join_style=2); q = _anel(f); m.wall_ring(B, 'muro_pedra', q, PA, TP, OCRE, 1, PA); _tampa(m, D, q, PA, (.45, .38, .28), True); _tampa(m, B['detalhe'], q, TP - .35, (.20, .20, .20))
    i_ = _anel(CASA.buffer(.05, join_style=2))[::-1]; m.wall_ring(B, 'muro_pedra', i_, TP - .4, TP, OCRE, 1, PA)
    for a, b, d, e in zip(q, np.roll(q, -1, 0), i_[::-1], np.roll(i_[::-1], -1, 0)): _ameias(m, (a * .5 + d * .5), (b * .5 + e * .5), TP, TP, OCRE, .34, 'muro_pedra', .55, .5, .6)
    m.hip(B, CASA.buffer(-1.1, join_style=2), TP - .1, .62, 0, np.array((.10, .10, .11)), .3)
    R = _refs(CASA, y); sul = max(R, key=lambda r: r.n @ np.array([-.1, 1.])); nas = max(R, key=lambda r: r.n @ np.array([1., .1])); H1 = P1 - y
    for r in R:
        caixa(D, r, -.02, r.L + .02, H1 - .1, H1 + .12, 0, .1, PEDRA, 0, 'fcbed'); [caixa(D, r, a, b, H1 + .12, PA - y, 0, .05, PEDRA, 0, 'fed') for a, b in ((-.03, .5), (r.L - .5, r.L + .03))]
        for k in np.arange(.5, r.L, .9): caixa(D, r, k - .1, k + .1, PA - y - .3, PA - y, 0, .38, PEDRA, 0, 'fbed')       # cachorros
        if r is sul: continue
        n = max(1, int(r.L // 3.2))
        for k in range(n): u = r.L * (k + .5) / n; _moldura_janela(D, r, u, H1 + .95, 1., 1.45, True); r is nas and _moldura_janela(D, r, u, 1.1, 1., 1.1)
    L = sul.L; e = .0 if sul.t[0] > 0 else 1.
    _moldura_janela(D, sul, L * .25, H1 + .1, 1.3, 2.3, True); _moldura_janela(D, sul, L * .72, H1 + .9, 1.1, 1.5, True); _moldura_janela(D, sul, L * .3, 1., 1.2, 1.3); _arco(D, sul, L * .68, 0, 2., 2.7, PEDRA, .03, 0); _arco(D, sul, L * .68, 0, 1.6, 2.45, RUBRO, .05)
    for r, a, b in ((sul, 0, L), (nas, 0, nas.L)):       # varanda corrida com grade vermelha, postes e telheiro
        o = 1.35; caixa(D, r, a - (o if r is sul else 0), b + (o if r is sul else 0), H1 - .2, H1, 0, o, CIM, 0, 'fcbed')
        a, b = (a - o + .06, b + o - .06) if r is sul else (a + .05, b - .05)
        for v in (.12, .95): caixa(D, r, a, b, H1 + v, H1 + v + .06, o - .09, o - .04, RUBRO, .2, 'ftcb')
        for u in np.arange(a, b, .16): caixa(D, r, u, u + .035, H1 + .12, H1 + .98, o - .08, o - .05, RUBRO, .2, 'fted')
        for u in np.linspace(a, b - .1, 5): caixa(D, r, u, u + .1, H1, PA - y, o - .1, o, MAD, .1, 'fted')
        for u in np.linspace(a + .4, b - .6, 4): caixa(D, r, u, u + .22, H1 - .75, H1 - .2, 0, .7, PEDRA, 0, 'fbed')
    p = CASA.exterior.coords[1]; p = np.asarray(p) * .86 + np.array(CASA.centroid.coords[0]) * .14; tubo(D, *p, TP - .4, TP + 1.7, .42, (.09, .09, .095), .1, 10); [tubo(D, *(p + .36 * np.array([math.cos(k), math.sin(k)])), TP + 1.7, TP + 2., .1, (.09, .09, .095), .1, 4) for k in np.arange(6) * math.pi / 3]

# ---------------------------------------------------------------- muros da casa
def _muro_agrela(m):
    """Blocos de cimento a vista, com pilares e cintas de betao e ameias; no fim, a garagem com uma torre de pedra por cima."""
    p = lambda s: B_ + TA * s; fora = np.array([-TA[1], TA[0]]); fora = fora if fora[0] > 0 else -fora; e = .3; K = [*np.arange(0, G0 - 1, 4.05), G0]; K[-2:] = [G0] if K[-1] - K[-2] < 2 else K[-2:]; G = lambda s: _y(m, p(s) + fora * .7)
    for s0, s1 in zip(K[:-1], K[1:]):
        a, b = p(s0), p(s1); y0, y1 = G(s0), G(s1); t0, t1 = float(topo(s0)), float(topo(s1)); _macico(m, a, b, min(y0, y1) - 1.2, t0, t1, BLOCO, e, 'muro_reboco', (s0 == 0, False)); _ameias(m, a + TA * .25, b - TA * .25, t0, t1, BLOCO, e, 'muro_reboco'); D = m.chunks[m.cid(*((a + b) / 2))]['detalhe']; r = lado(a, b, 0, fora); L = r.L; fl = r.t @ TA > 0
        Y = lambda u: t0 + (t1 - t0) * (u / L if fl else 1 - u / L); Gd = lambda u: y0 + (y1 - y0) * (u / L if fl else 1 - u / L); faixa = lambda u0, u1, d0, d1, o, cor: face(D, [r.p(u0, Y(u0) - d1, o), r.p(u1, Y(u1) - d1, o), r.p(u1, Y(u1) - d0, o), r.p(u0, Y(u0) - d0, o)], r.d3(0, 0, 1), (*cor, 0))
        JT = tuple(c * .72 for c in BLOCO); h = min(t0 - y0, t1 - y1)
        for i in range(1, int(h / .2)):       # fiadas de 20 cm e juntas desencontradas
            faixa(0, L, i * .2 - .006, i * .2 + .006, e / 2 + .012, JT)
            for u in np.arange(.25 * (i % 2) + .12, L, .5): faixa(u - .006, u + .006, i * .2 - .2, i * .2, e / 2 + .012, JT)
        for d in (2.4, 4.8): d < h - .5 and faixa(0, L, d, d + .28, e / 2 + .02, CIM)
        u = 0 if fl else L; c = r.p(u, 0, 0); q = Ref(np.array([c[0], c[2]]) - r.t * .16, np.array([c[0], c[2]]) + r.t * .16, 0); caixa(D, q, 0, .32, min(y0, y1) - 1, t0, 0, e / 2 + .05, CIM, 0, 'fed')
    s = 22.; r = lado(p(s), p(s + .95), G(s + .5), fora); D = m.chunks[m.cid(*p(s))]['detalhe']; caixa(D, r, -.12, 1.07, -.3, 2.2, .1, .2, CIM, 0, 'fced'); caixa(D, r, 0, .95, 0, 2.05, .2, .215, (.20, .10, .055), .1, 'f')
    # torrinha de pedra a meio, pendurada do muro
    c = p(26.8) + fora * .2; B = m.chunks[m.cid(*c)]; t = float(topo(26.8)); _redonda(B, c, t - 1.5, t - .8, .62, PEDRA, R0=.2, n=10); _redonda(B, c, t - .8, t + 1.5, .62, PEDRA, n=10); _tampa(m, B['detalhe'], [c + .62 * np.array([math.cos(k), math.sin(k)]) for k in np.arange(10) * math.pi / 5], t + 1.5, CIM)
    for k in np.arange(0, 10, 2) * math.pi / 5: w = c + .5 * np.array([math.cos(k), math.sin(k)]); _macico(m, w - TA * .13, w + TA * .13, t + 1.45, t + 1.8, t + 1.8, PEDRA, .22, 'muro_pedra')
    # garagem
    a, b = p(G0), p(LA); y = min(G(G0), G(G1)); t = float(topo(G0)); _macico(m, a, b, y - 1.2, t, float(topo(LA)), CIM, e, 'muro_reboco'); r = lado(a, b, y, fora); D = m.chunks[m.cid(*a)]['detalhe']; fl = r.t @ TA > 0; U = lambda x, w=0: x if fl else r.L - x - w; w = G1 - G0 - .7
    caixa(D, r, U(.35, w), U(.35, w) + w, -.3, 3.3, .15, .19, (.46, .47, .48), .05, 'f'); [caixa(D, r, U(.35, w), U(.35, w) + w, v, v + .02, .19, .2, (.30, .31, .32), .2, 'f') for v in np.arange(.4, 3.2, .42)]; [caixa(D, r, U(x, .6), U(x, .6) + .6, 2.55, 2.85, .19, .21, VIDRO, .8, 'fcbed') for x in (1., 3.2)]
    _macico(m, b, b - fora * 9, y - 1.2, t, t + .6, CIM, e, 'muro_reboco')       # lado norte da garagem
    caixa(D, r, U(.1, w + .5), U(.1, w + .5) + w + .5, 3.3, 3.7, .15, .45, CIM, 0, 'fcbed'); [caixa(D, r, U(x, .2), U(x, .2) + .2, 3.7, 3.9, .15, .6, CIM, 0, 'fcbed') for x in np.linspace(.3, w, 5)]; _ameias(m, a, p(G1 - 1.6), t, float(topo(G1 - 1.6)), BLOCO, e, 'muro_reboco')
    q = Polygon([p(G1 - 1.4) + fora * .3, p(LA) + fora * .3, p(LA) - fora * 2.6, p(G1 - 1.4) - fora * 2.6]); q = shapely.geometry.polygon.orient(q, -1); c = _anel(q); B = m.chunks[m.cid(*c[0])]; m.wall_ring(B, 'muro_pedra', c, y + 4.2, t + 2.4, OCRE, 1, y); _tampa(m, B['detalhe'], c, y + 4.2, CIM, True); _tampa(m, B['detalhe'], c, t + 2.2, CIM); [_ameias(m, u, v, t + 2.4, t + 2.4, OCRE, .28, 'muro_pedra', .5, .45, .5) for u, v in zip(c, np.roll(c, -1, 0))]
def _muro_entrada(m):
    """Lado do bico: portao em arco, muro de pedra em degraus, tabuleta sem nome, escudo de ferro, torre redonda no canto e canteiro por baixo."""
    n = np.array([-(B_ - A_)[1], (B_ - A_)[0]]) / math.dist(A_, B_); n = n if n @ (AP - A_) > 0 else -n; t = (B_ - A_) / math.dist(A_, B_); L = math.dist(A_, B_); p = lambda u, o=0: A_ + t * u + n * o; e = .4; PL = 135.35; y0 = 132.6
    for u0, u1, y in ((0, 3.0, 139.7), (3.0, 5.7, 138.6), (5.7, 7.4, 138.0), (7.4, L, 137.4)): _macico(m, p(u0), p(u1), y0, y, y, PEDRA, e, 'muro_pedra'); _ameias(m, p(u0 + .05), p(u1 - .05), y, y, PEDRA, e, 'muro_pedra', .5, .45, .5)
    r = lado(p(0), p(L), 0, n); fl = r.t @ t > 0; U = lambda x: x if fl else L - x; D = m.chunks[m.cid(*A_)]['detalhe']; o = e / 2; v = _y(m, p(1.5, .8)) + .05
    _arco(D, r, U(1.5), v, 2.7, 3.1, OCRE, o + .02, 0); _arco(D, r, U(1.5), v, 2.3, 2.85, RUBRO, o + .04); caixa(D, r, U(1.5) - .015, U(1.5) + .015, v, v + 2.7, o + .04, o + .05, PRETO, 0, 'f'); [_escudo(D, r, U(x), v + 1.2, .5, .7, o + .08, FERRO_B, RUBRO) for x in (.95, 2.05)]
    x0, x1 = sorted((U(3.3), U(5.5))); caixa(D, r, x0, x1, PL + 1.55, PL + 2.25, o + .02, o + .1, MAD, .05); caixa(D, r, x0 + .06, x1 - .06, PL + 1.61, PL + 2.19, o + .1, o + .105, (.075, .045, .03), .05, 'f'); face(D, [r.p(x0 - .15, PL + 2.6, o), r.p(x1 + .15, PL + 2.6, o), r.p(x1 + .15, PL + 2.36, o + .5), r.p(x0 - .15, PL + 2.36, o + .5)], r.d3(0, 1, .4), (*TELHA, 0)); [caixa(D, r, x, x + .1, PL + 2.36, PL + 2.44, o + .38, o + .52, TELHA, 0) for x in np.arange(x0 - .15, x1 + .1, .2)]
    _escudo(D, r, U(6.5), PL + .85, .95, 1.35, o + .1)
    # vaso alto cor de barro e planta bicuda
    q = p(2.95, .75); y = max(PL, _y(m, q)); [tubo(D, *q, y + a, y + b, w, BARRO, .1, 12) for a, b, w in ((0, .3, .17), (.3, .8, .23), (.8, 1.05, .19), (1.05, 1.15, .24))]; _planta(D, p(7.6, .75), PL, 30, 1.25)
    # torre redonda
    c = B_ + n * .25; B = m.chunks[m.cid(*c)]; _redonda(B, c, 134.9, 135.7, .98, PEDRA, R0=.5); _redonda(B, c, 135.7, 138.5, .98, PEDRA); _redonda(B, c, 138.5, 138.85, 1.08, (.30, .07, .05), 'detalhe'); k = np.arange(14) * 2 * math.pi / 14; [tubo(D, *(c + 1.0 * np.array([math.cos(a), math.sin(a)])), 138.85, 139.0, .09, (.30, .07, .05), .1, 4) for a in k]
    for a, b in zip(k, np.roll(k, -1)): f = lambda g: (c[0] + 1.02 * math.cos(g), 138.9, c[1] + 1.02 * math.sin(g)); x = a + math.pi / 14; face(D, [f(a), f(b), (c[0], 140.5, c[1]), (c[0], 140.5, c[1])], (math.cos(x), .6, math.sin(x)), (.36, .36, .36, .1))
    tubo(D, *c, 140.4, 140.65, .13, (.55, .12, .05), .1, 8); tubo(D, *c, 140.65, 141.0, .06, (.55, .12, .05), .1, 6)
    # muro de suporte, patamar, mo de pedra e canteiro
    q = [p(1.6, 1.35), p(L + .45, 1.35)]; [_macico(m, a, b, min(_y(m, a), _y(m, b)) - 1., PL, PL, PEDRA, .32, 'muro_pedra') for a, b in zip([q[0], (q[0] + q[1]) / 2], [(q[0] + q[1]) / 2, q[1]])]; _macico(m, q[1], p(L + .45, -.3), 132.8, PL, PL, PEDRA, .32, 'muro_pedra'); g = shapely.geometry.polygon.orient(Polygon([p(1.6, .1), p(1.6, 1.3), p(L + .4, 1.3), p(L + .4, .1)]), -1); _tampa(m, D, _anel(g), PL - .01, (.44, .41, .35))
    b = p(7., 1.95); z = _y(m, b); a = np.arange(17) * 2 * math.pi / 16; nf = np.array([n[0], .35, n[1]]); R0 = .62       # mo encostada ao muro, um pouco deitada
    def W(i, R, k): h = R * math.sin(a[i]) + R0; v = b - n * (.42 * h / (2 * R0) - k) + t * R * math.cos(a[i]); return (v[0], z + h, v[1])
    for i in range(16): face(D, [W(i, .1, .14), W(i + 1, .1, .14), W(i + 1, R0, .14), W(i, R0, .14)], nf, (.66, .65, .61, 0)); m_ = (a[i] + a[i + 1]) / 2; face(D, [W(i, R0, 0), W(i + 1, R0, 0), W(i + 1, R0, .14), W(i, R0, .14)], (t[0] * math.cos(m_), math.sin(m_), t[1] * math.cos(m_)), (.55, .54, .50, 0))
    c = np.array(LineString([p(L + .2, 1.9), AP + (B_ - AP) * .06, AP + (A_ - AP) * .1, AP + (A_ - AP) * .55]).segmentize(1.6).coords); [_macico(m, a, b, min(_y(m, a), _y(m, b)) - .5, _y(m, a) + .38, _y(m, b) + .38, PEDRA, .3, 'muro_pedra') for a, b in zip(c[:-1], c[1:]) if m.RALL.intersection(BICO.buffer(9)).distance(LineString([a, b])) > .25]
def _muro_travessa(m):
    """Pedra irregular com ameias a subir a ladeira; portas e portao de correr vermelhos."""
    t = (T_ - A_) / math.dist(T_, A_); L = math.dist(T_, A_); n = np.array([-t[1], t[0]]); n = n if n[0] < 0 else -n; p = lambda s: A_ + t * s; G = lambda s: _y(m, p(s) + n * .7); K = np.linspace(0, L, 15)
    for i, (a, b) in enumerate(zip(K[:-1], K[1:])): y0, y1 = G(a), G(b); z = 2.5 + .12 * (i % 3); _macico(m, p(a), p(b), min(y0, y1) - 2.5, max(y0, y1) + z - .3, max(y0, y1) + z - .3, PEDRA, .38, 'muro_pedra'); _ameias(m, p(a), p(b), max(y0, y1) + z - .3, max(y0, y1) + z - .3, PEDRA, .38, 'muro_pedra', .55, .5, .5)
    for s, w, h, tipo in ((6.5, 1., 2.05, 0), (12.5, 1., 2.05, 0), (22., 4.2, 2.3, 1)):
        r = lado(p(s), p(s + w), 0, n); y = G(s + w / 2); D = m.chunks[m.cid(*p(s))]['detalhe']; caixa(D, r, -.14, w + .14, y - .3, y + h + .14, .1, .22, PEDRA, 0, 'fced'); caixa(D, r, 0, w, y - .2, y + h, .22, .235, RUBRO, .15, 'f')
        if tipo: [caixa(D, r, u, u + .04, y, y + h, .235, .25, (.28, .03, .025), .1, 'fed') for u in np.arange(.2, w, .35)]; _escudo(D, r, w / 2, y + .7, .8, 1.1, .29)
        else: caixa(D, r, w - .18, w - .1, y + .95, y + 1.1, .235, .29, PRETO, .4)
    # remate do lado norte, em blocos
    c = np.array(LineString([T_, F_]).segmentize(3).coords)[:-1]; k = (T_ - F_) / math.dist(T_, F_); f = np.array([k[1], -k[0]]); f = f if f[1] < 0 else -f
    for a, b in zip(c[:-1], c[1:]): u, v = (max(_y(m, q + f * 1.2), float(patio(q))) + 1.3 for q in (a, b)); _macico(m, a, b, min(_y(m, a), _y(m, b), _y(m, a - f), _y(m, b - f)) - 1., u, v, BLOCO, .24, 'muro_reboco')
def _patio(m):
    """Laje do patio junto aos muros altos: tapa o talude que a malha do terreno faz por tras deles."""
    faixa = LOTE.buffer(-.1).difference(shapely.union_all([CASA, ANEXO, LineString([A_, T_]).buffer(1.2)])); n = np.array([-TA[1], TA[0]])
    for i in range(int(LA / 3) + 2):
        a, b = B_ + TA * (i * 3 - 3), B_ + TA * (i * 3); z = Polygon([a - n * 30, b - n * 30, b + n * 30, a + n * 30]).intersection(faixa)
        for q in m.polys(z):
            if q.area > .05: v, k = m.tri2d(q); c = q.centroid; m.chunks[m.cid(c.x, c.y)]['muro_reboco'].add(np.c_[v[:, 0], [float(patio(w)) for w in v], v[:, 1]], (0, 1, 0), v, 0, (.50, .47, .41, .1), m.up(v, k))
def _ponte(m):
    """Ponte de pedra de um arco, com guardas baixas de pedra e capeamento; por baixo, o rio."""
    if not VIA: return
    r = VIA[0]; k = np.nonzero(r.deck)[0]
    if not len(k): return
    # t0 a t1 e o tabuleiro que build_map faz: o empedrado e as guardas tem de o tapar todo
    t0, t1 = max(r.t[max(k[0] - 1, 0)] - 1.5, 0), min(r.t[min(k[-1] + 1, len(r.t) - 1)] + 1.5, r.L); s0, s1 = max(t0 - .6, 0), min(t1 + .6, r.L); S = np.arange(s0, s1 + .01, (s1 - s0) / round((s1 - s0) / .8)); P = np.c_[np.interp(S, r.t, r.xz[:, 0]), np.interp(S, r.t, r.xz[:, 1])]; Y = np.interp(S, r.t, r.h) + .035; _, N = m.frame(P); sc = r.g.project(Point(MEIO)); w = r.w / 2; R = 3.5; yc = float(np.interp(sc, S, Y)); NS = NB + .35; CR = yc - 1.25
    fundo = lambda i: NS + (CR - NS) * math.sqrt(max(0, 1 - ((S[i] - sc) / R) ** 2)) if abs(S[i] - sc) < R else None
    for i in range(len(S) - 1):       # o empedrado da rua continua por cima do tabuleiro
        v = [P[i] + N[i] * w, P[i + 1] + N[i + 1] * w, P[i + 1] - N[i + 1] * w, P[i] - N[i] * w]; face(m.chunks[m.cid(*P[i])]['paralelo'], [(q[0], y + .015, q[1]) for q, y in zip(v, (Y[i], Y[i + 1], Y[i + 1], Y[i]))], (0, 1, 0), (1, 1, 1, 1), v)
    for g in (1, -1):
        boca = np.clip(1 - np.minimum(S - s0, s1 - S) / 3, 0, 1)[:, None] * .7; I, O = P + N * g * (w + .06 + boca), P + N * g * (w + .46 + boca)       # as guardas abrem nas pontas, para entrar bem a sair da curva
        for i in range(len(S) - 1):
            B = m.chunks[m.cid(*P[i])]; D = B['detalhe']; f = N[i] * g; L = math.dist(P[i], P[i + 1]); mm = abs((S[i] + S[i + 1]) / 2 - sc) < R; ya, yb = fundo(i), fundo(i + 1); chao = lambda j: min(_y(m, O[j]), _y(m, O[j] + N[j] * g), Y[j] - .3) - .8; a0 = (ya if ya is not None else NS) if mm else chao(i); b0 = (yb if yb is not None else NS) if mm else chao(i + 1); tp = .72
            _pano(B, 'muro_pedra', O[i], O[i + 1], a0, Y[i] + tp, Y[i + 1] + tp, PEDRA, f, b0, S[i]); _pano(B, 'muro_pedra', I[i], I[i + 1], Y[i] - .3, Y[i] + tp, Y[i + 1] + tp, PEDRA, -f, Y[i + 1] - .3, S[i])
            q = lambda j, z, v: (*(lambda c: (c[0], Y[j] + v, c[1]))(P[j] + N[j] * g * (z + boca[j, 0])),); face(D, [q(i, w, tp + .12), q(i + 1, w, tp + .12), q(i + 1, w + .52, tp + .12), q(i, w + .52, tp + .12)], (0, 1, 0), (.56, .54, .49, 0)); [face(D, [q(i, z, tp), q(i + 1, z, tp), q(i + 1, z, tp + .12), q(i, z, tp + .12)], (f[0] * h, 0, f[1] * h), (.50, .48, .43, 0)) for z, h in ((w, -1), (w + .52, 1))]
            if mm:       # aduelas a volta do arco e o interior da abobada (feito uma vez)
                u = lambda j, y: (O[j][0] + f[0] * .03, y, O[j][1] + f[1] * .03); face(D, [u(i, a0), u(i + 1, b0), u(i + 1, b0 + .42), u(i, a0 + .42)], (f[0], 0, f[1]), ((.60, .57, .50, 0) if i % 2 else (.53, .50, .44, 0)))
                if g > 0: z = P - N * (w + .46); face(B['muro_pedra'], [(O[i][0], a0, O[i][1]), (O[i + 1][0], b0, O[i + 1][1]), (z[i + 1][0], b0, z[i + 1][1]), (z[i][0], a0, z[i][1])], (0, -1, 0), (*[c * .7 for c in PEDRA], 1), ((0, 0), (L, 0), (L, 5), (0, 5)))
        for j, d in ((0, P[0] - P[1]), (len(S) - 1, P[-1] - P[-2])): d = d / np.hypot(*d); _pano(m.chunks[m.cid(*P[j])], 'muro_pedra', I[j], O[j], min(_y(m, I[j]), _y(m, O[j])) - .8, Y[j] + .84, Y[j] + .84, PEDRA, d)       # topos das guardas
        for e in (-1, 1):       # encontros do arco e talhantes
            q = np.array([np.interp(sc + e * R, S, P[:, j]) for j in (0, 1)]); t = np.array([np.interp(sc + e * (R + 1.3), S, P[:, j]) for j in (0, 1)]); j = int(np.argmin(abs(S - sc - e * R))); f = N[j] * g; a, b = q + f * (w + .46), t + f * (w + .46); c = (a + b) / 2 + f * 1.1; B = m.chunks[m.cid(*q)]; yt = yc - 1.6
            for u, v in ((a, c), (c, b)): x = Ref(u, v, 0).n; x = x if x @ f > 0 else -x; _pano(B, 'muro_pedra', u, v, NB - 1.4, yt, yt, PEDRA, x)
            face(B['muro_pedra'], [(a[0], yt, a[1]), (c[0], yt, c[1]), (b[0], yt + .5, b[1]), (b[0], yt + .5, b[1])], (f[0], 1, f[1]), (*PEDRA, 1))
            if g > 0: z = q - f * (w + .46); _pano(B, 'muro_pedra', a, z, NB - 1.4, NS + .05, NS + .05, tuple(v * .75 for v in PEDRA), (np.array([np.interp(sc, S, P[:, j]) for j in (0, 1)]) - q) / R)
def _rio(m):
    S = np.unique(np.r_[np.arange(0, RIO.length, 3.), ACUDE - .02, ACUDE + .9, RIO.length]); S = S[(S <= ACUDE - .02) | (S >= ACUDE + .9)]; P = np.array([RIO.interpolate(s).coords[0] for s in S]); _, N = m.frame(P); W = (larg(S) + 1.)[:, None]; E, D_ = P + N * W, P - N * W; Y = nivel(S)
    for i in range(len(S) - 1): v = np.array([E[i], E[i + 1], D_[i + 1], D_[i]]); m.chunks[m.cid(*P[i])]['agua'].add(np.c_[v[:, 0], Y[[i, i + 1, i + 1, i]], v[:, 1]], (0, 1, 0), v, 0, (1, 1, 1, 1), m.up(v, np.array([0, 1, 2, 0, 2, 3])))
    c = np.array(RIO.interpolate(ACUDE - .3).coords[0]); q = np.array(RIO.interpolate(ACUDE + .7).coords[0]); t = q - c; n = np.array([-t[1], t[0]]); a, b = c + n * 4.2, c - n * 4.2; _macico(m, a, b, NB - 1.5, NA - .06, NA - .06, PEDRA, .7, 'muro_pedra'); D = m.chunks[m.cid(*c)]['detalhe']; r = lado(a, b, NB, t)
    [_arco(D, r, r.L / 2 + x, -.3, .9, 1.15, (.05, .06, .06), .37, .1) for x in (-1.1, 1.1)]; caixa(D, r, r.L / 2 - .35, r.L / 2 + .35, 0, NA - NB, .36, .42, (.80, .86, .88), .5, 'fced')       # agua a cair entre os dois arcos
    m.OCUPADO.append(RIO.buffer(3.4))
def exteriores(m, CHAO):
    if castelo(m):
        _muro_agrela(m); _muro_entrada(m); _muro_travessa(m); _patio(m); _palmeira(m, X((-3557.6, 409.6))[0] + np.array([.6, .3]), 6.2); m.OCUPADO += [LOTE, BICO]; D = m.chunks[m.cid(*AP)]['detalhe']; q = AP + (LOTE.centroid.coords[0] - AP) * .1; y = _y(m, q); tubo(D, *q, y - .4, y + 9, .16, (.50, .47, .42), 0, 8)
        s = BICO.difference(shapely.union_all([m.RALL.intersection(BICO.buffer(9)).buffer(.05), Polygon([A_, AP, (A_ + B_) / 2]).buffer(0)])); c = Polygon([A_, AP, A_ + (B_ - A_) * .34]).buffer(.8).difference(shapely.union_all([m.RALL.intersection(BICO.buffer(9)).buffer(.05), LOTE])); CHAO += [(q, 0, 105) for q in m.polys(c) if q.area > .5]
    if ponte(m) and VIA: _ponte(m); _rio(m)
def relvados(m): return [BICO.difference(Polygon([A_, AP, A_ + (B_ - A_) * .34]).buffer(.8))] if castelo(m) else []
def arvores(m):
    o = []
    if castelo(m): o += [(*(AP * .55 + A_ * .25 + B_ * .2), 2, .45)]
    if ponte(m):
        g = np.random.default_rng(326); perto = m.RALL.intersection(RIO.buffer(30))
        for s in np.arange(2, RIO.length - 1, 5.5):
            p, q = (np.array(RIO.interpolate(k).coords[0]) for k in (s, s + .8)); t = (q - p) / .8; n = np.array([-t[1], t[0]])
            for k in (1, -1): v = p + n * k * g.uniform(5.2, 9) + t * g.uniform(-2, 2); all(x.distance(Point(v)) > 4 for x in (MOI_A, MOI_B)) and math.dist(v, MEIO) > 15 and perto.distance(Point(v)) > 3 and o.append((*v, 2, g.uniform(.75, 1.15)))
    return o
