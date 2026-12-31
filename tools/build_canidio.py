#!/usr/bin/env python3
"""Modela de raiz o Honda Civic Canidio: um Civic EG6 de 3 portas, 1.6 VTi de 1992 a 1995 (carrocaria, rodas, luzes), com uma pintura fixa branca, laranja e verde, e exporta-o no formato do jogo.
Uso: build_canidio.py saida.glb [saida.blend]        (precisa de bpy, numpy, scipy, scikit-image e shapely)
Mesmo metodo do build_corsaa.py: um corpo implicito limitado por perfis (lado, frente, traseira, tejadilho) com arestas boleadas, onde as janelas, luzes, portas e entradas de ar
sao recortes desenhados em vista de lado (y, z), de frente ou de tras (x, z) e de cima (x, y). Medidas da ficha publica (4,080 x 1,695 x 1,345 m; 2,570 m entre eixos) e proporcoes tiradas a olho de fotografias.
As cores da pintura sao materiais separados (pintura, pintura_laranja, pintura_verde, pintura_verde2), recortados na chapa: as faixas ficam nitidas e nao gastam textura.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator as PC
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pecas_carro as K, interiores
EIXO, RP, PNEU = 1.285, .330, .298
def curva(P): P = sorted(P); return PC([p[0] for p in P], [p[1] for p in P], extrapolate=True)
TOPO = curva([(-2.20, 1.06), (-1.90, 1.175), (-1.70, 1.236), (-1.50, 1.281), (-1.30, 1.308), (-1.0, 1.330), (-.60, 1.344), (-.35, 1.345), (-.10, 1.332), (.07, 1.306), (.23, 1.250), (.41, 1.158), (.60, 1.058), (.75, .982), (.86, .930), (.92, .908), (.98, .898), (1.12, .876), (1.25, .852), (1.50, .795), (1.70, .735), (1.86, .682), (1.96, .640), (2.03, .590), (2.10, .50)])
FRENTE = curva([(.05, 1.82), (.14, 1.95), (.19, 2.035), (.25, 2.072), (.36, 2.088), (.46, 2.094), (.53, 2.084), (.575, 2.060), (.62, 2.022), (.665, 1.965), (.72, 1.86), (.80, 1.65), (.95, 1.2), (1.45, .3)])
TRAS = curva([(.05, 1.72), (.16, 1.86), (.24, 1.90), (.30, 1.940), (.38, 1.972), (.45, 1.982), (.555, 1.986), (.61, 1.962), (.65, 1.938), (.72, 1.932), (.85, 1.916), (.915, 1.893), (.96, 1.852), (1.05, 1.768), (1.15, 1.672), (1.25, 1.575), (1.45, 1.38)])
LARGO = curva([(.05, .74), (.16, .795), (.22, .818), (.34, .834), (.50, .8385), (.64, .836), (.76, .824), (.86, .800), (.93, .776), (1.02, .741), (1.15, .688), (1.28, .628), (1.42, .555)])
BASE = curva([(-2.3, .305), (-1.85, .300), (-1.66, .275), (-1.45, .180), (-1.35, .160), (1.4, .160), (1.7, .172), (2.3, .180)])
def smax(L, k):
    r = L[0]
    for b in L[1:]: h = np.maximum(k - np.abs(r - b), 0) / k; r = np.maximum(r, b) + h * h * k * .25
    return r
def F(x, y, z):
    a = np.abs(x); u = a / .84; q = np.abs(y)
    bojo = .012 * np.exp(-(np.abs(q - EIXO) / .46) ** 4) / (1 + np.exp(-np.clip((.69 - z) / .03, -40, 40)))      # guarda-lamas ligeiramente salientes
    aperto = .078 * np.clip((y - 1.0) / 1.1, 0, 1) ** 1.8 + (.045 + .062 * np.clip((z - .80) / .45, 0, 1)) * np.clip((-y - .55) / 1.45, 0, 1) ** 1.7
    lado = a - LARGO(z) - bojo + aperto
    frente = y - FRENTE(z) + .100 * u ** 2 + .21 * u ** 6
    tras = -y - TRAS(z) + .050 * u ** 2 + .10 * u ** 8
    vidro = np.clip((y - .0) / .55, 0, 1) * .13 * (a / .68) ** 2 - np.clip((-y - 1.2) / .3, 0, 1) * .05 * (a / .6) ** 2
    capo = np.clip((y - .88) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .4)) + (.022 + .013 * capo) * (a / .62) ** 2.6
    topo = topo - .007 * capo * np.exp(-((a - .50 - .06 * np.clip(1.9 - y, 0, 1)) / .040) ** 2)      # vincos do capo
    topo = topo * np.where((y > .12) & (y < .84), .87, 1.0)
    return smax([smax([lado, topo], .085), smax([frente, tras, BASE(y) + .046 * np.clip((y - 1.5) / .3, 0, 1) * np.clip((.37 - a) / .10, 0, 1) - z], .04)], .055)
def grad(P, h=1e-3):
    g = np.stack([F(*(P + np.eye(3)[i] * h).T) - F(*(P - np.eye(3)[i] * h).T) for i in range(3)], 1) / (2 * h); return g
def casca(d=.0235):
    X = np.arange(-d, .96, d); Y = np.arange(-2.25, 2.25, d); Z = np.arange(.10, 1.56, d); G = np.meshgrid(X, Y, Z, indexing='ij'); V, T, _, _ = marching_cubes(F(*G), 0); V = V * d + np.array([X[0], Y[0], Z[0]])
    for _ in range(3): g = grad(V); V -= g * (F(*V.T) / (g * g).sum(1))[:, None]
    return V, T[:, ::-1]
import time; T0 = time.time(); V, T = casca(); bpy.ops.wm.read_factory_settings(use_empty=True); COL = bpy.context.scene.collection
b = bmesh.new(); vs = [b.verts.new(v) for v in V]
for t in T:
    try: b.faces.new([vs[i] for i in t])
    except ValueError: pass
bmesh.ops.remove_doubles(b, verts=b.verts, dist=.003); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-4)
b.normal_update(); g_ = [f for f in b.faces]; C_ = np.array([tuple(f.calc_center_median()) for f in g_]); N_ = grad(C_)
if sum(Vector(n).dot(f.normal) for n, f in zip(N_[::50], g_[::50])) < 0: bmesh.ops.reverse_faces(b, faces=g_)
CAMADA = b.faces.layers.int.new('r'); NOMES = ['pintura']
VISTA = dict(lado=((1, 2), 0, 1), frente=((0, 2), 1, 1), tras=((0, 2), 1, -1), cima=((0, 1), 2, 1))
def dentro(p, P):
    r = False
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0: r = not r
    return r
def suave(P, n=4, fechado=True):      # Catmull-Rom: arredonda um contorno dado por poucos pontos
    Q = [np.array(p, float) for p in P]; N = len(Q); out = []
    for i in range(N if fechado else N - 1):
        g = lambda j: Q[j % N] if fechado else Q[max(0, min(N - 1, j))]; a, c, d, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        out += [tuple(.5 * (2 * c + (d - a) * t + (2 * a - 5 * c + 4 * d - e) * t * t + (3 * c - a - 3 * d + e) * t ** 3)) for t in [k / n for k in range(n)]]
    return out if fechado else out + [tuple(Q[-1])]
def recorte(vista, P, nome, so=None, filtro=None, lim=.12):
    """Corta a superficie pelo contorno P e marca o que fica la dentro."""
    (i, j), e, s = VISTA[vista]; P = [tuple(map(float, p)) for p in P]
    if nome not in NOMES: NOMES.append(nome)
    x0, x1, y0, y1 = min(p[0] for p in P) - .03, max(p[0] for p in P) + .03, min(p[1] for p in P) - .03, max(p[1] for p in P) + .03
    zona = set()
    for f in b.faces:
        if f.normal[e] * s <= lim: continue
        c = f.calc_center_median()
        if x0 < c[i] < x1 and y0 < c[j] < y1 and (filtro is None or filtro(c)): zona.add(f)
    for p, q in zip(P, P[1:] + P[:1]):
        L = math.dist(p, q)
        if L < 1e-6: continue
        a0, a1, b0, b1 = min(p[0], q[0]) - 1e-4, max(p[0], q[0]) + 1e-4, min(p[1], q[1]) - 1e-4, max(p[1], q[1]) + 1e-4; g = []
        for f in zona:
            c = [v.co for v in f.verts]
            if max(v[i] for v in c) >= a0 and min(v[i] for v in c) <= a1 and max(v[j] for v in c) >= b0 and min(v[j] for v in c) <= b1: g.append(f)
        if not g: continue
        co = Vector((0, 0, 0)); co[i], co[j] = p; no = Vector((0, 0, 0)); no[i], no[j] = -(q[1] - p[1]) / L, (q[0] - p[0]) / L
        zona -= set(g); r = bmesh.ops.bisect_plane(b, geom=list({x for f in g for x in list(f.verts) + list(f.edges)}) + g, plane_co=co, plane_no=no, dist=1e-5); novas = [f for f in r['geom'] if isinstance(f, bmesh.types.BMFace)]; [f.normal_update() for f in novas]; zona.update(novas)
    k = NOMES.index(nome); n = 0
    for f in zona:
        if f.is_valid:
            c = f.calc_center_median()
            if dentro((c[i], c[j]), P) and (so is None or NOMES[f[CAMADA]] in so): f[CAMADA] = k; n += 1
    if not n: print('AVISO: recorte vazio', nome, vista)
def linha(vista, P, larg=.005, nome='junta', so=('pintura',), filtro=None, lim=.12):
    """Frincha de largura constante ao longo de uma linha aberta (ou fechada, repetindo o primeiro ponto)."""
    Q = [np.array(p, float) for p in P]; fecha = np.allclose(Q[0], Q[-1]); A, B = [], []
    for i, p in enumerate(Q):
        t0 = Q[i] - Q[i - 1] if i else (Q[0] - Q[-2] if fecha else Q[1] - Q[0]); t1 = Q[i + 1] - Q[i] if i < len(Q) - 1 else (Q[1] - Q[0] if fecha else t0); t0 = t0 / np.linalg.norm(t0); t1 = t1 / np.linalg.norm(t1); m = t0 + t1; m = m / np.linalg.norm(m); n = np.array([-m[1], m[0]]) * larg / 2 / max(.5, m.dot(t0)); A.append(p + n); B.append(p - n)
    recorte(vista, A + B[::-1], nome, so, filtro, lim)
def circulo(y, z, r, n=40, rz=None): return [(y + r * math.cos(a), z + (rz or r) * math.sin(a)) for a in [i * 2 * math.pi / n for i in range(n)]]
LAR, VRD = 'pintura_laranja', 'pintura_verde'; TINTA = ('pintura', LAR, VRD, VRD + '2')
# ---- vista de lado
for e in (EIXO, -EIXO): recorte('lado', circulo(e, PNEU, RP), 'cava')
VID = lambda c: c.z > .79
VP = [(-.517, .868), (-.606, 1.276), (-.374, 1.284), (-.206, 1.274), (-.041, 1.249), (.121, 1.191), (.314, 1.100), (.455, 1.006), (.486, .930), (.500, .834), (.10, .848)]
VPC = [(-.467, .884), (-.548, 1.214), (-.500, 1.226), (-.193, 1.219), (-.057, 1.203), (.108, 1.152), (.268, 1.077), (.420, .978), (.442, .876), (.10, .872)]
VT = [(-.527, .869), (-.617, 1.278), (-.864, 1.266), (-1.093, 1.251), (-1.282, 1.236), (-1.372, 1.222), (-1.408, 1.180), (-1.400, 1.080), (-1.384, .996), (-1.350, .955), (-1.290, .934), (-1.10, .908), (-.887, .888)]
VTC = [(-.588, .927), (-.608, 1.05), (-.630, 1.205), (-.660, 1.229), (-1.027, 1.222), (-1.345, 1.192), (-1.362, 1.165), (-1.349, 1.000), (-1.312, .973), (-1.094, .946), (-.635, .914)]
def menor(P, d):      # contorno mais pequeno, para dentro d metros
    from shapely.geometry import Polygon as PG
    return list(PG(P).buffer(-d, join_style=1, quad_segs=4).exterior.coords)[:-1]
def arred(P, r):
    from shapely.geometry import Polygon as PG
    return list(PG(P).buffer(-r, join_style=1).buffer(r, quad_segs=5).exterior.coords)[:-1]
for P, C in ((VP, VPC), (VT, VTC)): recorte('lado', arred(P, .012), 'plastico', filtro=VID); recorte('lado', arred(C, .022), 'vidro', ('plastico',))
PORTA = [(-.511, .868), (-.500, .70), (-.488, .42), (-.480, .315), (-.462, .290), (-.42, .282), (.30, .280), (.66, .280), (.722, .290), (.752, .345), (.782, .429), (.797, .52), (.797, .62), (.780, .715), (.740, .815), (.690, .862), (.600, .872), (.545, .905), (.468, 1.020), (.322, 1.116), (.127, 1.206), (-.038, 1.264), (-.206, 1.290), (-.374, 1.299), (-.590, 1.293), (-.612, 1.277), (-.511, .868)]
linha('lado', arred(PORTA, .06), .006); linha('lado', [(-.519, .866), (-.6115, 1.281)], .012)
recorte('lado', [(EIXO - RP - .004, .150), (EIXO - RP - .012, .246), (0, .240), (-EIXO + RP + .012, .240), (-EIXO + RP + .004, .150)], 'saia', ('pintura',)); recorte('lado', arred([(.836, .561), (.896, .561), (.896, .592), (.836, .592)], .013), 'luz_pisca_dir')
linha('lado', [(1.74, .556), (1.60, .558), (1.505, .562)], .006); linha('lado', [(-1.500, .603), (-1.70, .612), (-1.718, .622), (-1.722, .690)], .006)
# ---- frente
FN = lambda c: c.y > 1.35
recorte('lado', arred([(1.683, .572), (1.687, .605), (1.698, .632), (1.74, .672), (2.2, .672), (2.2, .52), (1.745, .52), (1.695, .553)], .008), 'canto', ('pintura',), lambda c: c.x > .33, -1.0)
FAR = [(.391, .570), (.396, .593), (.413, .616), (.455, .634), (.540, .6415), (.640, .643), (.72, .639), (.82, .631), (1.0, .620), (1.0, .555), (.80, .548), (.60, .545), (.455, .549), (.402, .555)]; recorte('frente', suave(FAR, 3), 'aro_farol', ('canto',), None, -1.0); recorte('frente', menor(suave(FAR, 3), .006), 'farol_', ('aro_farol',), None, -1.0)
recorte('frente', [(.688, .50), (1.0, .50), (1.0, .80), (.634, .80)], 'pisca_', ('farol_',), None, -1.0); recorte('frente', [(.681, .50), (.688, .50), (.634, .80), (.627, .80)], 'aro_farol', ('farol_',), None, -1.0)
linha('frente', [(-.01, .592), (.20, .590), (.33, .585), (.395, .581)], .007, 'junta', ('pintura', 'canto'), FN, .0)
recorte('frente', arred([(-.50, .286), (.315, .286), (.345, .300), (.368, .330), (.402, .400), (.404, .420), (.392, .428), (-.50, .432)], .012), 'grelha_baixa', ('pintura',), FN)
recorte('frente', arred([(.468, .345), (.500, .335), (.600, .338), (.652, .352), (.668, .388), (.664, .414), (.468, .414)], .010), 'nicho', ('pintura',), FN, .0)
linha('frente', [(-.01, .277), (.35, .277), (.55, .275), (.67, .275), (.74, .279), (.90, .282)], .005, 'junta', ('pintura',), lambda c: c.y > EIXO + RP, -.2); recorte('frente', arred([(.490, .217), (.612, .217), (.622, .237), (.490, .237)], .006), 'fenda_', ('pintura',), FN, -.2); recorte('frente', [(-.01, .252), (.06, .252), (.06, .262), (-.01, .262)], 'fenda_', ('pintura',), FN, -.2)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .80
YC = np.linspace(1.5, 2.1, 1201); YC = float(YC[np.argmax(F(np.full(1201, .640), YC, np.full(1201, .643)) > 0)])      # onde a frincha do capo encontra o farol
recorte('cima', [(-.01, 1.040), (.25, 1.020), (.48, .962), (.62, .890), (.716, .790), (.700, .690), (.58, .790), (.42, .850), (.20, .890), (-.01, .900)], 'plastico', ('pintura',), CP)
recorte('cima', [(-.01, .962), (.20, .950), (.42, .905), (.58, .832), (.682, .730), (.650, .50), (.606, .26), (.574, .110), (.560, .058), (.44, .088), (.20, .112), (-.01, .118)], 'plastico_', ('pintura', 'plastico'), CP); recorte('cima', [(-.01, .930), (.20, .918), (.41, .874), (.56, .806), (.648, .714), (.622, .50), (.580, .275), (.549, .135), (.534, .092), (.42, .118), (.20, .140), (-.01, .145)], 'vidro', ('plastico_',), CP)
linha('cima', suave([(.738, .82), (.737, .95), (.730, 1.15), (.712, 1.35), (.688, 1.52), (.655, YC - .02), (.640, YC + .02)], 4, False), .006, 'junta', ('pintura',), lambda c: c.z > .635)
# ---- traseira
TR = lambda c: c.y < -1.25
OC = arred([(-.60, .934), (.42, .936), (.590, .944), (.662, .972), (.684, 1.030), (.668, 1.150), (.645, 1.225), (.610, 1.250), (-.60, 1.262)], .03)
recorte('tras', OC, 'moldura', ('pintura',), TR, -.25); recorte('lado', [(-1.0, 1.4), (-1.555, 1.4), (-1.535, 1.240), (-1.548, 1.190), (-1.569, 1.147), (-1.611, 1.066), (-1.665, .975), (-1.690, .948), (-1.725, .926), (-1.79, .916), (-1.0, .90)], 'pintura', ('moldura',), lambda c: c.x > .48, -1.0); recorte('tras', menor(OC, .046), 'vidro', ('moldura',), TR, .02)
FT = arred([(-1.640, .690), (-1.632, .715), (-1.650, .760), (-1.700, .812), (-1.765, .838), (-2.2, .850), (-2.2, .690)], .016); recorte('lado', FT, 'canto_t', ('pintura',), lambda c: c.x > .40, -1.0)
recorte('tras', arred([(.440, .715), (.470, .692), (1.0, .690), (1.0, .852), (.480, .848), (.445, .815)], .016), 'luz_travao', ('canto_t',), None, -1.0); recorte('tras', [(.40, .60), (.630, .60), (.640, .90), (.40, .90)], 'luz_presenca', ('luz_travao',), None, -1.0)
recorte('lado', arred([(-1.688, .762), (-1.704, .792), (-1.740, .822), (-1.780, .832), (-1.895, .838), (-1.895, .768)], .006), 'luz_pisca_dir', ('luz_travao',), lambda c: c.x > .650, -1.0)
recorte('tras', arred([(.468, .776), (.618, .776), (.622, .834), (.485, .831), (.468, .815)], .008), 'luz_marcha_atras', ('luz_presenca',), None, -1.0)
linha('tras', [(-.01, .640), (.45, .641), (.605, .643), (.624, .655), (.636, .76), (.648, .88), (.650, .935)], .007, 'junta', ('pintura', 'canto_t', 'luz_travao', 'luz_presenca', 'luz_marcha_atras', 'luz_pisca_dir'), TR)
linha('cima', [(-.01, -1.392), (.40, -1.388), (.56, -1.372), (.612, -1.345), (.640, -1.300)], .006, filtro=lambda c: c.z > 1.18)
CH = arred([(-.30, .706), (.283, .706), (.300, .722), (.294, .858), (.274, .878), (-.30, .878)], .014); recorte('tras', CH, 'chapa_', ('pintura',), TR)
# ---- a pintura do Canidio: base branca, guarda-lamas e traseira cor de laranja, faixas verdes nas portas e no tejadilho
P1 = ('pintura', 'canto', 'canto_t')
B0, B1 = [(-.52, .15), (-1.19, .90), (-1.455, 1.130), (-1.500, 1.200)], [(.02, .15), (-.70, .93)]      # beira de tras e da frente da faixa larga
recorte('lado', B0 + [(-1.62, 1.225), (-2.3, 1.10), (-2.3, .10)], LAR, P1, None, -1.0)
recorte('lado', B0 + [(-1.44, 1.245), (-1.10, 1.245)] + B1[::-1], VRD, P1, lambda c: c.x > .5, .0); recorte('lado', [(.40, .15), (.235, .15), (-.52, .955), (-.36, .955)], VRD, P1, lambda c: c.x > .5, .0)
recorte('tras', [(-.01, .10), (.62, .10), (.46, .30), (.36, .640), (.425, .640), (.425, 1.30), (-.01, 1.30)], 'branco_', (LAR,), lambda c: c.y < -1.5, .0)
recorte('lado', suave([(.650, .905), (.715, .835), (.80, .760), (.91, .680), (1.02, .585), (1.13, .51)], 4, False) + [(1.45, .52), (1.45, .05), (2.3, .05), (2.3, 1.05), (.650, 1.05)], LAR, P1, lambda c: c.y > .50 and c.x > .34, -1.0)
recorte('cima', [(-.01, 2.3), (.40, 2.3), (.42, 1.95), (.50, 1.50), (.61, 1.00), (.70, .76), (.70, .48), (-.01, .48)], 'branco_', (LAR,), lambda c: c.z > .60, .02)
recorte('frente', [(-.01, .0), (.37, .0), (.40, .40), (.41, .80), (-.01, .80)], 'branco_', (LAR,), FN, -.2)
for x0, x1, m in ((-.01, .165, VRD + '2'), (.205, .60, VRD)): recorte('cima', [(x0, -1.00), (x1, -1.00), (x1, -.66), (x0, -.66)], m, P1, lambda c: c.z > 1.24)
recorte('lado', circulo(-.330, .762, .079, 40, .029), 'puxa_', TINTA)
for f in b.faces:      # fundo do carro
    if f.normal.z < -.9 and f.calc_center_median().z < .20: f[CAMADA] = NOMES.index('cava')      # trocado por uma chapa lisa
# ---- espelhar e separar por zona
bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4])
Z = {}
for f in b.faces: Z.setdefault(NOMES[f[CAMADA]], []).append([tuple(v.co) for v in f.verts])
print({k: len(v) for k, v in Z.items()}, 'recortes: %.0f s' % (time.time() - T0))
def zona(nome, desvio=0.0):
    """Vertices e faces de uma zona, nos dois lados, deslocados ao longo da normal da carrocaria."""
    v, f, ix = [], [], {}
    for s in (1, -1):
        for q in Z.get(nome, []):
            t = []
            for p in q:
                k = (round(p[0] * s, 5) + 0.0, round(p[1], 5), round(p[2], 5))
                if k not in ix: ix[k] = len(v); v.append((p[0] * s, p[1], p[2]))
                t.append(ix[k])
            t = t if s > 0 else t[::-1]
            if len(set(t)) > 2: f.append(t)
    P = np.array(v); A = P.copy(); A[:, 0] = np.abs(A[:, 0]); n = grad(A); n[:, 0] *= np.where(P[:, 0] < 0, -1, 1); n /= np.linalg.norm(n, axis=1)[:, None]; return P + n * desvio, f, n
def obj(nome, v, f, mat, n=None):
    us = sorted({i for q in f for i in q}); ix = {a: k for k, a in enumerate(us)}; v = [v[i] for i in us]; f = [[ix[i] for i in q] for q in f]; n = None if n is None else [n[i] for i in us]
    me = bpy.data.meshes.new(nome); me.from_pydata([tuple(p) for p in v], [], f); me.validate(); me.update(); me.shade_smooth()
    if n is not None: me.normals_split_custom_set_from_vertices([tuple(p) for p in n])
    o = bpy.data.objects.new(nome, me); COL.objects.link(o); return K._reg(o, mat)
def bordo(f):
    c = {}
    for q in f:
        for a, d in zip(q, q[1:] + q[:1]): c[(a, d)] = 1
    return [(a, d) for a, d in c if (d, a) not in c]
def relevo(nome, h, mat, saia=None):      # zona saliente (h > 0) ou recuada (h < 0), com as paredes a volta
    v, f, n = zona(nome, h); v0, _, _ = zona(nome); obj(nome, v, f, mat, n); B = bordo(f); k = len(v)
    if B: obj(nome + '_b', np.concatenate([v, v0]), [(d, a, a + k, d + k) if h > 0 else (d, a, a + k, d + k) for a, d in B if not (abs(v[a][0]) < 1e-3 and abs(v[d][0]) < 1e-3)], saia or mat)
MAT = {}; ext0 = None; K.preparar(MAT, None)
K.COR.update(pintura=((.80, .775, .69), .1, .32), pintura_laranja=((.62, .135, .018), .1, .32), pintura_verde=((.115, .36, .045), .1, .32), pintura_verde2=((.028, .135, .045), .1, .32), vidro=((.012, .014, .016), 0, .03), junta=((.004, .004, .004), 0, .9), plastico=((.016, .016, .017), 0, .55), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.42, .008, .008), 0, .1), luz_travao=((.42, .008, .008), 0, .1), luz_pisca_esq=((.75, .22, .01), 0, .15), luz_pisca_dir=((.75, .22, .01), 0, .15), luz_marcha_atras=((.75, .75, .75), 0, .12), jante=((.46, .47, .49), .5, .36), jante_escura=((.03, .03, .032), .3, .5), pneu=((.014, .014, .014), 0, .85), farol_fundo=((.50, .51, .53), .8, .22))
K.COR.update(pneu_sulco=((.004, .004, .004), 0, .9), emblema=((.05, .05, .055), .5, .3), letras=((.035, .036, .038), .2, .35), letra_cinza=((.30, .30, .30), 0, .5))
def lente(m, a): x = K.mat(m); x.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; x.surface_render_method = 'BLENDED'
lente('farol_vidro', .20)
Z['pintura'] += Z.pop('canto', []) + Z.pop('canto_t', []) + Z.pop('branco_', []); Z['plastico'] += Z.pop('plastico_', []) + Z.pop('moldura', [])
for n in TINTA + ('vidro', 'plastico'): v, f, nn = zona(n); obj(n, v, f, n, nn)
for n in ('luz_presenca', 'luz_travao'): v, f, nn = zona(n, .004); obj(n, v, f, n, nn)
v, f, nn = zona('luz_marcha_atras', .004); obj('luz_marcha_atras', v, f, 'luz_marcha_atras', nn)
relevo('junta', -.005, 'junta'); relevo('saia', .010, 'plastico'); relevo('grelha_baixa', -.035, 'junta', 'plastico'); relevo('chapa_', -.014, 'pintura'); relevo('nicho', -.028, 'plastico', 'pintura'); relevo('fenda_', -.020, 'junta', 'plastico'); v, f, nn = zona('aro_farol', -.003); obj('aro_farol', v, f, 'junta', nn); relevo('puxa_', -.014, 'plastico')
Z['farol_t'] = list(Z['farol_']); relevo('farol_t', -.045, 'farol_fundo', 'farol_fundo')
v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
v, f, nn = zona('pisca_', .001)      # canto cor de ambar, que e o pisca
for s, m in ((1, 'luz_pisca_dir'), (-1, 'luz_pisca_esq')): obj('canto', v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
v, f, nn = zona('luz_pisca_dir', .004)
for s, m in ((1, 'luz_pisca_dir'), (-1, 'luz_pisca_esq')): obj(m, v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
K.COR['fundo_chapa'] = ((.018, .019, .021), 0, 1.0)
for n in TINTA + ('plastico', 'junta'):      # avesso da chapa a volta do habitaculo, para as frinchas nao deixarem ver a rua por dentro
    v, f, nn = zona(n, -.007); f = [q[::-1] for q in f if min(v[i][2] for i in q) > .84 and v[q[0]][1] < .86]; obj('avesso', v, f, 'fundo_chapa', -nn)
def _acha(x, z, s):      # y da carrocaria em (x, z), do lado da frente (s = 1) ou de tras (-1)
    a, c = 0.0, 2.25 * s
    for _ in range(40):
        m = (a + c) / 2
        if F(np.array([abs(x)]), np.array([m]), np.array([z]))[0] < 0: a = m
        else: c = m
    return a
def _lado(y, z):
    a, c = 0.0, 1.0
    for _ in range(40):
        m = (a + c) / 2
        if F(np.array([m]), np.array([y]), np.array([z]))[0] < 0: a = m
        else: c = m
    return a
def _cima(x, y):
    a, c = .4, 1.6
    for _ in range(40):
        m = (a + c) / 2
        if F(np.array([abs(x)]), np.array([y]), np.array([m]))[0] < 0: a = m
        else: c = m
    return a
def para_fora(n=1):      # pecas da roda: normais viradas para +X
    for o in K.NOVOS[-n:]:
        if sum(p.normal.x * p.area for p in o.data.polygons) < 0: o.data.flip_normals()
def _tras(x, z): return _acha(x, z, -1)
for s in (-1, 1):
    # farol: reflector do medio ao meio, maximo para dentro e pisca cor de laranja no canto
    def refl(x, z, w, h, fundo=.040):
        c = Vector((s * x, _acha(x, z, 1) - .010, z)); n = 20; A = [[(q * w * math.cos(t), -d, q * h * math.sin(t)) for t in [2 * math.pi * i / n for i in range(n)]] for q, d in ((1, 0), (.92, .008), (.72, .022), (.42, .034), (.18, fundo))]; v = [c + Vector(p) for a in A for p in a]
        K.malha('reflector', v, [(n * i + j, n * i + (j + 1) % n, n * i + n + (j + 1) % n, n * i + n + j) for i in range(4) for j in range(n)] + [tuple(range(4 * n, 5 * n))], 'luz_medios', True); sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
        K.torno(c + Vector((0, -.016, 0)), [(-.012, .0005), (-.011, .008), (-.004, .013), (.010, .013)], 'cromado', K.rot(0, 0, 180), 16, frente=False)
    refl(.545, .596, .095, .040, .044)      # um so refletor largo, com a lampada ao meio
    for i in range(17):      # estrias do vidro
        q = .418 + i * .0155; z0, z1 = .556, .634 - .020 * max(0, (.455 - q) / .04); K.tubo([(s * q, _acha(q, z, 1) + .0006, z) for z in (z0, (z0 + z1) / 2, z1)], .0013, 'farol_vidro', 5)
    # farol de nevoeiro oval, com uma lamina da cor do carro a atravessar o nicho
    q = Vector((s * .562, _acha(.562, .373, 1) - .012, .373)); K.torno(q, [(-.004, .0005), (-.003, .018), (.003, .027), (.012, .030)], 'farol_fundo', K.rot(0, 0, 180 - s * 10), 24, (1.35, .92), frente=False); K.torno(q, [(-.0075, .0005), (-.0065, .018), (-.002, .0265)], 'farol_vidro', K.rot(0, 0, 180 - s * 10), 24, (1.35, .92), frente=False)
    for x0, x1 in ((.470, .524), (.600, .664)):
        K.loft([[(s * x, _acha(x, .376, 1) - d, .376 + h) for h, d in ((-.006, .024), (-.007, .003), (.007, .003), (.006, .024))] for x in (x0, (x0 + x1) / 2, x1)], 'pintura_laranja', 0); sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
    # espelho na cor do carro, na ponta da janela
    y0 = .545; x0 = _lado(y0, .885); zz = .932; K.loft([[(s * x, y + r * math.cos(a), z + r * .7 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]] for x, y, z, r in ((x0 - .006, y0, .897, .038), (x0 + .025, y0 - .008, .902, .036), (x0 + .060, y0 - .016, .912, .034))], 'plastico', 1, True)
    def aro(x, y, z, a, h): return [(s * x, y + q * a, z + w * h) for q, w in ((-1, -.85), (-.7, -1), (.4, -.92), (.9, -.6), (1, 0), (.9, .55), (.4, .90), (-.7, 1), (-1, .85))]
    K.loft([aro(x, y0 - .03 + d, zz, a, h) for x, d, a, h in ((x0 + .040, .006, .032, .046), (x0 + .052, 0, .046, .060), (x0 + .13, -.008, .048, .065), (x0 + .195, -.020, .042, .060), (x0 + .214, -.028, .028, .046))], 'pintura', 1, True)
    K.caixa((s * (x0 + .125), y0 - .087, zz), (.135, .003, .100), 'espelho', .001, K.rot(0, 0, -s * 3))
    # puxador, fechadura e friso das portas
    y1, z1 = -.330, .762; x1 = _lado(y1, z1); K.caixa((s * (x1 - .001), y1 + .012, z1 + .007), (.016, .112, .026), 'pintura', .006); K.torno((s * (x1 - .006), y1 - .054, z1 - .004), [(-.004, .011), (.001, .010), (.001, .0005)], 'cromado', K.rot(0, 0, -s * 90), 16, frente=False)
    for ya, yb in ((-.920, -.497), (-.489, .790), (.798, .892)):
        Y = [ya + (yb - ya) * i / 6 for i in range(7)]; K.loft([[(s * (_lado(y, .497 + h) + d), y, .497 + h) for h, d in ((-.022, 0), (-.018, .008), (-.007, .010), (.007, .010), (.018, .008), (.022, 0))] for y in Y], 'plastico', 0); sum((p.normal.x * s) * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
        for y, w in ((ya, -1), (yb, 1)): K.caixa((s * (_lado(y, .497) + .0035), y - w * .002, .497), (.013, .004, .038), 'plastico', 0)
    K.texto('VTEC', (s * (_lado(-.690, .442) + .0015), -.690, .442), .046, 'letra_cinza', K.rot(0, 0, 90 * s), .0012, .15)
# laminas da entrada de ar de baixo
for z in (.318, .352, .386): K.tubo([(x, _acha(abs(x), z, 1) - .012, z) for x in [-(z + .02) * .95 + (z + .02) * 1.9 * q / 12 for q in range(13)]], .0055, 'plastico', 6)
def emblema(c, T, e=1.0):      # H cromado dentro de uma moldura em trapezio
    M = Matrix.Translation(Vector(c)) @ T.to_4x4(); g = lambda P, r: K.tubo([M @ Vector((x * e, -.002, z * e)) for x, z in P], r * e, 'cromado', 6)
    M_ = arred([(-.0310, .0250), (.0310, .0250), (.0240, -.0250), (-.0240, -.0250)], .007); g(M_ + M_[:1], .0021)
    for s in (-1, 1): g([(s * .0195, .0190), (s * .0150, .004), (s * .0140, -.004), (s * .0150, -.0190)], .0032)
    g([(-.0150, 0), (.0150, 0)], .0030)
emblema((0, _acha(0, .627, 1) + .001, .627), K.rot(-42, 0, 180), 1.05); emblema((0, _tras(0, .912) - .002, .912), K.rot(-24), .95)
K.caixa((0, 0, .172), (1.36, 3.55, .012), 'junta', 0)
K.texto('CIVIC', (-.345, _tras(.345, .862) - .002, .862), .024, 'letras', K.rot(-12), .003); K.texto('VTi', (.362, _tras(.362, .862) - .002, .862), .026, 'vermelho', K.rot(-12), .003)
for s in (-1, 1):      # letras da porta, inventadas por nos
    G = lambda y, z, d=.002: (s * (_lado(y, z) + d), y, z)
    K.texto('CANIDIO', G(.545, .672), .058, 'letras', K.rot(0, 0, 90 * s), .0015, .1); K.texto('VILA MAIOR', G(.560, .612), .030, 'letra_cinza', K.rot(0, 0, 90 * s), .0015, .1); K.caixa(G(.560, .585, .0005), (.0016, .26, .006), 'pintura_laranja', 0)
# aileron de origem no topo do vidro, no tejadilho
S_ = []
for i in range(17):
    x = -.650 + 1.30 * i / 16; u = abs(x) / .650; y0 = -1.400 - .015 * u ** 2; zt = _cima(abs(x), y0); y2 = -1.690 + .125 * u ** 3; zy = _cima(min(abs(x), .60), max(y2, -1.56)); z2 = zt + .004 - .085 * u ** 3; S_.append([(x, y0, zt + .001), (x, (y0 + y2) / 2, (zt + z2) / 2 + .016 - .004 * u), (x, y2 + .012, z2 + .012), (x, y2, z2 + .003), (x, y2 + .010, z2 - .010 - .012 * u ** 4), (x, (y0 + y2) / 2, (zt + z2) / 2 - .032 - .020 * u ** 4), (x, y0, zt - .034)])
K.loft(S_, 'pintura', 1, True); K.caixa((0, -1.684, S_[8][4][2] - .001), (.36, .016, .012), 'luz_travao', .003, K.rot(-10))
# escovas, antena e limpa-vidros de tras
for x0, y0, x1, y1 in ((-.52, .835, .04, .935), (.08, .925, .60, .770)):
    P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in [i / 8 for i in range(9)]]; K.tubo([(x, y - .012 * math.sin(math.pi * i / 8), _cima(x, y - .012 * math.sin(math.pi * i / 8)) + .012) for i, (x, y) in enumerate(P)], .0065, 'plastico', 6)
y = .13; x = -.575; K.tubo([(x, y, _cima(x, y) + .006), (x, y - .20, _cima(x, y) + .14), (x, y - .62, _cima(x, y) + .38)], .0024, 'junta', 6); K.torno((x, y, _cima(x, y) + .009), [(-.002, .011), (.008, .009), (.016, .0005)], 'plastico', K.rot(90), 16)
pt = lambda x, z, d=.014: (x, _tras(x, z) - d, z); K.tubo([pt(.0, 1.010), pt(-.13, 1.026), pt(-.26, 1.040), pt(-.40, 1.048)], .0065, 'junta', 6); K.torno(pt(.0, 1.004, .010), [(-.018, .0005), (-.016, .017), (.012, .022)], 'plastico', K.rot(-35), 20)
for s in (-1, 1):
    fio = lambda P, r, m: K.tubo(P, r, m, 6)
    K.caixa((s * .22, 1.09, _cima(.22, 1.09) + .004), (.022, .016, .010), 'plastico', .003); K.torno((s * .22, 1.085, _cima(.22, 1.09) + .008), [(-.004, .0005), (-.004, .003), (.004, .004)], 'cromado', None, 10)
    K.torno((s * .12 - .10, .950, _cima(abs(s * .12 - .10), .950) + .004), [(-.006, .015), (.010, .013), (.014, .0005)], 'plastico', K.rot(90), 14)
    fio([(s * .588, .02 - i * .14, _cima(.588, .02 - i * .14) + .0015) for i in range(10)], .004, 'junta')      # calha do tejadilho
    K.caixa((s * .70, -EIXO - RP - .012, .225), (.165, .010, .130), 'plastico', .003, K.rot(-6))
for i in range(11): x = -.45 + i * .09; K.caixa((x, .985 - .10 * abs(x) ** 2, _cima(abs(x), .985 - .10 * abs(x) ** 2) + .001), (.062, .010, .004), 'junta', .001)      # respiradouro na base do para-brisas
TD = arred([(-1.550, .733), (-1.392, .725), (-1.382, .862), (-1.540, .874)], .03); K.tubo([(-_lado(y, z) - .0008, y, z) for y, z in TD + TD[:1]], .0022, 'junta', 6)      # tampa do deposito, do lado esquerdo
K.torno((.10, -1.60, .245), [(-.24, .0005), (-.23, .065), (.23, .065), (.24, .0005)], 'interior_aluminio', K.rot(0, 0, 90), 20, (1, .75), frente=False); K.tubo([(-.10, .80, .19), (-.10, -.9, .20), (-.10, -1.55, .245)], .022, 'interior_aluminio', 8); K.tubo([(-.66, -EIXO, .265), (.66, -EIXO, .265)], .028, 'plastico', 10)
K.ponteira(.42, -1.985, .245, .034, .26, 'cromado')
b.free(); g = list(K.NOVOS); K.NOVOS.clear()
def junta_tudo(L, nome): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome; return o
ext = junta_tudo(g, 'exterior'); K.matriculas([[.462, 1, 0], [.792, -1, -4]], ext)
for s in (-1, 1):      # cavas das rodas, abertas para fora
    for e in (EIXO, -EIXO):
        a = [math.radians(-28 + i * 236 / 24) for i in range(25)]; A = [(s * .83, e + (RP + .004) * math.cos(t), PNEU + (RP + .004) * math.sin(t)) for t in a]; B = [(s * .54, y, z) for _, y, z in A]; me = bpy.data.meshes.new('cava')
        me.from_pydata([(s * min(.86, _lado(y, max(.17, z)) - .004), y, z) for _, y, z in A] + B + [(s * .54, e, .30)], [], [(i, i + 1, i + 26, i + 25) for i in range(24)] + [(i + 25, i + 26, 50) for i in range(24)]); c = Vector((s * .76, e, .30))
        if sum((c - p.center).normalized().dot(p.normal) * p.area for p in me.polygons) < 0: me.flip_normals()
        o = bpy.data.objects.new('cava', me); COL.objects.link(o); me.shade_smooth(); me.set_sharp_from_angle(angle=.8); K._reg(o, 'junta')
K.juntar_ao(ext)
def vazio(n): e = bpy.data.objects.new(n, None); COL.objects.link(e); return e
R = K.rot(0, 0, -90); w = vazio('roda'); r = PNEU; J = .196      # com esta rotacao o eixo Y local passa a +X
K.torno((0, 0, 0), [(-.074, J), (-.088, J + .026), (-.091, r * .87), (-.085, r * .965), (-.070, r), (.070, r), (.085, r * .965), (.091, r * .87), (.088, J + .026), (.074, J)], 'pneu', R, 64, frente=False)
for q in (-.050, -.017, .017, .050): K.torno((q, 0, 0), [(-.0035, r + .0006), (.0035, r + .0006)], 'pneu_sulco', R, 64, frente=False)
K.torno((0, 0, 0), [(.076, J + .002), (.070, J - .006), (.056, J - .012), (-.074, J - .016)], 'jante_escura', R, 56, frente=False); K.virar(K.NOVOS[-1]) if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) * p.area for p in K.NOVOS[-1].data.polygons) > 0 else None
# tampao de oito raios largos: a chapa e recortada em 2D e depois ganha a curva do perfil
from shapely.geometry import Point, MultiPoint, Polygon as PG; from shapely.ops import triangulate; from shapely import affinity
H = curva([(0, .0850), (.030, .0855), (.080, .0870), (.110, .0840), (.140, .0800), (.165, .0800), (.180, .0815), (J - .002, .0800)])
def alt(y, z):      # cada braco sai do cubo e enrola-se ate a beira, com uma aresta viva de um lado e a cair suavemente do outro
    q = math.hypot(y, z); u = ((math.atan2(z, y) + 9.0 * max(0, q - .060) + 2 * math.pi) / (2 * math.pi / 5)) % 1; w = min(1, max(0, (q - .070) / .040)) * min(1, max(0, (J - .008 - q) / .025)); return float(H(q)) + w * (.0085 * (1 - u) - .0060 if u > .10 else -.0060 + .0085 * u / .10 * .9)
def espiral(r0, r1, g0, g1): return [(q * math.cos(g), q * math.sin(g)) for q, g in ((r0 + (r1 - r0) * i / 10, g0 + (g1 - g0) * i / 10) for i in range(11))]
F0 = PG([(q * math.cos(g - 9.0 * (q - .060)), q * math.sin(g - 9.0 * (q - .060))) for q, g in [(.112 + .054 * i / 10, .16 + .30 * (i / 10) ** 1.5) for i in range(11)] + [(.166 - .054 * i / 10, 1.02 - .10 * i / 10) for i in range(11)]]).buffer(-.005).buffer(.005, 6); FUROS = [affinity.rotate(F0, 72 * i, origin=(0, 0)) for i in range(5)]; S = Point(0, 0).buffer(J - .002, 24)
for q in FUROS: S = S.difference(q)
for i in range(4): S = S.difference(Point(.050 * math.cos(math.radians(90 * i + 45)), .050 * math.sin(math.radians(90 * i + 45))).buffer(.0125, 5))
RAIOS_ = [(q, 60 if q < .07 else 90 if q < .12 else 120) for q in (.036, .058, .068, .078, .088, .098, .108, .118, .128, .138, .148, .158, .168, .178, .186)]
P = [q for r_ in [S.exterior, *S.interiors] for q in r_.segmentize(.007).coords[:-1]] + [(0, 0)] + [(q * math.cos(a), q * math.sin(a)) for q, n in RAIOS_ for a in [2 * math.pi * k / n - 9.0 * max(0, q - .060) for k in range(n)] if S.buffer(-.002).contains(Point(q * math.cos(a), q * math.sin(a)))]
v, f = [], []; ix = {}
for T in triangulate(MultiPoint(P)):
    if not S.contains(T.representative_point()): continue
    t_ = []
    for a, c in list(T.exterior.coords)[:3]:
        k = (round(a, 6), round(c, 6))
        if k not in ix: ix[k] = len(v); v.append((alt(a, c), a, c))
        t_.append(ix[k])
    a, c, d = [Vector(v[i]) for i in t_]; f.append(t_ if (c - a).cross(d - a).x > 0 else t_[::-1])
K.malha('tampao', v, f, 'jante', True)
for q in FUROS + [Point(.050 * math.cos(math.radians(90 * i + 45)), .050 * math.sin(math.radians(90 * i + 45))).buffer(.0125, 5) for i in range(4)]:      # espessura em cada furo, virada para dentro do furo
    C = list(q.exterior.coords)[:-1]; n = len(C); m = q.centroid; v = [(alt(a, c), a, c) for a, c in C] + [(alt(a, c) - .018, m.x + (a - m.x) * .92, m.y + (c - m.y) * .92) for a, c in C]; K.malha('furo', v, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], 'jante', True); o = K.NOVOS[-1]
    if sum(p.normal.dot(Vector((0, m.x - p.center.y, m.y - p.center.z))) * p.area for p in o.data.polygons) < 0: o.data.flip_normals()
K.torno((0, 0, 0), [(.048, .170), (.052, .140), (.056, .095), (.064, .070), (.064, .0005)], 'jante_escura', R, 40, frente=False); para_fora()      # jante de chapa, que se ve pelos furos
K.torno((0, 0, 0), [(.074, J + .006), (.082, J + .004), (.0835, J), (.0815, J - .006), (.0765, J - .008)], 'jante', R, 64, frente=False); para_fora()
K.torno((.0862, 0, 0), [(.0012, .022), (.0012, .0185), (-.001, .0185)], 'cromado', R, 32, frente=False); para_fora(); K.tubo([(.0866, .010 * math.cos(q), .010 * math.sin(q)) for q in [math.radians(50 + 260 * i / 14) for i in range(15)]], .0022, 'cromado', 6)
for i in range(4): q = math.radians(90 * i + 45); K.torno((.0760, .050 * math.cos(q), .050 * math.sin(q)), [(.004, .009), (-.004, .008), (-.005, .0005)], 'jante_escura', R, 6, frente=False); para_fora()      # porcas
K.tubo([(.074, .180 * math.cos(1), .180 * math.sin(1)), (.088, .174 * math.cos(1), .174 * math.sin(1))], .0032, 'junta', 6)      # valvula
for q in (.216, .222, .252): K.torno((0, 0, 0), [(.0892 if q < .24 else .0902, q - .0012), (.0908 if q < .24 else .0920, q), (.0892 if q < .24 else .0902, q + .0012)], 'pneu', R, 64, frente=False); para_fora()      # frisos do flanco
for i in range(56):      # rasgos transversais do piso
    a = 2 * math.pi * i / 56
    for q, e in ((-.064, .7), (.064, -.7), (0, .3)): K.caixa((q, (r + .0002) * math.cos(a), (r + .0002) * math.sin(a)), (.024, .0016, .0032), 'pneu_sulco', 0, Matrix.Rotation(a, 4, 'X') @ Matrix.Rotation(e * .5, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
K.grupo('roda_malha', w)
ext.data.validate(); t = vazio('travao'); K.travao(t, .131, 'preto'); inn = vazio('interior'); interiores.fazer('canidio', K, ext, inn)
q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)]); print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
for m in list(bpy.data.materials):
    m.use_backface_culling = True
    if m.name.startswith('luz_'): e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = e.inputs['Base Color'].default_value; e.inputs['Emission Strength'].default_value = 1
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True)
if len(sys.argv) > 2: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
