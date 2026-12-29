"""Travessa do Larvao: casa 74, a casa terrea ao lado, o muro com pontas de lanca, o quintal e os dois anexos a seguir. Chamado por bairros.py.
Real, medido nas Ortofotos 2021 da DGT: contornos dos telhados, chamine, muros, entrada dos carros, patio e largura da travessa. Visto em fotografias do dono do projeto e no local: cores, portadas, varanda com a grade de trapezios,
escada, estores, candeeiros, gradeamento, portoes, caixa do contador e o terreno por cuidar em frente. Estimado: alturas, medidas dos vaos e o lado de tras. O modelo do terreno punha a casa tres metros acima da rua, porque apanhava os pinheiros: 'relevo' poe-na a altura certa."""
import math
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from ruas import Ref, caixa, face, tubo, cumeeira, GRANITO, INOX
from referencias import X, _placa, dentro
from gassamar import murete, rede
from bar75 import _y, _cor, VIDRO

O = X((-1310.46, 203.4))[0]; E = np.array([.995, .0999]); S = np.array([-.0999, .995])      # canto noroeste do telhado; E para o fundo do lote, S ao longo da frente, para sul
P = lambda f, a: O + E * f + S * a
F0, F1, A0, A1 = 1.3, 13.6, .9, 10.25; TF, TA = 14., 11.15; RCH, ANDAR, BEIRA, INCL = 204.38, 2.85, 5.62, .46       # paredes, telhado, altitude do res-do-chao, piso de cima e topo das paredes
CASA = Polygon([P(F0, A0), P(F0, A1), P(F1, A1), P(F1, A0)])
OB = X((-1312.8, 197.15))[0]; SB = np.array([-.1585, .9874]); EB = np.array([.9874, .1585]); Q = lambda f, a: OB + EB * f + SB * a      # casa terrea: centro, eixo comprido para sul
BX, BA, BCH, BALT = 3.1, 5.3, 204.92, 2.62; BAIXA = Polygon([Q(-BX, -BA), Q(-BX, BA), Q(BX, BA), Q(BX, -BA)])
# ---- muros e zonas
MURO = X((-1319.75, 204.5), (-1320.35, 210.5), (-1321.15, 217), (-1321.95, 223), (-1322.75, 229.2)); PILAR = X((-1320.95, 203.25))[0]       # muro da rua, do portao pequeno ao dos carros; PILAR: o outro lado do portao pequeno
MURO_S = X((-1322.95, 232.9), (-1314, 227.6), (-1304.9, 222.2), (-1297.6, 214.9)); SOCALCO = X((-1311.95, 204.7), (-1312.95, 214.2), (-1314.6, 224.2))
FUNDO = X((-1296.2, 214.8), (-1295.3, 190.4), (-1309.2, 189.6), (-1316.6, 187.4)); VED = X((-1316.6, 187.4), (-1318.4, 195.2), (-1320.3, 202.6))      # limite de tras e vedacao do terreno por cuidar
LOTE = Polygon([*MURO, *MURO_S, *FUNDO, *VED[1:], PILAR]); HORTA = Polygon([*MURO, *SOCALCO[::-1]]); ENTRADA = Polygon([MURO[-1], *MURO_S[:3], P(13.4, 11.6), P(5.0, 15.5), X((-1314.2, 224.3))[0]])
RELVA = Polygon([SOCALCO[1], SOCALCO[2], P(4.9, 15.4), P(4.9, 11.2), P(1.2, 11.2)]); TRAS = Polygon([P(F0, .2), P(F1 + .4, .2), *FUNDO[1:3], Q(BX + .8, -BA), Q(BX + .8, BA)])
MATO = Polygon([*VED, *X((-1321.6, 201.2), (-1325.4, 195.6), (-1330.2, 189.3), (-1329.6, 188.2), (-1321.2, 185.))])
GAR = Polygon(X((-1340.5, 177.1), (-1335.6, 183.2), (-1332.6, 180.6), (-1328.8, 180.4), (-1328.8, 179.3))); GF = X((-1340.5, 177.1), (-1335.6, 183.2)); GCH, GALT = 200.55, 3.15
BAR = Polygon(X((-1331.7, 181.5), (-1329.9, 188.), (-1321.4, 184.7), (-1327.5, 181.2))); ESP = X((-1335.2, 183.6), (-1330.1, 188.8)); LAJE_T = Polygon([*ESP, *X((-1329.9, 188.), (-1331.7, 181.5), (-1332.6, 180.6))]); TERR = 202.75
NOMES = ('larvao_74', 'larvao_t', 'larvao_g', 'larvao_b')
CAL, BRANCO, VELHO, CINZ = (.93, .92, .87), (.92, .92, .90), (.80, .79, .75), (.50, .49, .46); PORTADA, FERRUGEM, TELHA, TELHA_B, CAP = (.20, .135, .11), (.29, .19, .155), np.array([.40, .31, .27]), np.array([.46, .335, .275]), (.56, .54, .50)
EIXO = [(171.6, None), (181, -1340.8), (190, -1334.), (195.5, -1329.2), (200, -1325.4), (205, -1323.7), (213, -1323.9), (221, -1324.7), (230, -1325.7), (237.2, None)]      # eixo da travessa medido na ortofoto: (z, x)

def feito(m): return dentro(m, LOTE.union(GAR).buffer(20))
def _rua(m, roads=None): return min((r for r in (roads or m.roads) if r.name == 'Travessa do Larvão'), key=lambda r: r.g.distance(Point(MURO[1])))
def _yr(m, p): r = _rua(m); return float(np.interp(r.g.project(Point(p)), r.t, r.h))      # altitude da rua em frente a p
def estradas(m, roads):
    if not feito(m): return
    r = _rua(m, roads); z = r.xz[:, 1] - X((0, 0))[0, 1]; k = [(a, np.interp(a, z, r.xz[:, 0]) if b is None else X((b, 0))[0, 0]) for a, b in EIXO] if z[-1] > z[0] else None
    if k is None: raise ValueError('larvao: sentido da travessa')
    a, b = np.array(k).T; s = np.zeros_like(r.xz); i = (z > a[0]) & (z < a[-1]); s[i, 0] = np.interp(z[i], a, b) - r.xz[i, 0]; s[[0, -1]] = 0; m.locais._mexe(r, s); r.w = r.wantes = 5.2
def pavimento(m): pass
def passeios(m): return Polygon()
def limpo(): return shapely.union_all([LOTE, MATO, GAR, LAJE_T, BAR]).buffer(1.3)
def relvados(m): return [RELVA.difference(CASA), TRAS, HORTA.buffer(-.3)] if feito(m) else []
def mato(m): return [MATO] if feito(m) else []      # erva alta, por cima do que a fotografia aerea mostrava
def edificios(m, bld):
    if feito(m): m.centro.troca(m, bld, shapely.union_all([CASA, BAIXA, GAR, BAR]), ((CASA, NOMES[0], (150, 98, 80)), (BAIXA, NOMES[1], (150, 92, 74)), (GAR, NOMES[2], (150, 150, 148)), (BAR, NOMES[3], (130, 90, 74))))
def _quintal(p):
    """Altitude do patio da casa terrea: em cima junto ao anexo de tras, em baixo ao pe do portao."""
    return np.interp((np.asarray(p) - OB) @ SB, (-6, 0, 5.4, 8), (204.75, 204.25, 203.55, 203.45))
def relevo(m):
    if not feito(m): return
    z = shapely.union_all([LOTE, MATO, LAJE_T, BAR, GAR]); V = 9.; x0, z0, x1, z1 = z.buffer(V + 2).bounds; s = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]
    p = np.c_[m.X[s].ravel(), m.Z[s].ravel()]; pt = shapely.points(p); h0 = m.H[s].ravel().copy(); h = h0.copy(); d = lambda g: shapely.distance(g, pt); r = _rua(m); yr = np.interp(shapely.line_locate_point(r.g, pt), r.t, r.h); via = d(m.RALL) < .3; muro = d(LineString(MURO))
    alvo = np.full(len(p), RCH - .10); dl = d(LOTE)      # patamar da casa, relvado e entrada
    e = d(ENTRADA) < .01; u = np.clip((p[:, 0] - MURO[-1][0]) / 9, 0, 1); alvo[e] = (yr + .02 + (RCH - .08 - yr) * u * u * (3 - 2 * u))[e]
    y = d(shapely.union_all([BAIXA.buffer(.9), Polygon([*VED, PILAR, MURO[0], SOCALCO[0], Q(-BX, BA), Q(-BX, -BA)])])) < .01; alvo[y] = _quintal(p)[y]; t = d(TRAS) < .01; alvo[t] = RCH + .10
    c = d(HORTA) < .01; alvo[c] = np.where(muro < 1.6, yr + .05, np.minimum(yr + .75, RCH - .45))[c]
    q = d(MATO) < .01; b = d(LineString(MATO.exterior.coords[2:6])); alvo[q] = (yr + .25 + np.clip(b / 4.5, 0, 1) * np.interp(p[:, 1] - X((0, 0))[0, 1], (186, 201), (2.0, 1.1)))[q]
    te = d(LAJE_T.union(BAR)) < .8; alvo[te] = np.where(d(LineString(ESP)) < 1.4, yr, TERR - .12)[te]; g = d(GAR) < .8; alvo[g] = GCH - .25
    dz = d(z); dono = shapely.shortest_line(pt, z); perto = shapely.get_coordinates(shapely.get_point(dono, 1)); fora = dz > 0
    # em volta passa aos poucos para o relevo de sempre; do lado da casa 36 o terreno fica em cima, seguro pelo muro
    k = np.where(shapely.distance(LineString(MURO_S), pt) < 9, np.where(dz < 1.2, 0., 1.), np.clip(dz / V, 0, 1)); k = k * k * (3 - 2 * k); base = np.interp(perto[:, 1] - X((0, 0))[0, 1], (178, 188, 200, 215), (202.5, 204.4, 204.4, RCH)); sul = shapely.distance(LineString(MURO_S), pt) < 1.4; base[sul] = np.interp(perto[sul, 0], (MURO_S[0][0], MURO_S[1][0]), (_yr(m, MURO_S[0]), RCH - .1))
    h = np.where(fora, base + (h0 - base) * k, alvo); lado_de_la = np.array([(np.array(r.g.interpolate(r.g.project(Point(q))).coords[0]) - q) @ E < 0 for q in p]); h = np.where(via | (lado_de_la & fora), h0, h)
    m.H[s] = h.reshape(m.H[s].shape)

# ---------------------------------------------------------------- pecas
def casa(m, g, qual): {'larvao_74': _casa, 'larvao_t': _terrea, 'larvao_g': _garagem, 'larvao_b': _barraco}[qual](m, m.chunks[m.cid(*g.centroid.coords[0])])
def _agua(m, B, pts, ys, cor, sem=.3): v = np.array(pts); m._roof(B['telhado'], v, np.array(ys, float), np.array([0, 1, 2, 0, 2, 3] if len(v) == 4 else [0, 1, 2]), cor, sem)
def _v(p, y): return (p[0], y, p[1])
def _barra(D, p, q, w, n, cor, br=.2):
    """Barra chata entre dois pontos no espaco, com w de largura, vista dos dois lados; n e a direcao para onde olha."""
    p, q, n = (np.asarray(c, float) for c in (p, q, n)); d = np.cross(q - p, n); d *= w / 2 / (np.linalg.norm(d) + 1e-9)
    for s in (1, -1): face(D, [p - d, q - d, q + d, p + d], n * s, (*cor, br))
def _grade(D, a, b, ya, yb, h=.92, passo=.31):
    """Guarda branca da varanda: corrimao, travessa de baixo e duas filas de trapezios, como nas fotografias. Serve tambem para a escada (ya e yb diferentes)."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = math.dist(a, b); t = (b - a) / L; n = np.array([-t[1], 0, t[0]]); C = lambda u, v: _v(a + t * u, ya + (yb - ya) * u / L + v)
    _barra(D, C(0, h), C(L, h), .05, n, (.55, .56, .56), .4); _barra(D, C(0, h + .01), C(L, h + .01), .05, (0, 1, 0), (.62, .63, .62), .4); _barra(D, C(0, .08), C(L, .08), .025, n, BRANCO); k = max(1, round(L / passo)); w = L / k
    for i in range(k):
        u = w * (i + .5)
        for v0, v1, r0, r1 in ((.12, .42, .125, .075), (.50, .80, .125, .075)):
            q = [C(u - r0, v0), C(u - r1, v1), C(u + r1, v1), C(u + r0, v0)]; [_barra(D, q[j], q[(j + 1) % 4], .018, n, BRANCO) for j in range(4)]
        for v0, v1 in ((.08, .12), (.42, .50), (.80, h)): _barra(D, C(u, v0), C(u, v1), .018, n, BRANCO)
    for u in np.linspace(.02, L - .02, max(2, round(L / 1.9) + 1)): _barra(D, C(u, -.12), C(u, h), .03, n, BRANCO)
def _lancas(D, a, b, ya, yb, h=.50, passo=.14, cor=(.78, .78, .76)):
    """Gradeamento: varas brancas, uma travessa e pontas de lanca acastanhadas por cima."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = math.dist(a, b); t = (b - a) / L; r = Ref(a, b, 0); n = np.array([r.n[0], 0, r.n[1]]); k = max(2, round(L / passo)); y = lambda u: ya + (yb - ya) * u / L
    _barra(D, _v(a, ya + h), _v(b, yb + h), .035, n, cor); _barra(D, _v(a, ya + h + .015), _v(b, yb + h + .015), .03, (0, 1, 0), cor)
    for i in range(k):
        u = L * (i + .5) / k; c = a + t * u; v = y(u); _barra(D, _v(c, v), _v(c, v + h + .05), .022, n, cor); _barra(D, _v(c, v), _v(c, v + h), .022, (t[0], 0, t[1]), cor); z = v + h + .04; l = t * .027
        for s in (1, -1): face(D, [_v(c, z), _v(c - l, z + .035), _v(c, z + .155), _v(c + l, z + .035)], n * s, (*FERRUGEM, .1))
def _portadas(D, r, u, w, v, h):
    """Folha de portada castanha de ripas, aberta contra a parede."""
    caixa(D, r, u, u + w, v, v + h, .0, .045, tuple(c * .72 for c in PORTADA), .1, 'fced'); n = int(h / .085); [caixa(D, r, u + .06, u + w - .06, v + .06 + (h - .12) * k / n, v + .06 + (h - .12) * (k + .72) / n, .045, .06, PORTADA, .1, 'fc') for k in range(n)]
def _estore(D, r, u, w, v, h, cor=(.93, .93, .90)):
    caixa(D, r, u - .05, u + w + .05, v - .02, v + h + .05, 0, .02, (.70, .69, .65), 0, 'fced'); n = max(4, int(h / .13)); [caixa(D, r, u, u + w, v + h * k / n, v + h * (k + .9) / n, .02, .035, cor, .1, 'f') for k in range(n)]
def _lampiao(D, r, u, v):
    caixa(D, r, u - .02, u + .02, v - .02, v + .16, 0, .12, (.05, .045, .04), .2); caixa(D, r, u - .07, u + .07, v - .16, v + .06, .05, .19, (.42, .26, .12), .8, 'fed'); caixa(D, r, u - .09, u + .09, v + .06, v + .10, .03, .21, (.05, .045, .04), .2); caixa(D, r, u - .06, u + .06, v - .20, v - .16, .06, .18, (.05, .045, .04), .2)
def _janela(D, r, u, w, v, h, cor=BRANCO, meio=True):
    caixa(D, r, u - .06, u + w + .06, v - .06, v + h + .06, 0, .03, cor, .1, 'fced'); caixa(D, r, u, u + w, v, v + h, .03, .035, VIDRO, .9, 'f'); meio and caixa(D, r, u + w / 2 - .035, u + w / 2 + .035, v, v + h, .035, .055, cor, .1, 'fed')
def _queda(D, p, y0, y1, cor=BRANCO): tubo(D, p[0], p[1], y0, y1, .045, cor, .2, 6)
def _chamine(m, B, p, ax, y0, y1, l, w, tijolo=True):
    D = B['detalhe']; r = Ref(p - ax * l / 2, p + ax * l / 2, 0); caixa(D, r, 0, l, y0, y1, -w / 2, w / 2, (.80, .79, .74), 0, 'fted')
    if tijolo: [caixa(D, r, -.004, l + .004, y, y + .015, -w / 2 - .004, w / 2 + .004, (.60, .59, .55), 0, 'fted') for y in np.arange(y1 - 1.0, y1, .11)]
    caixa(D, r, -.12, l + .12, y1 + .22, y1 + .30, -w / 2 - .12, w / 2 + .12, (.62, .61, .57), 0); caixa(D, r, .08, l - .08, y1, y1 + .22, -w / 2 + .08, w / 2 - .08, (.06, .06, .06), 0, 'fted'); [caixa(D, r, a, a + .08, y1, y1 + .22, b, b + .08, (.62, .61, .57), 0, 'fted') for a in (0, l - .08) for b in (-w / 2, w / 2 - .08)]

# ---------------------------------------------------------------- a casa 74
def _casa(m, B):
    D = B['detalhe']; y = RCH; c = np.array([P(F0, A0), P(F0, A1), P(F1, A1), P(F1, A0)]); m.wall_ring(B, 'muro_reboco', c, y - 1.2, y + BEIRA, CAL, .1, y)
    o, su, na, no = Ref(c[0], c[1], y), Ref(c[1], c[2], y), Ref(c[2], c[3], y), Ref(c[3], c[0], y); W = o.L; am = (A0 + A1) / 2; bico = BEIRA + W / 2 * INCL
    for r in (o, na): v = np.array([r.p(0, BEIRA, 0), r.p(W, BEIRA, 0), r.p(W / 2, bico, 0)]); n = np.array([r.n[0], 0, r.n[1]]); B['muro_reboco'].add(v, n, ((0, BEIRA), (W, BEIRA), (W / 2, bico)), (W, -1), (*CAL, .1), [0, 1, 2] if np.cross(v[2] - v[0], v[1] - v[0]) @ n > 0 else [0, 2, 1])
    # telhado de duas aguas com a empena larga para a rua; por baixo, o forro branco inclinado
    ye = lambda a: y + bico + .20 - abs(a - am) * INCL
    for a in (0, TA):
        _agua(m, B, [P(0, a), P(TF, a), P(TF, am), P(0, am)], [ye(a), ye(a), ye(am), ye(am)], TELHA); face(D, [_v(P(f, b), ye(b) - .16) for f, b in ((0, a), (TF, a), (TF, am), (0, am))], (0, -1, 0), (*BRANCO, 0))
        for f, s in ((0, -1), (TF, 1)): face(D, [_v(P(f, a), ye(a) - .24), _v(P(f, am), ye(am) - .24), _v(P(f, am), ye(am) + .05), _v(P(f, a), ye(a) + .05)], (*(E * s),)[:1] + (0,) + (E[1] * s,), (.80, .82, .80, .1)); face(D, [_v(P(f, a), ye(a) - .24), _v(P(f, am), ye(am) - .24), _v(P(f + .05 * -s, am), ye(am) - .24), _v(P(f + .05 * -s, a), ye(a) - .24)], (0, -1, 0), (.74, .76, .74, .1))
        s = -1 if a == 0 else 1; r = Ref(P(0, a), P(TF, a), ye(a)) if s > 0 else Ref(P(TF, a), P(0, a), ye(a)); caixa(D, r, -.12, TF + .1, -.17, -.03, -.02, .13, (.66, .69, .68), .4, 'fcbed')      # caleira
        for f in (F0 + .15, F1 - .2):      # o tubo sai da caleira, encosta a parede e desce
            w = P(f, A0 - .07 if s < 0 else A1 + .07); q = P(f, a - s * .02); _barra(D, _v(q, ye(a) - .14), _v(w, y + BEIRA - .55), .08, (*(E * -1),)[:1] + (0,) + (-E[1],), BRANCO); _barra(D, _v(q, ye(a) - .14), _v(w, y + BEIRA - .55), .08, (0, 1, 0), BRANCO); _queda(D, w, y - .2, y + BEIRA - .5)
    cumeeira(B, P(-.02, am), P(TF + .02, am), ye(am), ye(am), TELHA, .3)
    # frente, res-do-chao: porta com cortina entre portadas e janela com portadas
    caixa(D, o, 1.84, 2.98, -.02, 2.16, 0, .02, BRANCO, 0, 'fced'); caixa(D, o, 1.90, 2.92, 0, 2.10, .02, .03, (.60, .50, .36), 0, 'f'); [caixa(D, o, a, a + .035, 0, 2.08, .03, .045, (.68, .58, .43), 0, 'fed') for a in np.arange(1.92, 2.88, .085)]; _portadas(D, o, 1.30, .52, 0, 2.12); _portadas(D, o, 3.0, 1.0, 0, 2.12)
    caixa(D, o, 6.90, 7.74, 1.06, 2.14, 0, .02, BRANCO, 0, 'fced'); caixa(D, o, 6.96, 7.68, 1.12, 2.10, .02, .025, VIDRO, .9, 'f'); caixa(D, o, 7.02, 7.62, 1.14, 2.08, .025, .03, (.70, .72, .72), 0, 'f'); _portadas(D, o, 6.18, .70, 1.10, 1.02); _portadas(D, o, 7.76, .70, 1.10, 1.02); caixa(D, o, 6.86, 7.78, 1.0, 1.06, 0, .10, (.78, .77, .72), 0, 'fced')
    # andar: porta da varanda com o estore branco corrido, lampioes
    _estore(D, o, 1.45, 2.1, ANDAR + .04, 2.12); _lampiao(D, o, .66, ANDAR + 2.0); _lampiao(D, o, W - .22, ANDAR + 1.85)
    # varanda: a frente toda e a volta para sul, ate a escada
    BF, BS, FE = 1.2, 1.3, 6.35; yv = ANDAR; T = lambda r, u0, u1, o0, o1: caixa(D, r, u0, u1, yv - .26, yv - .04, o0, o1, (.88, .87, .82), 0, 'fcbed'); T(o, 0, W + BS, 0, BF); T(su, 0, FE - F0, 0, BS)
    a, b, d_, e_ = (np.array([q[0], q[2]]) for q in (o.p(.04, 0, .02), o.p(.04, 0, BF - .05), o.p(W + BS - .05, 0, BF - .05), su.p(FE - F0 - 1.14, 0, BS - .05))); [_grade(D, p, q, y + yv, y + yv) for p, q in ((a, b), (b, d_), (d_, e_))]; f_ = np.array([su.p(FE - F0 - .04, 0, k) for k in (0, BS)])[:, [0, 2]]; _grade(D, f_[0], f_[1], y + yv, y + yv)
    [caixa(D, o, u, u + .22, yv - .30, yv - .26, .45, .67, (.86, .86, .80), .8, 'fbed') for u in (2.4, 6.6)]
    # escada direita da varanda para o quintal, com 16 degraus
    N, C_ = 16, .22; hd = yv / N; u0, u1 = FE - F0 - 1.12, FE - F0 - .02
    for k in range(N - 1): v = yv - hd * (k + 1); caixa(D, su, u0, u1, v - .24, v - .04 + .04, BS + C_ * k, BS + C_ * (k + 1) + .02, (.84, .83, .78), 0, 'fcbed')
    for u in (u0 + .03, u1 - .03): p, q = (np.array(su.p(u, 0, w))[[0, 2]] for w in (BS, BS + C_ * (N - 1))); _grade(D, p, q, y + yv, y + hd)
    r = Ref(np.array(su.p(u1 - .15, 0, BS))[[0, 2]], np.array(su.p(u1 - .15, 0, BS + C_ * N))[[0, 2]], y)       # banzo cheio por baixo
    for u in (u0 + .06, u1 - .06): p, q = np.array(su.p(u, yv - .22, BS)), np.array(su.p(u, .02, BS + C_ * (N - 1))); [face(D, [p, q, q - [0, .16, 0], p - [0, .16, 0]], su.d3(s, 0, 0), (.86, .85, .80, 0)) for s in (1, -1)]
    # lado sul: portas e janelas da varanda, janela de baixo e portao da garagem
    _estore(D, su, .8, 1.0, ANDAR + .04, 2.1); _janela(D, su, 2.9, .9, ANDAR + .06, 2.06, PORTADA); _janela(D, su, 4.6, .8, ANDAR + .06, 2.06, PORTADA, False); _janela(D, su, 7.3, 1.1, ANDAR + .95, 1.1); _janela(D, su, 9.8, 1.1, ANDAR + .95, 1.1)
    _janela(D, su, 1.0, .9, 1.1, .95, PORTADA); caixa(D, su, 6.7, 9.5, 0, 2.3, 0, .04, PORTADA, .1, 'fced'); [caixa(D, su, 6.72, 9.48, v, v + .02, .04, .05, (.13, .09, .07), .1, 'f') for v in np.arange(.2, 2.3, .22)]; _janela(D, su, 10.4, .9, 1.1, .9)
    for u in (1.4, 5.0, 8.2): _janela(D, na, u, 1.1, ANDAR + .95, 1.1)
    _janela(D, na, 2.2, 1.0, 1.0, 1.0); caixa(D, na, 5.6, 6.5, 0, 2.05, 0, .04, PORTADA, .1, 'fced')
    for u in (2.2, 6., 9.6): _janela(D, no, u, 1.0, ANDAR + .95, 1.1); _janela(D, no, u, .8, 1.3, .7)
    # chamine de tijolo branco no cume, antena parabolica e antena de televisao
    q = P(1.45, am); _chamine(m, B, q, S, ye(am) + y * 0 - .5, ye(am) + .95, .95, .62); q = P(2.1, am + .85); z = ye(am + .85); tubo(D, *q, z - .1, z + .95, .025, INOX, .6, 5); n = np.array([.30, .45, .84]); u = np.cross(n, [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(u, n); c0 = np.array([q[0], z + .95, q[1]]) + n * .1; a_ = np.linspace(0, 2 * math.pi, 13)
    for i in range(12): e0, e1 = (c0 + (u * math.cos(t) + w * math.sin(t)) * .40 for t in a_[i:i + 2]); [face(D, (c0 - n * .1, e0, e1, e1), n * s, (.76, .76, .74, 0)) for s in (1, -1)]
    q = P(1.75, am + .1); z = ye(am) + 1.2; tubo(D, *q, z, z + 1.5, .018, INOX, .6, 5); r = Ref(q - S * .5, q + S * .5, z + 1.4); caixa(D, r, 0, 1., 0, .02, -.01, .01, INOX, .6, 'fcbt'); [caixa(D, r, k, k + .015, 0, .015, -h, h, INOX, .6, 'fcbt') for k, h in ((.05, .16), (.3, .2), (.55, .24), (.85, .4))]

# ---------------------------------------------------------------- a casa terrea
def _terrea(m, B):
    D = B['detalhe']; y = BCH; c = np.array([Q(-BX, -BA), Q(-BX, BA), Q(BX, BA), Q(BX, -BA)]); m.wall_ring(B, 'muro_reboco', c, y - 2.2, y + BALT, CAL, .1, y); o, su, na, no = Ref(c[0], c[1], y), Ref(c[1], c[2], y), Ref(c[2], c[3], y), Ref(c[3], c[0], y); L = o.L; k, bl = .42, .30
    e = y + BALT + .04 - bl * k; cu = e + (BX + bl) * k; a0, a1 = -BA - .12, BA + bl; h1 = a1 - (BX + bl)       # empena a norte, tacanica a sul
    for s in (-1, 1): _agua(m, B, [Q(s * (BX + bl), a0), Q(s * (BX + bl), a1), Q(0, h1), Q(0, a0)], [e, e, cu, cu], TELHA_B); cumeeira(B, Q(s * (BX + bl), a1), Q(0, h1), e, cu, TELHA_B, .4)
    _agua(m, B, [Q(-BX - bl, a1), Q(BX + bl, a1), Q(0, h1)], [e, e, cu], TELHA_B); cumeeira(B, Q(0, a0), Q(0, h1), cu, cu, TELHA_B, .3); v = np.array([no.p(0, BALT, 0), no.p(2 * BX, BALT, 0), no.p(BX, BALT + BX * k, 0)]); n = np.array([no.n[0], 0, no.n[1]]); B['muro_reboco'].add(v, n, ((0, BALT), (6.2, BALT), (3.1, 4)), (6.2, -1), (*CAL, .1), [0, 1, 2] if np.cross(v[2] - v[0], v[1] - v[0]) @ n > 0 else [0, 2, 1])
    z = np.array([Q(-BX - bl, a0), Q(-BX - bl, a1), Q(BX + bl, a1), Q(BX + bl, a0)]); face(D, [_v(p, e - .05) for p in z], (0, -1, 0), (.80, .78, .73, 0)); CAL_ = (.36, .26, .215)
    for i in range(3): r = Ref(z[i], z[i + 1], e); caixa(D, r, -.08, r.L + .08, -.12, .0, -.03, .10, CAL_, .2, 'fcbed')      # caleira castanha
    q = Q(0, h1); tubo(D, *q, cu - .05, cu + .14, .07, (.50, .34, .28), 0, 8); tubo(D, *q, cu + .14, cu + .24, .045, (.50, .34, .28), 0, 8); tubo(D, *q, cu + .24, cu + .50, .022, (.50, .34, .28), 0, 6)       # pinaculo de barro
    CAST = (.14, .10, .085)      # frente para a travessa: duas portas, janela pequena com a caixa do estore, lampiao
    def porta(u, w, vidro):
        caixa(D, o, u - .05, u + w + .05, -.02, 2.14, 0, .02, (.62, .60, .55), 0, 'fced'); caixa(D, o, u, u + w, 0, 2.10, .02, .04, CAST, .2, 'f'); [caixa(D, o, u + w * j, u + w * j + .05, 0, 2.1, .04, .06, tuple(1.35 * t for t in CAST), .2, 'fed') for j in ((0, .30, .62, .94) if not vidro else (0, .47, .94))]
        if vidro: [caixa(D, o, u + w * j + .06, u + w * (j + .47) - .02, .95, 1.98, .04, .045, (.62, .63, .60), .4, 'f') for j in (0, .47)]
    porta(1.95, .92, False); porta(7.25, .92, True); _estore(D, o, 5.0, .95, 1.0, .85, (.86, .85, .80)); caixa(D, o, 4.9, 6.05, 1.85, 2.05, 0, .16, (.40, .285, .235), .1, 'fcbed'); _lampiao(D, o, 5.5, 2.35)
    # patamar da porta com degraus para norte e o vao da cave por baixo
    caixa(D, o, 7.0, 8.4, -.16, -.02, 0, 1.05, (.55, .50, .44), 0, 'fcbed'); caixa(D, o, 8.28, 8.4, -1.8, -.16, 0, 1.05, CAL, 0, 'fted'); [caixa(D, o, 7.0 - .28 * (j + 1), 7.0 - .28 * j, -1.2, -.02 - .17 * (j + 1), 0, 1.05, CAL, 0, 'fced') for j in range(3)]; caixa(D, o, 7.25, 8.2, -1.5, -.25, 0, .015, (.08, .075, .07), 0, 'f'); caixa(D, o, 9.0, 9.75, -1.6, -.35, 0, .03, (.24, .17, .12), .1, 'fced')
    caixa(D, su, 2.55, 3.9, .95, 1.95, 0, .02, (.70, .69, .65), 0, 'fced'); _estore(D, su, 2.6, 1.25, 1.0, .95, (.88, .87, .82)); caixa(D, su, 2.45, 4.0, 1.97, 2.17, 0, .16, (.40, .285, .235), .1, 'fcbed'); [_janela(D, na, u, .9, .95, 1.0) for u in (2., 6.6)]
    q = np.array(su.p(.12, 0, .07))[[0, 2]]; _queda(D, q, y - 1.7, e); FE_ = (.32, .215, .18); q = np.array(o.p(L - 1.15, 0, .42))[[0, 2]]; tubo(D, *q, y + 1.35, y + BALT + 2.0, .038, FE_, .2, 7); [caixa(D, o, L - 1.17, L - 1.13, v, v + .04, 0, .44, FE_, .2) for v in (1.45, 2.05)]       # poste de ferro da eletricidade
    _chamine(m, B, Q(-.4, -BA + .55), EB, cu - .8, cu + .75, 1.1, .5, False)

# ---------------------------------------------------------------- anexos a seguir, do lado do pinhal
def _garagem(m, B):
    """Garagem creme com cobertura em chapa, caleira de zinco e portao de fole castanho com a tinta a saltar."""
    D = B['detalhe']; c = np.array(shapely.geometry.polygon.orient(GAR, -1).exterior.coords)[:-1]; y = GCH; m.wall_ring(B, 'muro_reboco', c, y - 1.5, y + GALT, (.90, .86, .76), .1, y); from referencias import _tampa; _tampa(m, D, np.array(shapely.geometry.polygon.orient(GAR.buffer(.1, join_style=2), -1).exterior.coords)[:-1], y + GALT + .02, (.50, .51, .50))
    r = Ref(GF[0], GF[1], y); r = r if r.n @ (GAR.centroid.coords[0] - GF[0]) < 0 else Ref(GF[1], GF[0], y); L = r.L; caixa(D, r, -.25, L + .25, GALT - .22, GALT - .06, 0, .55, (.84, .83, .78), 0, 'fbed'); caixa(D, r, -.25, L + .25, GALT - .12, GALT + .04, .45, .62, (.48, .53, .55), .5, 'fcbed'); caixa(D, r, -.1, L + .1, GALT, GALT + .32, -.1, .1, (.52, .52, .50), 0, 'ftced')
    u0, u1 = (1.5, 6.0) if r.t @ (GF[1] - GF[0]) > 0 else (L - 6.0, L - 1.5); caixa(D, r, u0 - .02, u1 + .02, -.4, 2.62, 0, .012, (.13, .09, .075), 0, 'f'); n = 9; w = (u1 - u0) / n; rng = np.random.default_rng(74)
    for k in range(n):
        a = u0 + w * k; q = [r.p(a, -.15, .02), r.p(a + w * .8, -.15, .10), r.p(a + w * .8, 2.6, .10), r.p(a, 2.6, .02)]; face(D, q, r.d3(-.15, 0, 1), (.45, .305, .255, .15)); face(D, [r.p(a + w * .8, -.15, .10), r.p(a + w, -.15, .02), r.p(a + w, 2.6, .02), r.p(a + w * .8, 2.6, .10)], r.d3(.8, 0, 1), (.33, .22, .185, .15))
        for _ in range(4):       # chapa a vista onde a tinta caiu
            s0, v0, h = rng.uniform(.08, .4), rng.uniform(.1, 1.7), rng.uniform(.25, .8); s1 = s0 + rng.uniform(.12, .4); g = lambda s, v: r.p(a + w * s, v, .024 + .10 * s); face(D, [g(s0, v0), g(s1, v0 + .06), g(s1 - .04, v0 + h), g(s0 + .03, v0 + h - .08)], r.d3(-.15, 0, 1), (.45, .48, .48, .2))
def _barraco(m, B):
    """Arrecadacao em blocos por rebocar, com telhado de uma agua e duas portas castanhas."""
    D = B['detalhe']; c = np.array(shapely.geometry.polygon.orient(BAR, -1).exterior.coords)[:-1]; y = TERR; H_ = 3.0; m.wall_ring(B, 'muro_reboco', c, y - 1.8, y + H_, (.60, .58, .52), .1, y); q = BAR.minimum_rotated_rectangle.buffer(.45, join_style=2); v = np.array(q.exterior.coords)[:-1]; s = (v - np.array(ESP).mean(0)) @ np.array([.69, -.72]); k = y + H_ + .05 + (s - s.min()) * .05
    _agua(m, B, v, k, TELHA_B * .85); face(D, [_v(p, h - .1) for p, h in zip(v, k)], (0, -1, 0), (.34, .24, .19, 0)); [(lambda n: face(D, [_v(v[i], k[i] - .14), _v(v[(i + 1) % 4], k[(i + 1) % 4] - .14), _v(v[(i + 1) % 4], k[(i + 1) % 4] + .03), _v(v[i], k[i] + .03)], n, (.40, .285, .24, .1)))((*((v[i] + v[(i + 1) % 4]) / 2 - v.mean(0)),)[:1] + (0,) + (((v[i] + v[(i + 1) % 4]) / 2 - v.mean(0))[1],)) for i in range(4)]
    lados = [Ref(a, b, y) for a, b in zip(c, np.roll(c, -1, 0))]; r = min(lados, key=lambda r: math.dist(np.array(r.p(r.L / 2, 0, 0))[[0, 2]], np.array(ESP).mean(0)))
    for u in (r.L * .22, r.L * .62): caixa(D, r, u, u + 1.0, 0, 2.05, 0, .04, (.38, .27, .225), .1, 'fced'); [caixa(D, r, u + j, u + j + .02, 0, 2.05, .04, .05, (.25, .175, .145), .1, 'f') for j in (.2, .4, .6, .8)]
    [caixa(D, r, u, u + .05, 2.45, 2.75, 0, .012, (.12, .11, .10), 0, 'f') for u in np.arange(.6, r.L - .3, .8)]

# ---------------------------------------------------------------- muros, portoes, quintal
def _muro(m, pts, topo, cor, e=.24, base=1.2, capa=None):
    """Muro com o topo nas altitudes dadas, uma por ponto; pode levar capeamento de granito."""
    for (p, q), (a, b) in zip(zip(pts[:-1], pts[1:]), zip(topo[:-1], topo[1:])):
        murete(m, p, q, min(_y(m, p), _y(m, q), a, b) - base, a, b, cor, e)
        if capa:
            r = Ref(p, q, 0); D = m.chunks[m.cid(*((p + q) / 2))]['detalhe']; w = e / 2 + .05; C = lambda u, o, v: r.p(u, (a + (b - a) * u / r.L) + v, o); face(D, [C(0, -w, .07), C(r.L, -w, .07), C(r.L, w, .07), C(0, w, .07)], (0, 1, 0), (*capa, 0)); [face(D, [C(0, w * s, 0), C(r.L, w * s, 0), C(r.L, w * s, .07), C(0, w * s, .07)], r.d3(0, 0, s), (*capa, 0)) for s in (1, -1)]; [face(D, [C(0, w * s, 0), C(r.L, w * s, 0), C(r.L, .1 * s, 0), C(0, .1 * s, 0)], (0, -1, 0), (*capa, 0)) for s in (1, -1)]
def _pilar(m, p, t, h, l=.22, cor=VELHO):
    y = _yr(m, p); B = m.chunks[m.cid(*p)]; r = Ref(p - t * l, p + t * l, y); caixa(B['muro_reboco'], r, 0, 2 * l, -.8, h, -l, l, cor, 1, 'fted'); caixa(B['detalhe'], r, -.05, 2 * l + .05, h, h + .08, -l - .05, l + .05, CAP, 0); return y + h
def exteriores(m, CHAO=None):
    if not feito(m): return
    rng = np.random.default_rng(74); Dt = lambda p: m.chunks[m.cid(*p)]['detalhe']; M = np.array(LineString(MURO).segmentize(3.2).coords); tm = np.array([_yr(m, p) + 1.12 for p in M])
    # muro da rua, gradeamento, numero e caixa do contador
    _muro(m, M, tm, VELHO, capa=CAP); [_lancas(Dt(p), p, q, a + .07, b + .07) for p, q, a, b in zip(M[:-1], M[1:], tm[:-1], tm[1:])]
    r = Ref(MURO[0], MURO[1], 0); fora = 1 if r.n @ E < 0 else -1; D = Dt(MURO[0]); no_muro = lambda u, v: (lambda p: (p[0], float(np.interp(u, np.r_[0, np.cumsum(np.hypot(*np.diff(M, axis=0).T))], tm)) - v, p[1]))(r.p(u, 0, .125 * fora))
    p = no_muro(.75, .32); _placa(m, *p, r.n * fora, .30, .20, '74', (.74, .73, .69), (.22, .21, .20)); q = no_muro(5.2, .98); u = r.t * .33; b_ = Ref(np.array([q[0], q[2]]) - u, np.array([q[0], q[2]]) + u, q[1]) if fora > 0 else Ref(np.array([q[0], q[2]]) + u, np.array([q[0], q[2]]) - u, q[1]); caixa(D, b_, 0, .66, 0, .44, 0, .03, (.78, .80, .79), .2, 'fcbed'); caixa(D, b_, .23, .45, .24, .36, .03, .035, (.20, .21, .20), .8, 'f'); caixa(D, b_, .29, .38, .08, .10, .03, .035, (.45, .46, .46), .2, 'f')
    # portao pequeno, entre dois pilares, meio chapa e meio grade
    t = (MURO[0] - PILAR) / math.dist(PILAR, MURO[0]); y1 = _pilar(m, MURO[0], t, 1.42); _pilar(m, PILAR, t, 1.42); a, b = PILAR + t * .24, MURO[0] - t * .24; ya = max(_yr(m, a), _yr(m, b)) + .06; g = Ref(a, b, ya); caixa(m.chunks[m.cid(*a)]['chapa'], g, 0, g.L, 0, .78, -.02, .02, BRANCO, .1); _lancas(D, a, b, ya + .78, ya + .78, .42, .13); [caixa(D, g, g.L - .14, g.L - .08, .84, .9, s, s + .06, (.10, .10, .10), .5) for s in (.02, -.08)]
    # portao dos carros, em chapa canelada clara
    n = (MURO_S[0] - MURO[-1]) / math.dist(MURO_S[0], MURO[-1]); _pilar(m, MURO[-1], n, 1.85); _pilar(m, MURO_S[0], n, 1.85); a, b = MURO[-1] + n * .25, MURO_S[0] - n * .25; ya, yb = _yr(m, a) + .08, _yr(m, b) + .08
    y0, H_ = min(ya, yb), max(ya, yb) + 1.75 - min(ya, yb); K = m.chunks[m.cid(*a)]['chapa']; g = Ref(a, b, y0); caixa(K, g, 0, g.L, 0, H_, -.02, .02, (.74, .75, .73), .2)
    [caixa(D, g, u, u + .055, .05, H_ - .05, s_, s_ + .022, (.80, .81, .79), .2, 'fbed') for u in np.arange(.08, g.L - .1, .125) for s_ in (.02, -.042)]; [caixa(D, g, u, u + .06, 0, H_ + .03, -.045, .045, (.70, .71, .69), .2, 'fbted') for u in (0, g.L / 2 - .03, g.L - .06)]
    # muro branco para a casa 36, que segura o terreno de cima
    c = np.array(LineString(MURO_S).segmentize(3.5).coords); n_ = np.array([.51, .86]); alto = [max(_yr(m, p) + 1.25 if i == 0 else RCH + 1.0, max(_y(m, p + n_ * k) for k in (1., 2.5)) + .15) for i, p in enumerate(c)]; _muro(m, c, alto, (.90, .90, .87), .22)
    # socalco: patio da casa em lajes claras, muro branco baixo e murete em frente ao relvado
    s = np.array(LineString(SOCALCO).segmentize(3).coords); _muro(m, s, [RCH + .12] * len(s), (.88, .87, .82), .22, 1.2); m.drape(Polygon([SOCALCO[0], SOCALCO[1], P(1.3, 11.4), P(1.3, .4)]).difference(CASA), 'detalhe', .05, attr=_cor((.66, .64, .59)))
    m.drape(ENTRADA.buffer(-.1), 'detalhe', .045, attr=_cor((.60, .58, .53))); rg = ENTRADA.buffer(-.4)
    for _ in range(26): p = np.array(rg.representative_point().coords[0]); x0, z0, x1, z1 = rg.bounds; p = np.array([rng.uniform(x0, x1), rng.uniform(z0, z1)]); u = rng.uniform(-.04, .04); [m.drape(h, 'detalhe', .05, attr=_cor((.58 + u, .56 + u, .51 + u))) for h in m.polys(Point(p).buffer(rng.uniform(.4, 1.1), quad_segs=2).intersection(rg))]
    y = [_y(m, p) for p in (Q(-BX, BA), SOCALCO[0])]; m.drape(Polygon([PILAR + t * .3, MURO[0], SOCALCO[0], Q(0, BA + .1), Q(-BX - 1.6, BA + .1), Q(-BX - 1.6, -BA), VED[1], VED[2]]).buffer(0).difference(BAIXA).intersection(LOTE), 'detalhe', .04, attr=_cor((.46, .45, .41)))
    # poco com a casota branca da bomba, mesa, cadeiras, guarda-sol fechado e vaso
    p = X((-1314.75, 214.7))[0]; y = _y(m, p); D = Dt(p); k = Ref(p - S * .55, p + S * .55, y); caixa(m.chunks[m.cid(*p)]['muro_reboco'], k, 0, 1.1, -.6, 1.15, -.5, .5, (.88, .87, .82), .2, 'fted'); caixa(D, k, -.1, 1.2, 1.15, 1.23, -.6, .6, CAP, 0); q = p + S * .3 - E * 1.6; tubo(D, *q, _y(m, q) - .3, _y(m, q) + .45, .72, (.42, .25, .20), 0, 14); k = Ref(q - S * .74, q + S * .74, _y(m, q)); caixa(D, k, .2, 1.28, .45, .50, -.55, .55, (.36, .34, .32), 0)
    yp = RCH + .02; q = P(F0 - 1.25, A0 + 5.35); tubo(D, *q, yp, yp + .70, .03, (.12, .12, .12), .4, 6); tubo(D, *q, yp + .70, yp + .73, .42, (.13, .13, .13), .4, 12); k = Ref(q - S * .3, q + S * .3, yp); caixa(D, k, -.02, .62, .73, .735, -.28, .28, (.13, .13, .13), .4, 'c')
    for a, s_ in ((4.35, -1), (6.35, 1)): q = P(F0 - 1.2, A0 + a); k = Ref(q - S * .23, q + S * .23, yp); CD = (.12, .12, .13); caixa(D, k, 0, .46, .42, .46, -.23, .23, CD, .4); [caixa(D, k, u, u + .035, 0, .42, w, w + .035, CD, .4, 'fted') for u in (0, .425) for w in (-.23, .195)]; caixa(D, k, *((.0, .04) if s_ < 0 else (.42, .46)), .46, .86, -.23, .23, CD, .4)
    q = P(F0 - 1.55, A0 + 7.05); tubo(D, *q, yp, yp + 2.25, .022, (.75, .75, .73), .4, 6); [tubo(D, *q, yp + v0, yp + v1, w, (.66, .60, .64), 0, 8) for v0, v1, w in ((.95, 1.35, .10), (1.35, 1.9, .085), (1.9, 2.2, .055))]; q = P(F0 - .7, A0 + .55); tubo(D, *q, yp, yp + .32, .17, (.55, .27, .17), 0, 8); m.locais.cica(D, *q, yp + .22, .38)
    # horta com terra mexida e uma sebe baixa junto ao relvado
    k = LineString(MURO).parallel_offset(2.6, 'left'); k = k if k.distance(Point(SOCALCO[1])) < LineString(MURO).distance(Point(SOCALCO[1])) else LineString(MURO).parallel_offset(2.6, 'right'); m.drape(k.segmentize(1.5).buffer(.75).intersection(HORTA.buffer(-.4)), 'detalhe', .035, attr=_cor((.31, .26, .21)))
    for k in range(9):
        q = np.array(MURO[2]) + E * rng.uniform(1.6, 5.4) + S * rng.uniform(-10, 9)
        if HORTA.buffer(-.7).contains(Point(q)): y = _y(m, q); [(lambda c: face(D, [_v(q + c * -.02, y), _v(q + c * .22 + c[::-1] * .1, y + .22), _v(q + c * .42, y + .34), _v(q + c * .22 - c[::-1] * .1, y + .22)], (0, 1, 0), (.26, .36, .20, 0)))(np.array([math.cos(j), math.sin(j)]) * rng.uniform(.7, 1.1)) for j in np.arange(7) * .9]
    # vedacao de rede para o terreno por cuidar e muro baixo de blocos junto a rua
    v = np.array(LineString(VED).segmentize(2.8).coords); [rede(Dt(p), p, q, _y(m, p), _y(m, q), 1.35, (.50, .50, .47)) for p, q in zip(v[:-1], v[1:])]
    b = np.array(LineString(X((-1330.1, 189.1), (-1325.4, 195.6), (-1321.9, 200.7))).segmentize(2).coords); _muro(m, b, [_yr(m, p) + h for p, h in zip(b, np.linspace(.62, .42, len(b)))], CINZ, .2, .5)
    # terraco de cimento em frente a arrecadacao, com degraus e o ferro do estendal
    e = np.array(LineString(ESP).segmentize(2.5).coords); _muro(m, e, [TERR + .10] * len(e), (.46, .45, .41), .22, 2.); q = X((-1329.9, 188.))[0]; _muro(m, np.array([ESP[1], q]), [TERR + .10] * 2, (.46, .45, .41), .22, 2.); lj = np.array(shapely.geometry.polygon.orient(LAJE_T, -1).exterior.coords)[:-1]
    from referencias import _tampa; _tampa(m, Dt(q), lj, TERR, (.52, .51, .48)); u = (ESP[1] - ESP[0]) / math.dist(*ESP); k = Ref(ESP[0] - u * 1.0, ESP[0], 0); y = _yr(m, ESP[0])
    FE_ = (.32, .215, .18)
    for q in (ESP[1] - u * .5 + [.5, -.5], X((-1323.4, 191.2))[0]): y = max(_y(m, q), TERR if LAJE_T.contains(Point(q)) else 0); tubo(Dt(q), *q, y - .2, y + 2.6, .035, FE_, .2, 6); k = Ref(q - u * .45, q + u * .45, y + 2.6); caixa(Dt(q), k, 0, .9, 0, .06, -.03, .03, FE_, .2)
    # o candeeiro publico fica no poste junto ao portao, com o espelho da curva
    pst = X((-1321.75, 202.15))[0]; r = _rua(m); lm = [a for a in m.props if a['t'] == 'candeeiro' and math.dist((a['x'], a['z']), MURO[2]) < 12]; a = lm[0] if lm else dict(t='candeeiro'); lm or m.props.append(a); d = pst - np.array(r.g.interpolate(r.g.project(Point(pst))).coords[0]); a.update(x=round(float(pst[0]), 2), y=round(_y(m, pst), 2), z=round(float(pst[1]), 2), r=round(math.atan2(d[0], d[1]), 3)); [m.props.remove(z) for z in lm[1:] + [z for z in m.props if z['t'] == 'candeeiro' and LineString(ESP).distance(Point(z['x'], z['z'])) < 3]]
    y = _y(m, pst) + 2.25; q = pst - S * .22; D = Dt(q); n3 = np.array([-.62, -.05, -.78]); u3 = np.cross(n3, [0, 1, 0]); u3 /= np.linalg.norm(u3); w3 = np.cross(u3, n3); c0 = np.array([q[0], y, q[1]])
    for R, cc, o_, br in ((.30, (.66, .10, .08), 0, .1), (.25, (.55, .62, .68), .012, .9)):
        k = [c0 + n3 * o_ + (u3 * math.cos(z) + w3 * math.sin(z)) * R for z in np.arange(12) * math.pi / 6]; [face(D, [k[0], k[i], k[i + 1], k[min(i + 2, 11)]], n3, (*cc, br)) for i in range(1, 11, 2)]; o_ or [face(D, [k[0], k[i], k[i + 1], k[min(i + 2, 11)]], -n3, (.30, .30, .30, .1)) for i in range(1, 11, 2)]
    m.OCUPADO += [LOTE, GAR, LAJE_T]
def arvores(m):
    """(x, z, tipo, escala): arvore de fruto e mato do terreno por cuidar, e arbustos do quintal de tras."""
    if not feito(m): return []
    rng = np.random.default_rng(11); o = [(*p, k, s) for p, k, s in zip(X((-1319.3, 190.2), (-1298.4, 193.4), (-1297.6, 200.)), (2, 4, 2), (.42, .7, .45))]; g = MATO.buffer(-.8); x0, z0, x1, z1 = g.bounds; v = []
    while len(v) < 38:
        p = np.array([rng.uniform(x0, x1), rng.uniform(z0, z1)])
        if g.contains(Point(p)) and all(math.dist(p, q) > 1.05 for q in v): v.append(p)
    return o + [(*map(float, p), 4, float(rng.uniform(.42, .85))) for p in v]
