"""Casa 37 da Rua do Marzido, refeita a partir de tres fotografias do dono do projeto. Chamado por locais.py.
Real: contorno do lote e da casa (Ortofotos 2021 da DGT); vistos nas fotografias: alpendre, cores, portao, muros, rampa, traseiras. Estimado: alturas, medidas das janelas e inclinacao da rampa.
A rua fica em cima e o patio em baixo: da rua ve-se um piso, das traseiras dois. O portao dos carros esta sempre aberto e a rampa e o patio sao o proprio terreno, para o carro la andar sem tocar em nada; o jardim da frente e as faixas junto
aos muros sao lajes, porque a malha do terreno (2 m) nao faz degraus a direito. Teste: --teste=locais marzido."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo, GRANITO, INOX, DESVIO

O = np.array([-256.4, -701.04]) + DESVIO; A = np.array([.5628, -.8266]); F = np.array([-.8266, -.5628])      # canto do portao; A ao longo da rua, para a travessa; F para o fundo do lote
P = lambda f, a: O + F * f + A * a
CIMA, PATIO, BEIRAL = 139.3, 136.3, 142.1       # altitudes: piso de cima, patio e parte de baixo do telhado
F0, F1, A0, A1 = 4.6, 18., 3.9, 19.1            # casa: da frente ao fundo e do lado da rampa ao da travessa
CASA = Polygon([P(F0 - .4, A0 - .4), P(F0 - .4, A1 + .4), P(F1 + .4, A1 + .4), P(F1 + .4, A0 - .4)])
E_, S_, W_, N_ = P(0, 20.33), P(0, 0), P(28.96, -1.13), P(26.95, 22.5); LOTE = Polygon([E_, S_, W_, N_])
AL, FU = 2.5, 2.1                               # fundo do alpendre na frente e do lado da travessa
RAMPA_TOPO, RAMPA_FIM, ARRED = 140.4, 21., 3.
CAL, AZUL, GRENA, CIM, LAJE, FOLHA = (.90, .90, .89), (.36, .40, .47), (.34, .05, .09), (.52, .52, .50), (.78, .77, .73), (.20, .29, .12)
VIDRO, BRANCO = (.10, .12, .14), (.92, .92, .91)

def rampa(f):
    """Altitude da rampa a 'f' metros do portao: a direito, com 3 m arredondados em cada ponta."""
    f = np.asarray(f, float); m = (RAMPA_TOPO - PATIO) / (RAMPA_FIM - ARRED); x = np.clip(f, 0, RAMPA_FIM); g = lambda t: np.where(t < ARRED, t * t / (2 * ARRED), t - ARRED / 2)      # queda acumulada com entrada suave
    return RAMPA_TOPO - m * np.where(x < RAMPA_FIM - ARRED, g(x), (RAMPA_FIM - ARRED) - (RAMPA_FIM - x) ** 2 / (2 * ARRED))
def _eixos(m):
    k = np.nonzero((np.abs(m.X - O[0] + 10) < 40) & (np.abs(m.Z - O[1] + 14) < 40)); d = np.c_[m.X[k], m.Z[k]] - O; return k, d @ F, d @ A
def _leste(f): return 20.33 + (22.5 - 20.33) * f / 26.95      # linha do muro da travessa
def _oeste(f): return -1.13 * f / 28.96                      # linha do muro do vizinho
def relevo(m):
    """Rampa, patio e cova debaixo da casa. As lajes da frente e dos lados tapam os taludes que a malha faz junto aos muros."""
    k, f, a = _eixos(m); h = m.H[k].copy(); h0 = h.copy(); fora = shapely.distance(m.RALL, shapely.points(np.c_[m.X[k], m.Z[k]])) < .3; global RAMPA_TOPO
    RAMPA_TOPO = float(np.median(m.bil(m.H, *np.array([P(e, b) for e in (-1., 0., .5) for b in (.8, 1.6, 2.4)]).T)))      # a rampa comeca a altura do passeio: um degrau ao portao batia por baixo do carro
    ra = (f > .2) & (f <= 20) & (a > _oeste(f) - 2.0) & (a < np.where(f > F0 + .8, A0 + 2.4, A0 + .9)); w = np.clip(f / 4., 0, 1); w = w * w * (3 - 2 * w); y = h0 * (1 - w) + rampa(f) * w; h[ra] = y[ra]      # nos primeiros 4 m passa da inclinacao da rua para a da rampa
    pt = (f > F1 - .6) & (f < 30.4) & (a > _oeste(f) - 2.) & (a < _leste(f) - .9); h[pt] = np.where(a < A0 + 2.5, rampa(f), PATIO)[pt]
    c = (f > F0 + .8) & (f <= F1 - .6) & (a >= A0 + 2.4) & (a < A1 + .6); h[c] = PATIO - .7
    j = (f > 1.6) & (f <= F0 + .8) & (a >= A0 + .9) & (a < _leste(f) - 1.6); h[j] = np.minimum(h0, 138.2)[j]
    l = (f > F0 + .8) & (f <= F1 - .6) & (a >= A1 + .6) & (a < _leste(f) - .9); h[l] = np.minimum(h0, 136.6)[l]
    m.H[k] = np.where(fora, m.H[k], h)
def passeio(): return Polygon([P(-1.85, -1.2), P(-1.85, 20.8), P(-.05, 20.8), P(-.05, -1.2)])
def _hexagonos(m):
    """Passeio em blocos hexagonais de cimento, rente ao chao: a entrada do portao nao pode ter lancil."""
    z = passeio(); R = .21; q = np.arange(6) * math.pi / 3; m.drape(z, 'detalhe', .035, attr=lambda v: (.17, .17, .14, 0)); rng = np.random.default_rng(37)
    for i in range(int(22 / (1.5 * R)) + 1):
        for j in range(-1, int(1.9 / (R * 1.732)) + 1):
            a, f = -1.2 + i * 1.5 * R, -1.85 + (j + .5 * (i % 2)) * R * 1.732; g = Polygon([P(f + (R - .018) * math.sin(t), a + (R - .018) * math.cos(t)) for t in q]).intersection(z); c = rng.uniform(.92, 1.07)
            for h in m.polys(g):
                if h.area > .01: m.drape(h, 'detalhe', .042, attr=lambda v, c=c: (.36 * c, .355 * c, .34 * c, 0))

# ---------------------------------------------------------------- pecas
def _chao(m, p): return float(m.bil(m.H, np.array([p[0]]), np.array([p[1]]))[0])
def _laje(m, pts, ys, cor, saia=0., camada='muro_reboco'):
    """Laje de quatro cantos (f, a) com altitudes proprias e, se for preciso, lados ate 'saia' metros abaixo."""
    q = [P(*p) for p in pts]; c = sum(q) / len(q); B = m.chunks[m.cid(*c)]; v = [(p[0], y, p[1]) for p, y in zip(q, ys)]; e = [math.dist(q[0], p) for p in q]; face(B[camada], v, (0, 1, 0), (*cor, 1 if camada == 'muro_reboco' else 0), ((0, 0), (e[1], 0), (e[1], e[3]), (0, e[3])))
    if saia:
        for i in range(4): a, b = q[i], q[(i + 1) % 4]; n = (a + b) / 2 - c; face(B[camada], [(a[0], ys[i] - saia, a[1]), (b[0], ys[(i + 1) % 4] - saia, b[1]), (b[0], ys[(i + 1) % 4], b[1]), (a[0], ys[i], a[1])], (n[0], 0, n[1]), (*cor, 1 if camada == 'muro_reboco' else 0))
def _iuca(D, p, y, h, rng):
    """Iuca: tronco nu e uma cabeca de folhas direitas e bicudas."""
    x, z = p; tubo(D, x, z, y - .2, y + h, .11, (.36, .29, .21), 0, 6)
    for k in range(34):
        g = k * 2.399; e = rng.uniform(-.55, 1.35); L = rng.uniform(.75, 1.05); d = np.array([math.cos(g) * math.cos(e), math.sin(e), math.sin(g) * math.cos(e)]); l = np.array([-math.sin(g), 0, math.cos(g)]) * .055; b = np.array([x, y + h + .02 * (k % 8), z]); u = b + d * L; c = b + d * L * .35
        for s in (1, -1): face(D, [b - l * .5, c - l, u, c + l], np.cross(l, d) * s, (.17 + .05 * (k % 3), .27 + .04 * (k % 2), .12, 0))
def _sebe(D, a, b, ya, yb, alt, larg, rng):
    """Sebe com o topo irregular, em altitudes dadas (assenta numa laje e nao no terreno)."""
    L = math.dist(a, b); n = max(1, round(L / .6)); t = (b - a) / L; w = np.array([-t[1], t[0]]) * larg / 2; h = alt + rng.uniform(-.12, .12, n + 1); g = 1 + rng.uniform(-.2, .2, n + 1); c = [a + (b - a) * k / n for k in range(n + 1)]; y = np.linspace(ya, yb, n + 1)
    p = lambda k, s, v: (c[k][0] + w[0] * s * g[k], y[k] + v, c[k][1] + w[1] * s * g[k])
    for k in range(n):
        cor = (*(np.array([.12, .165, .075]) * rng.uniform(.88, 1.1)), .3); u0, u1 = L * k / n, L * (k + 1) / n
        for s in (1, -1): face(D, [p(k, s, -.2), p(k + 1, s, -.2), p(k + 1, s * .75, h[k + 1]), p(k, s * .75, h[k])], (w[0] * s, .12, w[1] * s), cor, ((u0, 0), (u1, 0), (u1, alt), (u0, alt)))
        face(D, [p(k, .75, h[k]), p(k + 1, .75, h[k + 1]), p(k + 1, -.75, h[k + 1]), p(k, -.75, h[k])], (0, 1, 0), cor, ((u0, 0), (u1, 0), (u1, larg), (u0, larg)))
    for k, s in ((0, -1), (n, 1)): face(D, [p(k, -1, -.2), p(k, 1, -.2), p(k, .75, h[k]), p(k, -.75, h[k])], (t[0] * s, 0, t[1] * s), (.24, .31, .15, .3))
def _pilar(m, p, y0, y1, l=.24):
    B = m.chunks[m.cid(*p)]['muro_reboco']; r = Ref(p - A * l, p + A * l, y0); caixa(B, r, 0, 2 * l, 0, y1 - y0, -l, l, (.60, .58, .54), 1, 'fted'); caixa(B, r, -.05, 2 * l + .05, y1 - y0, y1 - y0 + .07, -l - .05, l + .05, (.70, .68, .64), 1)
def _portao(D, r, u0, u1, v0, v1):
    """Folha branca de barras verticais juntas, com travessas por tras."""
    for v in (v0 + .12, v1 - .22): caixa(D, r, u0, u1, v, v + .07, -.05, -.01, BRANCO, .1)
    n = max(2, round((u1 - u0) / .12))
    for k in range(n): u = u0 + (u1 - u0) * k / n; caixa(D, r, u + .01, u + (u1 - u0) / n - .025, v0, v1, -.01, .03, BRANCO, .1, 'fted')
def _ar(D, r, u, v):
    """Aparelho de ar condicionado com a grelha da ventoinha."""
    caixa(D, r, u, u + .86, v, v + .60, .12, .44, (.86, .86, .83), .1); caixa(D, r, u + .05, u + .12, v - .1, v, 0, .40, (.70, .70, .68), .1); caixa(D, r, u + .74, u + .81, v - .1, v, 0, .40, (.70, .70, .68), .1)
    k = np.arange(8) * math.pi / 4 + .39; q = [r.p(u + .33 + .23 * math.cos(g), v + .30 + .23 * math.sin(g), .447) for g in k]
    face(D, q[:4], r.d3(0, 0, 1), (.16, .16, .17, .1))
    face(D, [q[0], q[3], q[4], q[7]], r.d3(0, 0, 1), (.16, .16, .17, .1)); face(D, [q[4], q[5], q[6], q[7]], r.d3(0, 0, 1), (.16, .16, .17, .1)); caixa(D, r, u + .29, u + .37, v + .26, v + .34, .447, .455, (.80, .80, .78), .1, 'f')

def _caixilho(D, r, u, v, w, h):
    """Aro branco de uma janela de duas folhas."""
    for a, b, c, d in ((0, w, 0, .07), (0, w, h - .07, h), (0, .07, 0, h), (w - .07, w, 0, h), (w / 2 - .045, w / 2 + .045, 0, h)): caixa(D, r, u + a, u + b, v + c, v + d, .05, .085, BRANCO, .1, 'fcbed')

# ---------------------------------------------------------------- a casa
def casa(m, B, tel):
    from locais import janela, porta, arco
    import shapely.geometry.polygon as sp
    D = B['detalhe']; base = PATIO - .9; c = lambda f0, f1, a0, a1: np.array(sp.orient(Polygon([P(f0, a0), P(f0, a1), P(f1, a1), P(f1, a0)]), -1).exterior.coords)[:-1]; tel = np.array([.29, .265, .245])
    tudo = c(F0, F1, A0, A1); m.wall_ring(B, 'muro_reboco', tudo, base, CIMA, CAL, .1, base); m.wall_ring(B, 'muro_reboco', c(F0 + AL, F1, A0, A1 - FU), CIMA, BEIRAL, CAL, .1, CIMA)
    mr = sp.orient(Polygon(tudo), -1); m.gable(B, mr, mr, BEIRAL, .36, .75, tel, .3, CAL, CIMA, 'muro_reboco', .1)
    laje = lambda pts, y, cor, cima: face(D, [(p[0], y, p[1]) for p in pts], (0, 1 if cima else -1, 0), (*cor, 0))
    laje(tudo, CIMA + .005, LAJE, True); laje(tudo, BEIRAL - .02, CAL, False)
    W, L = A1 - A0, F1 - F0; fr = Ref(P(F0, A0), P(F0, A1), CIMA); no = Ref(P(F0, A1), P(F1, A1), CIMA); su = Ref(P(F1, A0), P(F0, A0), CIMA); tr = Ref(P(F1, A1), P(F1, A0), CIMA); alt = BEIRAL - CIMA; T = lambda u, w=0.: W - u - w      # nas traseiras conta-se a partir do canto da rampa
    # beirado branco largo e caleiras
    for r, w in ((fr, W), (tr, W)): caixa(D, r, -.75, w + .75, alt - .33, alt - .05, .72, .86, (.93, .93, .92), .1, 'fcbed'); caixa(D, r, -.75, w + .75, alt - .10, alt + .0, .86, .97, (.62, .66, .65), .4, 'fcbed')
    # alpendre: colunas brancas e arcos cinzento-azulados virados a rua e a travessa
    def arcada(r, u0, u1, n):
        b = (u1 - u0) / n
        for k in range(n + 1): u = min(max(u0 + k * b, u0 + .13), u1 - .13); q = r.p(u, 0, -.13); tubo(D, q[0], q[2], CIMA, CIMA + 2.1, .13, BRANCO, .1, 10)
        for k in range(n): arco(D, r, u0 + k * b, u0 + (k + 1) * b, 2.0, alt, AZUL, sobe=.42)
    arcada(fr, 0, W, 3); arcada(no, 0, L * .62, 2); caixa(D, no, L * .62, L, 0, alt, -FU, 0, CAL, 0, 'fed')
    h = (L / 2 + .75) * .36 - .75 * .36 - .06; tri = np.array([no.p(0, alt, .02), no.p(L, alt, .02), no.p(L / 2, alt + h, .02)]); n3 = np.array([no.n[0], 0, no.n[1]]); D.add(tri, n3, ((0, 0), (1, 0), (.5, 1)), 0, (*AZUL, 0), [0, 1, 2] if np.cross(tri[2] - tri[0], tri[1] - tri[0]) @ n3 > 0 else [0, 2, 1])
    # parede de dentro do alpendre: branca com persianas de moldura em granito na frente, bordeaux do lado da travessa
    f2 = Ref(P(F0 + AL, A0), P(F0 + AL, A1 - FU), CIMA)
    for u, v, w, h_ in ((1.0, .75, 1.7, 1.45), (4.6, .05, 2.0, 2.15), (9.2, .05, 2.0, 2.15)): janela(D, f2, u, v, w, h_, 'persiana', GRANITO)
    n2 = Ref(P(F0 + AL, A1 - FU), P(F1, A1 - FU), CIMA); g = L * .62 - AL; caixa(D, n2, 0, g, 0, alt - .02, 0, .02, GRENA, 0, 'f'); caixa(D, f2, W - FU - .9, W - FU, 0, alt - .02, 0, .02, GRENA, 0, 'fd')
    janela(D, n2, 1.1, .05, 1.5, 2.15, 'vidro', BRANCO); [caixa(D, n2, 1.1 + x, 1.12 + x, .1, 2.15, .06, .07, BRANCO, .1, 'f') for x in (.36, .75, 1.12)]; [caixa(D, n2, 1.1, 2.6, v, v + .03, .06, .07, BRANCO, .1, 'f') for v in (.75, 1.45)]; janela(D, n2, 3.6, .9, 1.1, 1.2, 'persiana', BRANCO)
    # varanda com grade do lado da travessa
    for v in (.18, .42, .66, .92): caixa(D, no, .25, L * .62 - .1, v, v + .035, -.10, -.06, (.80, .81, .82), .6, 'ftcb')
    for u in np.arange(.25, L * .62, 1.35): caixa(D, no, u, u + .05, 0, .95, -.11, -.05, (.80, .81, .82), .6, 'fted')
    # empena da rampa
    janela(D, su, 1.8, .85, 1.7, 1.25, 'vidro', GRANITO); janela(D, su, 6.8, .95, .7, 1.1, 'vidro', GRANITO); janela(D, su, 9.6, .95, .95, 1.1, 'vidro', GRANITO); [_caixilho(D, su, *q) for q in ((1.8, .85, 1.7, 1.25), (6.8, .95, .7, 1.1), (9.6, .95, .95, 1.1))]; caixa(D, su, L - .9, L - .1, 0, 2.1, .0, .03, (.30, .30, .31), 0, 'f')
    # traseiras, dois pisos: medidas a contar do canto da rampa
    for u, v, w, h_, tp in ((4.7, 1.0, .95, 1.05, 'vidro'), (6.9, .85, 1.5, 1.25, 'vidro'), (9.6, .95, 1.2, 1.05, 'vidro'), (6.9, -2.1, 1.5, 1.25, 'persiana'), (9.8, -1.75, .8, .85, 'persiana')):
        janela(D, tr, T(u, w), v, w, h_, tp, GRANITO)
        if tp == 'vidro': _caixilho(D, tr, T(u, w), v, w, h_)
    for u, v in ((3.0, 1.55), (5.95, 1.35), (13.2, 1.35)): _ar(D, tr, T(u, .86), v)
    u = T(1.5, 2.7); z = PATIO - CIMA; caixa(D, tr, u - .17, u + 2.87, z, z + 2.42, 0, .05, GRANITO, 0, 'fced')
    for k in range(3): caixa(D, tr, u + .9 * k, u + .9 * (k + 1), z + .03, z + 2.25, .05, .08, BRANCO, .1, 'fced'); caixa(D, tr, u + .9 * k + .13, u + .9 * (k + 1) - .13, z + .28, z + 2.12, .08, .086, VIDRO, .9, 'f')
    caixa(D, tr, u + .1, u + 1.2, z + .01, z + .05, .15, .75, (.06, .06, .06), 0, 'fced')
    for r, u in ((tr, W - .34), (su, 0)): caixa(D, r, u, u + .34, base - CIMA, alt, 0, .03, (.63, .59, .52), 0, 'fed')       # cunhal de granito
    for a_ in (.62, W - .15):
        q = tr.p(T(a_), 0, .12); tubo(D, q[0], q[2], PATIO - .1, BEIRAL - .75, .055, (.56, .61, .62), .4, 8); g0, g1 = np.array(tr.p(T(a_), alt - .75, .12)), np.array(tr.p(T(a_), alt - .12, .88))
        for s in (1, -1): e = np.array([A[0], 0, A[1]]) * .05; face(D, [g0 - e, g0 + e, g1 + e, g1 - e], np.array([F[0], -1, F[1]]) * s, (.56, .61, .62, .3))
    caixa(D, tr, T(5.6), T(5.5), -.85, -.72, 0, .1, (.05, .05, .05), .1)
    # chamine larga cinzenta, com remate de telha
    q = P(8.0, 7.6); r = Ref(q - A * .65, q + A * .65, BEIRAL); caixa(D, r, 0, 1.3, .7, 2.95, -.45, .45, (.40, .44, .52), 0, 'fted'); caixa(D, r, -.10, 1.4, 2.95, 3.05, -.55, .55, (.75, .75, .73), 0); caixa(D, r, .06, 1.24, 3.05, 3.25, -.39, .39, (.10, .10, .10), 0, 'fted')
    ap = r.p(.65, 3.72, 0); k = [r.p(-.2, 3.25, .65), r.p(1.5, 3.25, .65), r.p(1.5, 3.25, -.65), r.p(-.2, 3.25, -.65)]
    for i in range(4): a, b = np.array(k[i]), np.array(k[(i + 1) % 4]); n = (a + b) / 2 - np.array([ap[0], a[1], ap[2]]); v = np.array([a, b, ap]); n = n / np.linalg.norm(n) + [0, .9, 0]; D.add(v, n / np.linalg.norm(n), ((0, 0), (1, 0), (.5, 1)), 0, (.30, .22, .18, 0), [0, 1, 2] if np.cross(v[2] - v[0], v[1] - v[0]) @ n > 0 else [0, 2, 1])
    face(D, k, (0, -1, 0), (.2, .15, .13, 0))
    # antena
    q = P(12.5, 14.); y = BEIRAL + 1.9; tubo(D, *q, y, y + 2.1, .018, INOX, .6, 5); r = Ref(q - F * .5, q + F * .5, y + 2.0); caixa(D, r, 0, 1., 0, .02, -.01, .01, INOX, .6, 'fcbt'); [caixa(D, r, u, u + .015, 0, .015, -w, w, INOX, .6, 'fcbt') for u, w in ((.05, .16), (.3, .2), (.55, .24), (.85, .3))]

# ---------------------------------------------------------------- muros, portoes, rampa e patio
def exteriores(m):
    from gassamar import murete
    from referencias import _placa
    import locais
    relevo(m); rng = np.random.default_rng(37); Dt = lambda p: m.chunks[m.cid(*p)]['detalhe']; y = lambda f, a: _chao(m, P(f, a))
    # rampa e patio em cimento gasto
    cor = lambda c: lambda v: (*c, 0); ramp = Polygon([P(-.05, .05), P(-.05, 4.85), P(F0 - .3, 4.85), P(F0 - .3, A0), P(18.7, A0), P(18.7, _oeste(18.7)), P(0, 0)]); fundo = 28.2
    pat = Polygon([P(18.7, _oeste(18.7)), P(18.7, 5), P(F1, 5), P(F1, 15.5), P(fundo, 14.), P(fundo, _oeste(fundo))]); m.drape(ramp, 'detalhe', .04, attr=cor((.27, .255, .235))); m.drape(pat, 'detalhe', .04, attr=cor((.29, .275, .25)))
    for k in range(44):       # manchas de cimento mais novo e mais gasto
        f, a = (rng.uniform(1, 18), rng.uniform(.4, 3.4)) if k < 9 else (rng.uniform(18.6, 27.6), rng.uniform(.2, 13)); g = rng.uniform(.5, 1.5); t = np.arange(9) * 2 * math.pi / 9; q = Polygon([P(f + g * math.cos(i) * rng.uniform(.6, 1.2) * (1.8 if k < 9 else 1), a + g * math.sin(i) * rng.uniform(.4, 1.1)) for i in t]).buffer(0).intersection(ramp if k < 9 else pat); u = rng.uniform(-.035, .035)
        for h in m.polys(q): m.drape(h, 'detalhe', .046, attr=cor((.29 + u, .278 + u, .255 + u * .9)))
    m.drape(Polygon([P(F1, 15.5), P(fundo, 14.), P(fundo, _leste(fundo) - .6), P(F1, _leste(F1) - .6)]), 'detalhe', .045, attr=cor((.15, .18, .10))); m.drape(Polygon([P(F1, 4.2), P(F1, 15.6), P(F1 + .85, 15.6), P(F1 + .85, 4.2)]), 'detalhe', .052, attr=cor((.55, .54, .51)))
    m.OCUPADO.append(LOTE.buffer(.6))
    a0, a1 = P(18.95, _oeste(19) + .15), P(18.95, A0 + .3)       # grelha de escoamento ao fundo da rampa
    m.drape(LineString([a0, a1]).buffer(.30, cap_style=2), 'detalhe', .05, attr=cor((.60, .59, .56))); m.drape(LineString([a0, a1]).buffer(.13, cap_style=2), 'detalhe', .058, attr=cor((.05, .05, .05))); n = int(math.dist(a0, a1) / .09)
    for k in range(n): q = a0 + (a1 - a0) * (k + .5) / n; m.drape(LineString([q - F * .12, q + F * .12]).buffer(.018, cap_style=2), 'detalhe', .064, attr=cor((.30, .30, .31)))
    # jardim da frente: laje escura com cicas, ao nivel do alpendre
    Y = lambda a: float(np.interp(a, (5, 9, 20), (139.55, 139.2, 139.05)))
    for u, v in ((5.0, 9.), (9., 14.), (14., 18.4)): _laje(m, [(.1, u), (.1, v), (F0, v), (F0, u)], [Y(u), Y(v), Y(v), Y(u)], (.21, .22, .24), 1.6 if u == 5. else 0)
    for a in (7.2, 9.4, 11.6, 13.8): _laje(m, [(.35, a), (.35, a + .16), (F0 - .3, a + .16), (F0 - .3, a)], [Y(a) + .008] * 4, CAL, camada='detalhe')
    for f, a, s in ((2.2, 6.6, 1.15), (1.9, 15.2, 1.3)): q = P(f, a); locais.cica(Dt(q), *q, Y(a), s)
    for f, a in ((F0 + .5, 8.6), (F0 + .5, 13.9)): q = P(f, a); tubo(Dt(q), *q, CIMA, CIMA + .42, .16, (.74, .70, .62), 0, 8); locais.cica(Dt(q), *q, CIMA + .3, .35)
    # muro branco da rua, a descer em diagonal
    topo = lambda a: float(np.interp(a, (5, 18.4), (141.25, 139.75)))
    for u, v in zip(np.linspace(5.1, 18.3, 7)[:-1], np.linspace(5.1, 18.3, 7)[1:]): p, q = P(0, u), P(0, v); murete(m, p, q, min(_chao(m, p), _chao(m, q)) - .8, topo(u), topo(v), CAL, .2); r = [P(-.14, u), P(-.14, v), P(.14, v), P(.14, u)]; face(Dt(p), [(c[0], topo(w) + .03, c[1]) for c, w in zip(r, (u, v, v, u))], (0, 1, 0), (.72, .71, .68, 0))
    _hexagonos(m)
    # portao dos carros, sempre aberto: a folha recolhida atras do muro
    for a in (.05, 5.0): _pilar(m, P(0, a), y(-.4, a) - .6, max(y(-.4, a), RAMPA_TOPO) + 1.95)
    q = Ref(P(.42, 5.35), P(.42, 9.6), 139.6); _portao(m.chunks[m.cid(*P(.3, 7))]['detalhe'], q, 0, 4.25, .02, 1.95)
    r = Ref(P(-.25, 4.76), P(-.25, 5.24), RAMPA_TOPO); D = Dt(P(0, 5)); caixa(D, r, .15, .33, 1.30, 1.52, 0, .05, (.07, .07, .08), .2); caixa(D, r, .20, .28, 1.42, 1.48, .05, .055, (.45, .47, .50), .4, 'f'); _placa(m, *r.p(.24, 1.72, .03), r.n, .26, .17, '37', (.60, .58, .54), (.05, .05, .05))
    # canto: portao de pessoas entre dois pilares de granito
    yc = y(-.5, 19.4); [_pilar(m, P(0, a), yc - .9, yc + 2.55, .26) for a in (18.55, 20.2)]; r = Ref(P(-.02, 18.85), P(-.02, 19.92), yc); _portao(Dt(P(0, 19.4)), r, 0, 1.07, .12, 2.15); caixa(m.chunks[m.cid(*P(0, 19.4))]['muro_reboco'], r, -.05, 1.12, -.8, .12, -.3, .1, CIM, 1, 'ftc'); r = Ref(P(-.28, 18.3), P(-.28, 18.8), yc); caixa(Dt(P(0, 18.5)), r, .16, .34, 1.45, 1.75, 0, .04, (.07, .07, .08), .2)
    for i, a in enumerate((15.9, 17.0)): r = Ref(P(-.1, a), P(-.1, a + .85), y(-.4, a + .4)); caixa(Dt(P(0, a)), r, .1, .1 + (.55 if i == 0 else .8), .75, 1.35, 0, .025, (.80, .77, .68), .1, 'fcbed')
    # muro da travessa em cimento, em degraus, com sebe por cima
    LN = math.dist(E_, N_); t = (N_ - E_) / LN; fo = np.array([t[1], -t[0]]); fo = fo if fo @ A > 0 else -fo; passos = ((.35, 7.6, 139.75, 139.65), (7.6, 12.6, 139.05, 138.85), (12.6, 16.8, 138.35, 138.15), (16.8, 21., 137.85, 137.7), (21., LN, 137.45, 137.3))
    for s0, s1, h0, h1 in passos:
        p, q = E_ + t * s0, E_ + t * s1; k = max(1, round((s1 - s0) / 3))
        for i in range(k): a, b = p + (q - p) * i / k, p + (q - p) * (i + 1) / k; g0, g1 = h0 + (h1 - h0) * i / k, h0 + (h1 - h0) * (i + 1) / k; murete(m, a, b, min(_chao(m, a + fo), _chao(m, b + fo), _chao(m, a), _chao(m, b)) - 1., g0, g1, CIM, .22)
        for s in (1, -1): d = fo * .15; face(Dt(p), [((p + d * w)[0], h + .02, (p + d * w)[1]) for p, h, w in ((p, h0, 1), (q, h1, 1), (q, h1, -1), (p, h0, -1))], (0, s, 0), (.60, .60, .58, 0))
        f0, f1 = [float((x - O) @ F) for x in (p, q)]; al = lambda f: _leste(f) - .1
        if f0 < F1: f1_ = min(f1, F1); z0, z1 = (max(h0 - .4, PATIO), max(h1 - .4, PATIO)); lo = 18.3 if f0 < F0 else A1; _laje(m, [(max(f0, .15), lo), (max(f0, .15), al(f0)), (f1_, al(f1_)), (f1_, A1 if f1_ > F0 else lo)], [z0, z0, z1, z1], (.13, .16, .09), 2.2 if f1 >= F1 else 0)
        if s0 < 20: _sebe(Dt(p), p + t * .35 - fo * .55, q - t * .1 - fo * .55, h0 - .3, h1 - .3, rng.uniform(.8, 1.0), .75, rng)
    for i, (s, w, h, v) in enumerate(((3.0, .5, .55, 1.45), (3.75, .42, .85, 1.5), (4.0, .28, .16, 1.15))): p = E_ + t * s + fo * .115; q = E_ + t * (s + w) + fo * .115; r = Ref(p, q, _chao(m, p + fo * .5)); r = r if r.n @ fo > 0 else Ref(q, p, r.y); caixa(Dt(p), r, 0, w, v, v + h, 0, .03, (.88, .88, .86), .1, 'fcbed')
    for s, d, h in ((6.6, 1.1, 2.5), (7.5, 1.5, 1.8), (8.4, 1.0, 2.9), (9.6, 1.4, 2.2), (10.3, .9, 2.6)): q = E_ + t * s - fo * d; _iuca(Dt(q), q, 139. if s < 7.6 else 138.5, h, rng)
    q = E_ + t * 2.1 + fo * .42; yb = _chao(m, q); r = Ref(q - t * .15, q + t * .15, yb); B = m.chunks[m.cid(*q)]['muro_reboco']; caixa(B, r, 0, .3, -.4, 4.2, -.11, .11, (.34, .32, .29), 1, 'fted'); caixa(B, r, .05, .25, 4.2, 8.6, -.08, .08, (.34, .32, .29), 1, 'ftced')       # poste de eletricidade
    # muros do vizinho e do fundo: seguram a terra que ficou mais alta; a laje por tras tapa o talude
    def segura(p, q, dentro, corte):
        k = max(1, round(math.dist(p, q) / 3.2))
        for i in range(k):
            a, b = p + (q - p) * i / k, p + (q - p) * (i + 1) / k; h = [max(_chao(m, c - dentro * 4.6), _chao(m, c) + 1.1) for c in (a, b)]; murete(m, a, b, min(_chao(m, a), _chao(m, b)) - .6, h[0] + .35, h[1] + .35, corte, .22); e, g = a - dentro * 4.6, b - dentro * 4.6
            face(m.chunks[m.cid(*a)]['muro_reboco'], [(a[0], h[0], a[1]), (b[0], h[1], b[1]), (g[0], _chao(m, g) + .03, g[1]), (e[0], _chao(m, e) + .03, e[1])], (0, 1, 0), (.16, .20, .10, 1))
    segura(P(.35, 0), W_, A, (.80, .80, .78)); segura(W_, N_ + (W_ - N_) * .02, -F, (.66, .65, .62))
    s0, s1 = P(27.9, _oeste(28) + .9), P(26.0, _leste(26) - .8); _sebe(Dt(s0), s0, s1, PATIO, PATIO, 1.5, .8, rng)       # sebe ao fundo do patio
