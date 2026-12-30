"""Rua da Ribeirinha, em Canedo, a beira do rio Inha: a descida ate quase ao nivel da agua, a marginal, os bancos, os candeeiros e o cais de madeira. Pedido pelo dono do projeto com capturas e fotografias a 30/12/2026. Chamado por bairros.py, depois de inha.py.
Real: contorno do rio, sitio do cais e distancia da rua a agua em doze pontos. Visto no Street View de julho de 2025, so como referencia e sem copiar nada: piso, talude de rocha, bancos, candeeiros, papeleiras e forma do cais.
Aproximado: alturas (o modelo de relevo, com pontos de 30 m, punha a rua 10 a 30 m acima da agua), medidas do cais, feitas a olho, e o sitio de cada arvore."""
import math, sys
import numpy as np, shapely, shapely.ops
from shapely.geometry import Polygon, LineString, Point, box
from ruas import Ref, caixa, face, tubo
import ruas
from referencias import X, dentro
from bar75 import _y

NOME, TRILHO = 'Rua da Ribeirinha', '7fa876f6'       # o trilho a que os dados abertos chamam Zona de Lazer do Inha e a mesma rua
CIMA, FIM = X((2982, -1756), (3021, -2790)); PORTAO, BAIXO = X((2993.5, -1693.3), (2911.5, -1812))
FOLGAS = X((2911.5, -1812), (2847, -1901), (2768.7, -2118.8), (2717.4, -2323.6), (2803, -2416.7), (2967.4, -2659.5), (2985.9, -2670.4), (2997.9, -2686.5), (3007.2, -2704.7), (3020.9, -2784.6)); A_AGUA = (5.6, 5.6, 5.6, 5.6, 5.8, 7.2, 11.1, 7.6, 6.4, 5.4)       # do eixo da rua a agua
# ---- cais: C_ meio do lado da rua, U_ ao longo da margem (para montante, a direita de quem olha para a agua), V_ para a agua
PANO = X((2985.9, -2670.4))[0]; V_ = np.array([math.sin(math.radians(123)), -math.cos(math.radians(123))]); U_ = np.array([-V_[1], V_[0]]); C_ = PANO + V_ * 6.1; LU, LV, YD = 6.6, 4.4, 13.02
P = lambda u, v: C_ + U_ * u + V_ * v
TABUADO = Polygon([P(-LU / 2, 0), P(LU / 2, 0), P(LU / 2, LV), P(-LU / 2, LV)]); BAIA = Polygon([P(-7.5, 1.3), P(7.5, 1.3), P(12, 14), P(-12, 14)]).buffer(1.2)
MOTA = P(0, 2.55)       # lugar da XF-17: aponta para montante e um pouco para a agua, como na fotografia
PINHO, PINHO2, FERRUG = (.43, .36, .26), (.35, .29, .21), (.17, .075, .045)
TROCO = box(*X((2650, -2990)).ravel(), *X((3300, -1700)).ravel()); FOZ = box(*X((2755, -2092)).ravel(), *X((2802, -2036)).ravel())
VIAS, ANTES = [], {}       # [descida ate a Travessa, marginal, marginal empedrada, terra ao fundo]

def feito(m): return dentro(m, LineString([CIMA, FIM])) and any((p.get('names') or {}).get('primary') == NOME for _, p in m.load('segment'))
def mais_agua(m, g):
    """Margens do Inha arredondadas, em vez dos bicos do contorno da fonte, e a pequena baia do cais."""
    if not dentro(m, TABUADO) or g.distance(TABUADO) > 12: return g
    k = g.intersection(TROCO); return g.difference(TROCO).union(k.buffer(11).buffer(-22).buffer(11).intersection(TROCO)).union(k.buffer(-.01).difference(TROCO.buffer(-30))).union(k.intersection(FOZ)).union(BAIA).buffer(.05).buffer(-.05)
def _rio(m):
    """Albufeira e rio num so contorno, sem a pequena foz do ribeiro de Valcova, que a rua atravessa."""
    return shapely.union_all([g.intersection(TROCO) for g, p in m.load('water') if g.geom_type in ('Polygon', 'MultiPolygon') and g.area > 2000 and g.intersects(TROCO)]).buffer(11).buffer(-22).buffer(11)
def _eixo(m):
    """Marginal: segue a margem poente a distancia vista em cada ponto, em vez de cortar pela encosta como nos dados abertos."""
    W = _rio(m); o = []
    b = max(m.lines(W.buffer(6).boundary), key=lambda l: l.length); b = LineString(b.coords); s0, s1 = b.project(Point(BAIXO)), b.project(Point(FIM)); L = b.length; v = [(s0 + (s1 - s0) % L * k) % L for k in np.linspace(0, 1, 330)]; w = [(s0 - (s0 - s1) % L * k) % L for k in np.linspace(0, 1, 330)]
    c = min(([b.interpolate(k).coords[0] for k in q] for q in (v, w)), key=lambda c: LineString(c).distance(Point(FOLGAS[3])) + LineString(c).length / 1e4); c = np.array(c)
    q = LineString(c); t = [q.project(Point(p)) for p in FOLGAS]; f = np.interp([q.project(Point(p)) for p in c], t, A_AGUA)
    for _ in range(3):       # encosta cada ponto a distancia pedida e alisa
        n = shapely.points(c); r = shapely.get_coordinates(shapely.line_interpolate_point(shapely.shortest_line(n, W), 1, normalized=True)); d = np.hypot(*(c - r).T); c = r + (c - r) * (f / np.maximum(d, .5))[:, None]
        for _ in range(14): c[1:-1] = c[1:-1] * .5 + (c[:-2] + c[2:]) * .25
    return LineString(c)
def _troca(r, c):
    """Linha nova para a rua, com um ponto a cada 5 m; as pontas ficam ligadas as mesmas ruas."""
    l = LineString(c); n = max(3, round(l.length / 5) + 1); r.xz = np.array([l.interpolate(k, normalized=True).coords[0] for k in np.linspace(0, 1, n)]); r.t = np.r_[0, np.cumsum(np.hypot(*np.diff(r.xz, axis=0).T))]; r.L = float(r.t[-1]); r.g = LineString(r.xz); r.fix = {0., 1.}
    r.br, r.tn, r.lv = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, int)
def estradas(m, roads):
    VIAS.clear(); ANTES.clear()
    if not feito(m): return
    a, b = (next(r for r in roads if r.name == NOME and r.id[:8] == k) for k in ('ec2af50e', 'c39fe41e')); c = next(r for r in roads if r.id[:8] == TRILHO)
    if math.dist(b.xz[0], a.xz[-1]) > .5 or math.dist(c.xz[0], b.xz[-1]) > .5: raise ValueError('ribeirinha: a ordem das ruas mudou na fonte')
    e = _eixo(m); k = int(np.argmin(np.hypot(*(b.xz - CIMA).T))); j = e.project(Point(FOLGAS[2])); lig = b.xz[-1].copy(); f = np.array(e.coords); t = np.array([e.project(Point(p)) for p in f]); f += (lig - np.array(e.interpolate(j).coords[0])) * np.clip(1 - np.abs(t - j) / 45, 0, 1)[:, None]
    x = np.array([*b.xz[:k + 1], *f[(t > 12) & (t < j - 2)], lig]); x_ = LineString(x).segmentize(3); x = np.array(x_.coords)
    for _ in range(6): x[1:-1] = x[1:-1] * .5 + (x[:-2] + x[2:]) * .25
    x[0], x[-1] = b.xz[0], lig; _troca(b, x); _troca(c, [lig, *f[t > j + 2]]); b.w = b.wantes = 4.6
    i = int(np.argmin(np.hypot(*(c.xz - FOLGAS[8]).T))) + 4; c, d = m.bairros._parte(c, i); roads[next(i for i, r in enumerate(roads) if r.id[:8] == TRILHO)] = c; roads.append(d)
    c.name = d.name = NOME; c.cls = 'residential'; c.surf = 2; c.w = c.wantes = 4.4; c.speed = b.speed = 30; d.cls = 'track'; d.surf = 3; d.w = d.wantes = 3.4; c.passeio = d.passeio = .1; d.id = 'c' + d.id[1:]; VIAS.extend((a, b, c, d))
def _tudo(): return np.concatenate([VIAS[1].xz, VIAS[2].xz[1:], VIAS[3].xz[1:]])
def _agua(m): import agua; return min((abs(y - 11.9), y) for _, y in agua.CORPOS)[1]
def perfil(m, roads, hv):
    """Alturas da rua: da Travessa desce sempre ate a margem e dai em diante anda pouco mais de um metro acima da agua."""
    if not VIAS: return
    from scipy.interpolate import PchipInterpolator
    x = _tudo(); l = LineString(x); s = np.r_[0, np.cumsum(np.hypot(*np.diff(x, axis=0).T))]; S = lambda p: l.project(Point(p)); v = np.concatenate([VIAS[1].v, VIAS[2].v[1:], VIAS[3].v[1:]]); h0 = float(hv[v[0]]); g = (float(hv[VIAS[0].v[-2]]) - h0) / (VIAS[0].t[-1] - VIAS[0].t[-2]); y = _agua(m)
    sp, sb, sc = S(PORTAO), S(BAIXO), S(PANO); f = PchipInterpolator([-10, 0, 18, sp, sb, sb + 70, sc - 330, sc - 24, sc + 22, l.length], [h0 + g * 10, h0, h0 - g * 17, 24.8, y + 2.3, y + 1.55, y + 1.45, YD - .03, YD - .03, y + 2.4]); o = f(s)
    hv[v[1:]] = o[1:]; ANTES['H'] = m.H.copy(); m.log('ribeirinha: desce de %.1f a %.1f m, agua a %.1f m, inclinacao maxima %.1f %%' % (h0, o.min(), y, 100 * np.abs(np.diff(o) / np.diff(s)).max()))
def _largo(): e = VIAS[2].g; s = e.project(Point(PANO)); return shapely.union_all([shapely.ops.substring(e, s - 17, s + 15).buffer(4.7, cap_style=2, join_style=1), Polygon([P(-5.2, -4), P(5.2, -4), P(4.4, .25), P(-4.4, .25)])]).buffer(-1.5).buffer(1.5)
def pavimento(m):
    if VIAS: m.RU[2] = shapely.union_all([m.RU[2], _largo()]).difference(m.RU[1]).buffer(0)
def passeios(m): return Polygon()
def _corredor(d=4.6): return shapely.union_all([r.g.buffer(d) for r in VIAS[1:]]) if VIAS else Polygon()
def sem_passeio(): return _corredor(9)
def limpo(): return shapely.union_all([_corredor(), _largo().buffer(1.5), TABUADO.buffer(2)]) if VIAS else Polygon()
def edificios(m, bld): pass
def mato(m): return [_corredor(16).difference(shapely.union_all([m.RALL.intersection(_corredor(20)), _largo()]))] if VIAS else []
def relevo(m):
    """Encosta cortada em talude do lado de cima e margem curta do lado do rio."""
    if not VIAS: return
    x = _tudo(); l = LineString(x); y = _agua(m); z = l.buffer(75); x0, z0, x1, z1 = z.bounds; w = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]
    Q = np.stack([m.X[w], m.Z[w]], -1); q = shapely.points(Q); d = shapely.distance(l, q); s = shapely.line_locate_point(l, q); H = m.H[w].copy(); v = np.concatenate([r.h[k:] for r, k in zip(VIAS[1:], (0, 1, 1))]); u = np.r_[0, np.cumsum(np.hypot(*np.diff(x, axis=0).T))]; yr = np.interp(s, u, v)
    a, b = (shapely.get_coordinates(shapely.line_interpolate_point(l, k.ravel())).reshape(*d.shape, 2) for k in (np.maximum(s - 2, 0), np.minimum(s + 2, l.length))); t = b - a; r = Q - (a + b) / 2; lado = t[..., 0] * r[..., 1] - t[..., 1] * r[..., 0]       # > 0: lado do rio
    import agua; g = min(agua.CORPOS, key=lambda c: abs(c[1] - 11.9))[0].intersection(box(x0, z0, x1, z1).buffer(60)); sh = shapely.distance(g, q); dn = shapely.distance(g.boundary, q); molhado = sh <= 0; sb = l.project(Point(BAIXO)); G_ = _largo(); dl = shapely.distance(G_, q); meia = np.where(s > u[-1] - VIAS[3].L, 1.7, 2.3); e = np.minimum(d - meia, dl) - .9
    outras = [r.g.buffer(r.w / 2 + 1) for r in m.roads if not any(r is k for k in VIAS) and r.g.distance(l) < 80]; do = shapely.distance(shapely.union_all(outras), q) if outras else np.full(d.shape, 99.); k = np.clip((s - sb + 80) / 60, 0, 1) * np.clip(do / 10, 0, 1); k = k * k * (3 - 2 * k)
    # encosta: talude de rocha de 2 a 5 m e depois a subir com menos forca, sem passar da altura que o monte tinha
    n = np.sin(s / 17.) * .5 + np.sin(s / 7.3 + 1) * .3 + np.sin(s / 41. + 2) * .5; p = np.maximum(e, 0); alto = np.clip(3.2 + 1.3 * n, 1.6, 5.2); corte = np.where(p * 1.55 < alto, p * 1.55, alto + (p - alto / 1.55) * .62); monte = np.minimum(np.maximum(ANTES['H'][w], yr + .3), yr + corte); f = np.clip((72 - d) / 26, 0, 1); f = f * f * (3 - 2 * f) * k * np.clip((sh - 1) / 7, 0, 1) * (lado < 0); H = H + (monte - H) * f
    # margem: da berma ate a agua numa rampa curta
    f = (lado > 0) & ~molhado & (d < 26); c = p / np.maximum(p + sh, .1); margem = yr - .04 + (y + .12 - yr) * np.clip(c, 0, 1) ** 1.25; H = np.where(f, H + (margem - H) * k * np.clip((26 - d) / 10, 0, 1), H)
    H = np.where(e <= 0, H + (np.where(dl < .9, YD - .05, yr - .03) - H) * k, H); f = molhado & (e > .2) & (d < 40); H = np.where(f, np.minimum(H, y - np.clip(.35 + dn * .3, .35, 1.1)), H)
    # a outra margem, onde a Inha e estreita: encosta em vez de parede a pique
    f = (lado > 0) & ~molhado & (d > 14) & (sh < 34); f = f * np.clip((74 - d) / 14, 0, 1) * np.clip((-1640 + X((0, 0))[0][1] - Q[..., 1]) / 30, 0, 1); m.H[w] = H + (np.minimum(H, y + .2 + np.maximum(sh * .72, (H - y) * sh / (sh + np.maximum(do - 1, 0) + .01))) - H) * f
def casa(m, g, qual): pass
NOMES = ()

# ---------------------------------------------------------------- pecas
def _em(s, o=0.):
    """Ponto a 's' metros da Travessa e 'o' metros para o lado do rio; sentido da rua e direcao do rio."""
    l = _em.l; a, b = (np.array(l.interpolate(k).coords[0]) for k in (max(s - 1, 0), min(s + 1, l.length))); t = (b - a) / math.dist(a, b); r = np.array([-t[1], t[0]]); return (a + b) / 2 + r * o, t, r
def _banco(m, p, n, L=2.5, y=None):
    """Banco de toros de pinho: quatro pes, dois bracos, assento e encosto de prancha. 'n' e para onde olha quem se senta."""
    n = np.asarray(n, float) / np.hypot(*n); t = np.array([n[1], -n[0]]); r = Ref(p - t * L / 2, p + t * L / 2, _y(m, p) if y is None else y); s = 1 if r.n @ n > 0 else -1; D = m.chunks[m.cid(*p)]['mobil']; cx = lambda u0, u1, v0, v1, a, b, c: caixa(D, r, u0, u1, v0, v1, min(a * s, b * s), max(a * s, b * s), c, .1, 'fctbed')
    for u in (.12, L - .12): tubo(D, *(r.a + r.t * u - n * .22), r.y - .3, r.y + .88, .075, PINHO2, .1, 7); tubo(D, *(r.a + r.t * u + n * .26), r.y - .3, r.y + .56, .075, PINHO2, .1, 7); cx(u - .05, u + .05, .52, .62, -.25, .36, PINHO)
    cx(0, L, .40, .455, -.08, .30, PINHO); cx(-.06, L + .06, .70, .86, -.16, -.105, PINHO)
def _papeleira(m, p):
    y = _y(m, p); D = m.chunks[m.cid(*p)]['mobil']; tubo(D, *p, y - .3, y + .95, .05, PINHO2, .1, 6); tubo(D, *p, y + .42, y + .9, .21, PINHO, .1, 10); tubo(D, *p, y + .9, y + 1., .23, (.05, .05, .055), .2, 10)
def _candeeiro(m, p, n):
    """Poste quadrado cor de ferrugem com a lanterna inclinada para a rua."""
    y = _y(m, p); D = m.chunks[m.cid(*p)]['mobil']; r = Ref(p - np.array([-n[1], n[0]]) * .07, p + np.array([-n[1], n[0]]) * .07, y); caixa(D, r, 0, .14, -.3, 4.7, -.07, .07, FERRUG, .2, 'fted'); caixa(D, r, -.06, .2, -.3, .1, -.13, .13, (.45, .44, .42), .1, 'fcted'); s = 1 if r.n @ n > 0 else -1; caixa(D, r, -.1, .24, 4.6, 4.92, min(-.1 * s, .5 * s), max(-.1 * s, .5 * s), (.08, .08, .085), .3, 'fctbed'); caixa(D, r, -.06, .2, 4.585, 4.6, min(0, .45 * s), max(0, .45 * s), (.88, .86, .78), .9, 'b')
def _rocha(m, s0, s1, cor, sem):
    """Pele de rocha por cima do talude: quatro filas de placas irregulares que seguem o terreno."""
    g = np.random.default_rng(sem); S = np.arange(s0, s1, 1.7); O = (-3.35, -3.9, -4.7, -5.7, -6.9); F = np.clip(np.minimum(S - s0, s1 - S) / 4, 0, 1); N = []
    for j, o in enumerate(O):
        fila = []
        for i, s in enumerate(S): p, _, r = _em(s, o - (0 if VIAS[2].g.distance(Point(PANO)) > 1 or abs(s - _em.cais) > 19 else 1.9) + g.uniform(-.25, .25) * (j > 0)); fila.append(np.array([p[0], _y(m, p) + (-.25 if j == 0 else F[i] * (g.uniform(.15, .6) if j < 4 else 0) - .12 * (j == 4)), p[1]]))
        N.append(fila)
    for i in range(len(S) - 1):
        r = _em(S[i])[2]; B = m.chunks[m.cid(N[0][i][0], N[0][i][2])]['muro_pedra']
        for a, b in zip(N[:-1], N[1:]):
            for q in ((a[i], a[i + 1], b[i + 1]), (a[i], b[i + 1], b[i])): v = np.cross(q[1] - q[0], q[2] - q[0]); v = v / max(np.linalg.norm(v), 1e-6); v = v if v @ np.array([r[0], .7, r[1]]) > 0 else -v; k = g.uniform(.72, 1.12); face(B, (*q, q[2]), v, (*(c * k for c in cor), 0.), ((q[0][0] + q[0][2], q[0][1]), (q[1][0] + q[1][2], q[1][1]), (q[2][0] + q[2][2], q[2][1]), (q[2][0] + q[2][2], q[2][1])))
def _cais(m):
    """Estrado de tabuas ao comprido da margem, sobre estacas, com dois bancos de costas para a rua e a entrada ao meio."""
    y = _agua(m); r = Ref(P(-LU / 2, 0), P(LU / 2, 0), YD); s = 1 if r.n @ V_ > 0 else -1; B = m.chunks[m.cid(*P(0, LV / 2))]; D = B['mobil']; cx = lambda D, u0, u1, v0, v1, a, b, c, f='fctbed': caixa(D, r, u0, u1, v0, v1, min(a * s, b * s), max(a * s, b * s), c, .1, f); g = np.random.default_rng(17); n = round(LV / .146); w = LV / n
    cx(D, 0, LU, -.05, 0, 0, LV, (.22, .185, .135)); [cx(D, a, b, -.32, -.05, c, d, PINHO2) for a, b, c, d in ((0, LU, LV - .09, LV), (0, LU, 0, .09), (0, .09, 0, LV), (LU - .09, LU, 0, LV))]
    for i in range(n):       # uma tabua a uma, com a junta escura por baixo
        k = g.uniform(.86, 1.1); j = g.uniform(.35, .65) * LU
        for a, b in ((0, j - .004), (j + .004, LU)): cx(B['detalhe'], a, b, 0, .014, i * w + .005, (i + 1) * w - .005, tuple(c * k for c in (.47, .41, .31)), 'c')
    for u in (.35, LU / 2, LU - .35):
        for v in (.5, LV - .35): tubo(D, *P(u - LU / 2, v), y - 1.6, YD - .05, .11, PINHO2, .1, 8)
    for u in (-LU / 2 + 1.27, LU / 2 - 1.27): _banco(m, P(u, .32), V_, 2.4, YD + .01)
    m.log('ribeirinha: cais em (%.1f, %.1f), tabuado a %.2f m; lugar da XF-17 em (%.2f, %.2f), rua a %.2f m' % (*P(0, LV / 2), YD + .014, *MOTA, _y(m, P(0, -.6))))
def exteriores(m, CHAO):
    if not VIAS: return
    _em.l = l = LineString(_tudo()); S = lambda p: l.project(Point(p)); _em.cais = sc = S(PANO); sb = S(BAIXO); empedrado = VIAS[1].L; _cais(m); m.OCUPADO += [TABUADO.buffer(.4)]
    e = VIAS[2].g; vias = shapely.union_all([shapely.ops.substring(l, empedrado + 1, empedrado + VIAS[2].L).buffer(0.01)]); rodas = shapely.union_all([LineString([_em(s, o)[0] for s in np.arange(empedrado + 2, empedrado + VIAS[2].L - 1, 2.)]).buffer(.42, cap_style=2) for o in (-.95, .95)])       # saibro por cima do empedrado, que so fica a vista onde passam as rodas
    fora = shapely.union_all([Point(_em(s, 0)[0]).buffer(3 + 5 * abs(math.sin(s))) for s in np.arange(empedrado + 40, sc + 40, 61.)]); m.drape(shapely.union_all([e.buffer(VIAS[2].w / 2 - .02, cap_style=2), _largo().buffer(-.02)]).difference(rodas.difference(fora)), 'terra', .042)
    for a, b, c, k in ((sb - 6, sb + 34, (.36, .31, .25), 1), (sb + 96, sb + 128, (.34, .30, .25), 2), (empedrado - 20, empedrado + 22, (.33, .31, .25), 3), (S(FOLGAS[3]) - 40, S(FOLGAS[3]) - 8, (.45, .39, .30), 4), (S(FOLGAS[4]) + 6, S(FOLGAS[4]) + 34, (.52, .50, .46), 5), (sc - 9, sc + 26, (.56, .42, .26), 6), (sc + 34, sc + 66, (.36, .31, .24), 7)): _rocha(m, a, b, c, k)
    for s in (sb + 98, S((2700, -2219) + X((0, 0))[0]), S(FOLGAS[4]), S(FOLGAS[5]) - 90): p, _, r = _em(s, -3.05); _banco(m, p, r); _papeleira(m, _em(s + 2.6, -3.0)[0])
    [_candeeiro(m, *_em(s, -3.)[::2]) for s in np.arange(sb + 18, empedrado - 8, 42.)]; _papeleira(m, P(-5.4, -.4))
    for i, s in enumerate(np.arange(sc - 34, sc - 22, 2.4)):       # tabuas que seguram a terra do talude, antes do cais
        a, b = _em(s, -3.05)[0], _em(s + 2.3, -3.05)[0]; q = Ref(a, b, min(_y(m, a), _y(m, b))); D = m.chunks[m.cid(*a)]['mobil']; caixa(D, q, 0, q.L, -.2, .55, -.05, .05, PINHO2, .1, 'ftced'); tubo(D, *a, q.y - .2, q.y + .72, .07, PINHO, .1, 6)
    x0, z0, x1, z1 = *X((2560, -3580))[0], *X((3560, -1250))[0]; m.RIOS = getattr(m, 'RIOS', []) + [[float(v) for v in (x0, z0, x1, z1, _agua(m))]]
def relvados(m): return []
def arvores(m):
    """Fila de arvores e silvas na margem, mata na encosta cortada e na outra margem do rio."""
    if not VIAS: return []
    g = np.random.default_rng(3012); l = _em.l; W = _rio(m).union(BAIA); shapely.prepare(W); perto = ruas.alarga(m, 1.1); casas = m.BU.intersection(l.buffer(250)).buffer(4); sb = l.project(Point(BAIXO)); sc = _em.cais; o = []; cais = Point(P(0, 3)).buffer(13); ja = []
    def poe(p, t, e, d=2.6):
        if W.contains(Point(p)) or perto.contains(Point(p)) or casas.contains(Point(p)) or cais.contains(Point(p)) or any(math.dist(p, q) < d for q in ja[-60:]): return
        ja.append(p); o.append((*p, t, e))
    s = sb - 40
    while s < l.length - 4:       # entre a rua e a agua, sem fechar a vista
        poe(_em(s, g.uniform(3.7, 4.6))[0], 2, g.uniform(.34, .56) if s < sc + 12 else g.uniform(.5, .75)); s += g.uniform(9, 21) if s < sc + 12 else g.uniform(4, 7)
    for s in np.arange(sb - 40, l.length - 2, 5.5): g.random() < .6 and poe(_em(s + g.uniform(-2, 2), g.uniform(3.6, 5.2))[0], 4, g.uniform(.45, .9), 1.6)
    ja.clear()
    for s in np.arange(sb - 70, l.length, 3.4):       # encosta
        d = 5.6 + 34 * g.random() ** 1.25; p = _em(s, -d)[0]; k = g.random(); t = (2 if k < .5 else 4) if d < 10 else 0 if k < .45 else 2 if k < .72 else 1 if k < .84 else 4; poe(p, t, {0: g.uniform(.75, 1.15), 1: g.uniform(.7, 1.05), 2: g.uniform(.5, .95), 4: g.uniform(.9, 1.6)}[t])
    ja.clear(); n = shapely.points(g.uniform(*X((2660, -2860), (3170, -1700)), (9000, 2))); n = n[(shapely.distance(W, n) < 24) & (shapely.distance(W, n) > 1.2) & (shapely.distance(l, n) > 45)]; n = n[~shapely.contains(m.forest, n)]
    for q in n[:420]: d = q.distance(W); k = g.random(); poe((q.x, q.y), 2 if d < 7 or k < .5 else 0 if k < .85 else 4, g.uniform(.6, 1.05), 4.)
    ja.clear(); b = W.buffer(1.4).boundary       # silvas e salgueiros na encosta estreita entre a Inha e a Rua da Ponte
    for k in np.arange(0, b.length, 2.6):
        q = b.interpolate(k); p = np.array(q.coords[0]) + g.uniform(-.8, .8, 2); z = p[1] - X((0, 0))[0][1]; s = l.project(q); c, _, r = _em(s)
        if -1870 < z < -1690 and q.distance(l) > 14 and (p - c) @ r > 0: u = g.random() < .35; poe(tuple(p), 2 if u else 4, g.uniform(.45, .75) if u else g.uniform(1.2, 2.), 2.)
    m.STATS['ribeirinha_arvores'] = len(o); return o
