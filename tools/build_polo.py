#!/usr/bin/env python3
"""Refaz o Volkswagen Polo 9N3 (2006) de 5 portas a partir do modelo "VW Polo 9N3 (Facelift)" de Starchy (Sketchfab, CC BY-NC 4.0) e exporta-o no formato do jogo.
Uso: build_polo.py saida.glb [saida.blend]        (precisa de bpy, numpy, scipy e scikit-image)
O modelo original tem poucas faces, com arestas e covas a vista. Os perfis (lado, frente, traseira e largura), as janelas, as luzes, a grelha e os frisos foram medidos nele, a escala de 1,1095,
e a carrocaria e gerada de novo, lisa e fechada, pelo metodo do build_golf.py. Medidas da ficha publica: 3,916 x 1,650 x 1,467 m; 2,460 m entre eixos.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator as PC
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pecas_carro as K, interiores
EIXO, RP, PNEU, ZR = 1.230, .326, .2975, .290
def curva(P): P = sorted(P); return PC([p[0] for p in P], [p[1] for p in P], extrapolate=True)
TOPO = curva([(-2.0, 1.215), (-1.70, 1.312), (-1.40, 1.385), (-1.20, 1.418), (-.90, 1.447), (-.60, 1.463), (-.30, 1.467), (-.05, 1.460), (.12, 1.440), (.26, 1.403), (.42, 1.332), (.60, 1.238), (.78, 1.136), (.94, 1.040), (1.06, .984), (1.20, .955), (1.40, .918), (1.55, .884), (1.70, .838), (1.80, .797), (1.87, .758), (1.93, .712), (2.0, .65), (2.1, .55)])
FRENTE = curva([(.05, 1.86), (.17, 1.950), (.21, 1.975), (.27, 1.995), (.35, 2.008), (.43, 2.012), (.50, 2.010), (.55, 2.000), (.60, 1.985), (.66, 1.960), (.72, 1.925), (.78, 1.86), (.84, 1.75), (.92, 1.50), (1.5, .90)])
TRAS = curva([(.05, 1.74), (.17, 1.800), (.21, 1.825), (.27, 1.846), (.35, 1.862), (.45, 1.870), (.53, 1.868), (.585, 1.850), (.615, 1.815), (.65, 1.798), (.75, 1.796), (.86, 1.800), (.93, 1.793), (.97, 1.772), (1.02, 1.738), (1.10, 1.688), (1.20, 1.622), (1.30, 1.552), (1.38, 1.490), (1.5, 1.39)])
LARGO = curva([(.05, .74), (.17, .790), (.24, .806), (.36, .817), (.50, .823), (.64, .823), (.76, .818), (.86, .805), (.95, .781), (1.05, .742), (1.20, .682), (1.32, .628), (1.42, .574), (1.55, .50)])
def smax(L, k):
    r = L[0]
    for b in L[1:]: h = np.maximum(k - np.abs(r - b), 0) / k; r = np.maximum(r, b) + h * h * k * .25
    return r
def F(x, y, z):
    a = np.abs(x); u = a / .823
    cava = sum(.017 * np.exp(-((np.hypot(y - s * EIXO, z - ZR) - RP - .025) / .055) ** 2) for s in (-1, 1)) * (z < .95)
    aperto = .060 * np.clip((y - .85) / 1.15, 0, 1) ** 1.8 + (.055 + .030 * np.clip((z - .75) / .5, 0, 1)) * np.clip((-y - .8) / 1.05, 0, 1) ** 1.6
    lado = a - LARGO(z) - cava + aperto
    frente = y - FRENTE(z) + .055 * u ** 2 + .30 * u ** 6
    tras = -y - TRAS(z) + .035 * u ** 2 + .24 * u ** 7
    vidro = np.clip((y - .15) / .6, 0, 1) * .13 * (a / .7) ** 2
    capo = np.clip((y - 1.02) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .5)) + (.022 + .022 * capo) * (a / .65) ** 2.4
    topo = topo - .007 * capo * np.exp(-((a - .34 - .16 * np.clip(1.95 - y, 0, 1)) / .035) ** 2)      # vincos do capo
    topo = topo * np.where((y > .15) & (y < 1.04), .86, 1.0)
    return smax([smax([lado, topo], .075), smax([frente, tras, .165 - z], .03)], .045)
def grad(P, h=1e-3):
    g = np.stack([F(*(P + np.eye(3)[i] * h).T) - F(*(P - np.eye(3)[i] * h).T) for i in range(3)], 1) / (2 * h); return g
def casca(d=.026):
    X = np.arange(-d, .96, d); Y = np.arange(-2.17, 2.20, d); Z = np.arange(.10, 1.56, d); G = np.meshgrid(X, Y, Z, indexing='ij'); V, T, _, _ = marching_cubes(F(*G), 0); V = V * d + np.array([X[0], Y[0], Z[0]])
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
def linha(vista, P, larg=.005, nome='junta', so=('pintura',), filtro=None):
    """Frincha de largura constante ao longo de uma linha aberta (ou fechada, repetindo o primeiro ponto)."""
    Q = [np.array(p, float) for p in P]; fecha = np.allclose(Q[0], Q[-1]); A, B = [], []
    for i, p in enumerate(Q):
        t0 = Q[i] - Q[i - 1] if i else (Q[0] - Q[-2] if fecha else Q[1] - Q[0]); t1 = Q[i + 1] - Q[i] if i < len(Q) - 1 else (Q[1] - Q[0] if fecha else t0); t0 = t0 / np.linalg.norm(t0); t1 = t1 / np.linalg.norm(t1); m = t0 + t1; m = m / np.linalg.norm(m); n = np.array([-m[1], m[0]]) * larg / 2 / max(.5, m.dot(t0)); A.append(p + n); B.append(p - n)
    recorte(vista, A + B[::-1], nome, so, filtro)
S = lambda px, py: (.065 + (px - 500) * .004186, .726 - (py - 290) * .004186)      # pontos lidos na vista de perfil do modelo original
def circulo(y, z, r, n=40, rz=None): return [(y + r * math.cos(a), z + (rz or r) * math.sin(a)) for a in [i * 2 * math.pi / n for i in range(n)]]
def redondo(c, d, r=.35, n=8): return [(c[0] + d[0] * math.copysign(abs(math.cos(a)) ** r, math.cos(a)), c[1] + d[1] * math.copysign(abs(math.sin(a)) ** r, math.sin(a))) for a in [i * math.pi / 2 / n for i in range(4 * n)]]
# ---- vista de lado: quatro portas
for e in (EIXO, -EIXO): recorte('lado', circulo(e, ZR, RP), 'cava')
JF = suave([S(*p) for p in ((430, 131), (470, 133), (524, 145), (566, 160), (597, 178), (630, 204), (645, 243), (560, 242), (433, 238))], 1); JT = [S(*p) for p in ((422, 131), (424, 238), (330, 232), (240, 226), (176, 221), (170, 214), (173, 196), (184, 170), (199, 147), (212, 140), (250, 137), (330, 133))]
VF = [S(*p) for p in ((440, 139), (470, 141), (521, 153), (560, 167), (590, 184), (620, 206), (633, 236), (560, 234), (444, 231))]; V1 = [S(*p) for p in ((411, 139), (413, 230), (330, 225), (251, 219), (262, 144), (330, 140))]; V2 = [S(*p) for p in ((250, 145), (240, 218), (182, 214), (179, 209), (182, 197), (192, 173), (205, 152), (214, 147))]
recorte('lado', JF, 'preto_brilhante'); recorte('lado', JT, 'preto_brilhante')
for q in (VF, V1, V2): recorte('lado', q, 'vidro', ('preto_brilhante',))
linha('lado', suave([(-.243, 1.405), (-.246, 1.20), (-.252, .97), (-.258, .80), (-.258, .50), (-.252, .34), (-.245, .275)], 3, False), .0055)
linha('lado', suave([(.800, .960), (.835, .86), (.848, .70), (.843, .50), (.826, .36), (.780, .290), (.60, .278), (.20, .275), (-.245, .275), (-.60, .278), (-.78, .290), (-.875, .335)], 3, False), .0055)
linha('lado', suave([(-1.165, 1.375), (-1.255, 1.29), (-1.335, 1.12), (-1.360, 1.00), (-1.345, .88), (-1.285, .765), (-1.17, .675), (-1.03, .575)], 3, False), .0055)
recorte('lado', [(EIXO - RP - .006, .165), (EIXO - RP - .012, .258), (.45, .245), (-.45, .245), (-EIXO + RP + .012, .258), (-EIXO + RP + .006, .165)], 'saia', ('pintura',))
recorte('lado', [(1.775, .513), (1.775, .568), (2.3, .568), (2.3, .513)], 'friso', ('pintura', 'junta'), lambda c: c.x > .42, .0); recorte('lado', [(-1.525, .528), (-1.525, .582), (-2.3, .582), (-2.3, .528)], 'friso', ('pintura', 'junta'), None, .0)
linha('lado', [(EIXO + RP - .02, .500), (1.70, .505), (1.83, .505)], .005); linha('lado', [(-EIXO - RP + .035, .600), (-1.62, .612), (-1.80, .612)], .005)
# ---- frente
FN = lambda c: c.y > 1.15; NOVA = ('pintura', 'junta')
recorte('lado', suave([(1.725, .600), (1.712, .68), (1.685, .76), (1.655, .845), (2.3, .87), (2.3, .600)], 1), 'canto', ('pintura',), lambda c: c.x > .36, .0)
FAROL = suave([(.408, .640), (.428, .700), (.490, .760), (.572, .806), (.66, .826), (.95, .845), (.95, .655), (.72, .648), (.56, .632), (.43, .624)], 2); recorte('frente', FAROL, 'farol_', ('canto',), None, .0)
recorte('frente', [(-.01, .592), (.255, .594), (.290, .606), (.372, .704), (.366, .714), (.20, .718), (-.01, .719)], 'grelha', NOVA, FN)
linha('frente', suave([(-.01, .733), (.20, .732), (.37, .728), (.425, .720)], 3, False), .005, 'junta', ('pintura', 'canto'), FN); linha('frente', [(.302, .598), (.276, .52), (.262, .418)], .004, filtro=FN)
recorte('frente', [(.405, .513), (.95, .513), (.95, .568), (.392, .568)], 'friso', ('pintura', 'junta'), lambda c: c.y > 1.7)
recorte('frente', [(-.01, .288), (.205, .288), (.226, .300), (.256, .394), (.246, .406), (-.01, .406)], 'grelha_baixa', NOVA, FN); recorte('frente', [(.325, .300), (.650, .308), (.700, .324), (.690, .394), (.670, .402), (.318, .402), (.306, .390)], 'grelha_baixa', NOVA, FN)
recorte('frente', [(-.01, .10), (.95, .10), (.95, .192), (-.01, .192)], 'plastico', NOVA, FN)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .75
recorte('cima', [(-.01, 1.085), (.25, 1.072), (.48, 1.035), (.62, .975), (.700, .885), (.655, .835), (.57, .910), (.44, .965), (.25, 1.000), (-.01, 1.015)], 'plastico', ('pintura',), CP)
recorte('cima', [(-.01, 1.025), (.25, 1.012), (.44, .972), (.575, .918), (.668, .838), (.640, .65), (.600, .44), (.562, .262), (.40, .292), (.20, .318), (-.01, .326)], 'preto_brilhante', ('pintura', 'plastico'), CP); recorte('cima', [(-.01, .990), (.25, .977), (.43, .938), (.552, .885), (.636, .815), (.612, .65), (.572, .45), (.540, .294), (.40, .320), (.20, .344), (-.01, .352)], 'vidro', ('preto_brilhante',), CP)
linha('cima', suave([(.708, .92), (.728, 1.10), (.730, 1.30), (.716, 1.50), (.690, 1.64), (.655, 1.73)], 4, False), .0055, filtro=CP)
# ---- traseira
TR = lambda c: c.y < -1.35
MALA = [(-.01, .605), (.440, .605), (.495, .625), (.512, .665), (.520, .962), (.668, .974), (.640, 1.06), (.600, 1.18), (.548, 1.345), (.520, 1.372), (-.01, 1.384)]
recorte('tras', MALA, 'mala', ('pintura', 'junta'), TR); recorte('tras', [(-.01, .985), (.42, .988), (.600, .998), (.622, 1.015), (.612, 1.06), (.575, 1.18), (.525, 1.325), (.500, 1.345), (-.01, 1.362)], 'preto_brilhante', ('mala',), TR)
recorte('tras', [(-.01, 1.018), (.42, 1.020), (.572, 1.028), (.588, 1.045), (.575, 1.09), (.545, 1.18), (.500, 1.298), (.478, 1.315), (-.01, 1.328)], 'vidro', ('preto_brilhante',), TR)
recorte('lado', [(-1.560, .700), (-1.575, .78), (-1.602, .90), (-1.628, .955), (-1.650, .966), (-2.4, .966), (-2.4, .700)], 'luz_presenca', ('pintura', 'junta'), TR, 0.0); recorte('tras', [(.5, .845), (.95, .845), (.95, .98), (.5, .98)], 'luz_travao', ('luz_presenca',), TR); recorte('tras', [(.5, .69), (.60, .69), (.60, .765), (.5, .765)], 'luz_marcha_atras', ('luz_presenca',), TR); recorte('tras', [(.60, .69), (.95, .69), (.95, .765), (.60, .765)], 'luz_pisca_dir', ('luz_presenca',), TR)
linha('tras', MALA[1:-1], .006, 'junta', ('pintura', 'mala', 'luz_travao', 'luz_presenca', 'luz_marcha_atras'), TR); linha('tras', [(-.01, .602), (.44, .602)], .007, 'junta', ('pintura', 'mala'), TR)
recorte('tras', [(-.01, .528), (.95, .528), (.95, .582), (-.01, .582)], 'friso', ('pintura', 'junta'), lambda c: c.y < -1.5, .0)
recorte('tras', [(-.01, .10), (.95, .10), (.95, .212), (-.01, .212)], 'plastico', ('pintura',), TR)
for f in b.faces:      # fundo do carro
    if f.normal.z < -.9 and f.calc_center_median().z < .2: f[CAMADA] = NOMES.index('cava')      # trocado por uma chapa lisa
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
K.COR.update(pintura=((.012, .012, .014), .3, .28), vidro=((.012, .014, .016), 0, .03), junta=((.003, .003, .003), 0, .9), plastico=((.022, .022, .023), 0, .6), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.36, .006, .007), 0, .1), luz_travao=((.42, .006, .007), 0, .1), luz_pisca_esq=((.50, .16, .02), 0, .12), luz_pisca_dir=((.50, .16, .02), 0, .12), luz_marcha_atras=((.55, .55, .55), 0, .12), jante=((.56, .57, .59), .7, .28), jante_escura=((.05, .05, .053), .5, .4), pneu=((.014, .014, .014), 0, .85), pneu_sulco=((.004, .004, .004), 0, .9), farol_fundo=((.34, .35, .36), .6, .3))
def lente(m, a): x = K.mat(m); x.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; x.surface_render_method = 'BLENDED'
lente('farol_vidro', .14)
Z['pintura'] += Z.pop('mala') + Z.pop('canto', [])
for n in ('pintura', 'vidro', 'preto_brilhante', 'plastico', 'luz_presenca', 'luz_travao', 'luz_marcha_atras'): v, f, nn = zona(n); obj(n, v, f, n, nn)
relevo('friso', .008, 'plastico')
relevo('junta', -.005, 'junta'); relevo('saia', .017, 'pintura'); relevo('grelha', -.035, 'junta', 'plastico'); relevo('grelha_baixa', -.05, 'junta', 'plastico')
relevo('farol_', -.045, 'farol_fundo', 'junta'); v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
v, f, nn = zona('luz_pisca_dir', .001)
for s, m in ((1, 'luz_pisca_dir'), (-1, 'luz_pisca_esq')): obj(m, v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
def _acha(x, z, s):      # y da carrocaria em (x, z), do lado da frente (s = 1) ou de tras (-1)
    a, c = 0.0, 2.1 * s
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
def barra(xs, z, h, d, m, saliente):      # friso horizontal que acompanha a frente
    K.loft([[(x, _acha(x, z + a, 1) + saliente + b, z + a) for a, b in ((-h, -d), (-h, 0), (-h * .4, .004), (h * .4, .004), (h, 0), (h, -d))] for x in xs], m, 0)
    if sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) < 0: K.virar(K.NOVOS[-1])
for z, x1 in ((.637, .305), (.678, .335)): barra([-x1 + 2 * x1 * i / 24 for i in range(25)], z, .0085, .03, 'plastico', -.006)
barra([-.352 + .704 * i / 24 for i in range(25)], .711, .004, .03, 'cromado', -.001)
for s in (-1, 1):
    for x, z, r in ((.492, .690, .042), (.612, .722, .054)):      # maximos e medios redondos, com lente e aro
        y = _acha(x, z, 1) - .018; R = K.rot(-14, 0, -s * (8 + 90 * max(0, x - .50))); K.torno((s * x, y, z), [(-.040, .010), (-.036, r * .5), (-.022, r * .82), (0, r)], 'luz_medios', R, 32, frente=False); K.NOVOS[-1].data.flip_normals(); K.torno((s * x, y, z), [(0, r), (.004, r * 1.05), (0, r * 1.12)], 'cromado', R, 32, frente=False); K.torno((s * x, y - .024, z), [(.022, .0005), (.018, .014), (.008, .024), (0, .027)], 'espelho', R, 20, frente=False)
    y = _acha(.690, .735, 1) - .020; K.torno((s * .690, y, .735), [(-.018, .010), (0, .024), (.006, .018), (.008, .0005)], 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq', K.rot(-8, 0, -s * 35), 24, frente=False)
    for i in range(4):      # rede das entradas de ar
        z = .308 + i * .025; K.tubo([(s * x, _acha(x, z, 1) - .022, z) for x in [q * (.205 + i * .008) / 8 for q in range(9)]], .003, 'plastico', 5); K.tubo([(s * x, _acha(x, z + .010, 1) - .022, z + .010) for x in [.330 + q * .34 / 6 for q in range(7)]], .003, 'plastico', 5)
    y = _acha(.545, .352, 1) - .012; [K.torno((s * .545, y, .352), P, m, K.rot(0, 0, -s * 14), 28, frente=f) for P, m, f in (([(-.030, .012), (-.026, .026), (0, .036)], 'luz_medios', None), ([(0, .036), (.004, .040), (-.004, .045)], 'plastico', False), ([(-.001, .036), (.003, .0005)], 'farol_vidro', False))]      # nevoeiro
    # espelho na cor do carro, com o pisca na capa
    zz = .955; x0 = _lado(.64, zz); K.loft([[(s * x, y + r * math.cos(a), z + r * .7 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]] for x, y, z, r in ((x0 - .02, .660, .945, .050), (x0 + .025, .648, .951, .042), (x0 + .060, .635, .963, .040))], 'plastico', 1, True)
    K.loft([[(s * x, max(.555, y + r * math.cos(a)), z + h * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in [i * math.pi / 6 for i in range(12)]] for x, y, z, r, h in ((x0 + .040, .622, .971, .045, .038), (x0 + .055, .618, .977, .070, .062), (x0 + .11, .612, .981, .085, .072), (x0 + .165, .604, .981, .078, .066), (x0 + .196, .594, .979, .050, .048), (x0 + .204, .590, .979, .030, .026))], 'pintura', 2, True)
    K.torno((s * (x0 + .120), .553, .979), [(0, .050), (.002, .0005)], 'espelho', Matrix.Diagonal((1.45, 1, 1.08, 1)), 28, frente=True); K.caixa((s * (x0 + .150), .668, .962), (.075, .022, .014), 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq', .005, K.rot(0, 0, -s * 24))
    for y0 in (-.100, -.985):      # puxadores das duas portas
        z0 = .852; x0 = _lado(y0, z0); K.loft([[(s * (_lado(y0 + .052 * math.cos(a) * k, z0 + .034 * math.sin(a) * k) + d), y0 + .052 * math.cos(a) * k, z0 + .034 * math.sin(a) * k) for a in [i * math.pi / 10 for i in range(20)]] for k, d in ((1, .0015), (.85, .001), (.4, .0008), (.01, .0008))], 'junta', 0, False); sum((p.normal.x * s) * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
        K.loft([[(s * (x0 + d + e), y, z0 + .002 + h) for d, h in ((0, -.013), (.018, -.015), (.027, 0), (.018, .014), (0, .012))] for y, e in ((y0 - .088, -.012), (y0 - .070, .006), (y0, .010), (y0 + .060, .006), (y0 + .078, -.012))], 'pintura', 1, True)
    for ya, yb in ((-.865, -.278), (-.236, .825)):      # friso preto das portas
        Y = [ya + (yb - ya) * i / 10 for i in range(11)]; K.loft([[(s * (_lado(y, .548 + h) + d * (0 if y in (Y[0], Y[-1]) else 1)), y, .548 + h) for h, d in ((-.026, 0), (-.021, .011), (.021, .011), (.026, 0))] for y in Y], 'plastico', 0); sum((p.normal.x * s) * p.area for p in K.NOVOS[-1].data.polygons) < 0 and K.virar(K.NOVOS[-1])
    K.torno((s * .22, 1.24, _cima(.22, 1.24)), [(-.004, .011), (.006, .009), (.010, .0005)], 'junta', K.rot(90), 12, frente=False)
K.ponteira(-.430, -1.815, .172, .026, .25)
for x0, y0, x1, y1 in ((-.55, .945, .05, 1.008), (.03, 1.000, .56, .865)):
    P = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in [i / 8 for i in range(9)]]; K.tubo([(x, y + .03 * math.sin(math.pi * i / 8), _cima(x, y + .03 * math.sin(math.pi * i / 8)) + .012) for i, (x, y) in enumerate(P)], .0065, 'plastico', 6)
y = -1.30; K.tubo([(0, y, _cima(0, y)), (0, y - .02, _cima(0, y) + .035), (0, y - .11, _cima(0, y) + .17)], .004, 'junta', 6); K.torno((0, y, _cima(0, y) + .006), [(-.016, .022), (.010, .016), (.022, .0005)], 'plastico', K.rot(90), 16)
K.tubo([(.03, _acha(0, 1.012, -1) - .014, 1.012), (.20, _acha(.20, 1.036, -1) - .014, 1.036), (.42, _acha(.42, 1.046, -1) - .012, 1.046)], .007, 'junta', 6); K.torno((.03, _acha(0, 1.000, -1) - .010, 1.004), [(-.022, .0005), (-.020, .022), (.012, .028)], 'plastico', None, 20)
# aba no fim do tejadilho, com a terceira luz de travao por baixo
sec = []
for i in range(13):
    x = -.515 + i * 1.03 / 12; k = 1 - .30 * abs(x / .515) ** 4; h = _cima(x, -1.34); zt = _cima(x, -1.44); y = -1.535 - .040 * k; sec.append([(x, -1.36, h - .006), (x, -1.40, h - .002), (x, -1.48, zt), (x, y, zt - .016), (x, y + .004, zt - .034), (x, -1.48, zt - .042), (x, -1.42, zt - .03)])
K.loft(sec, 'pintura', 1, True); K.caixa((0, -1.530, _cima(0, -1.44) - .043), (.24, .022, .014), 'luz_travao', .003, K.rot(-10))
q = redondo((0, .790), (.085, .024), .5); K.loft([[(x * k, _acha(x * k, .790 + (z - .790) * k, -1) - d, .790 + (z - .790) * k) for x, z in q] for k, d in ((1, .001), (.94, .004), (.88, .001))], 'junta', 0, False); sum(p.normal.y * p.area for p in K.NOVOS[-1].data.polygons) > 0 and K.virar(K.NOVOS[-1]); K.caixa((0, _acha(0, .798, -1) - .002, .796), (.115, .012, .016), 'pintura', .005)      # pega da mala
K.tubo([(_lado(y, z) - .0005, y, z) for y, z in circulo(-1.462, .800, .066, 32)], .0022, 'junta', 6, True)      # tampa do deposito, so do lado direito
def emblema(z, s, r):      # disco com aro e as duas letras
    y = _acha(0, z, s) + s * .004; T = K.rot(32) @ K.rot(0, 0, 180) if s > 0 else K.rot(-4)
    K.torno((0, y, z), [(.010, r), (-.004, r), (-.007, r * .95), (-.004, r * .87)], 'cromado', T, 40, frente=True); K.torno((0, y, z), [(-.0035, r * .88), (-.0042, .0005)], 'emblema', T, 32, frente=True)
    for P in ([(-.36, .74), (0, .10), (.36, .74)], [(-.76, .30), (-.38, -.70), (0, .0), (.38, -.70), (.76, .30)]): K.tubo([Vector((0, y, z)) + T.to_3x3() @ Vector((a * r, -.005, b * r)) for a, b in P], r * .075, 'cromado', 6)
NOME = 'Polo'; K.COR.update(emblema=((.012, .012, .014), .3, .25)); K.caixa((0, .02, .172), (1.28, 3.40, .012), 'junta', 0); emblema(.657, 1, .058); emblema(.892, -1, .052)
K.texto('Polo', (-.38, _acha(.38, .690, -1) - .003, .690), .034, 'cromado', None, .005, .15); K.texto('TDI', (.39, _acha(.39, .690, -1) - .003, .690), .030, 'cromado', None, .005, .2)
b.free(); K.NOME = NOME; g = list(K.NOVOS); K.NOVOS.clear()
def junta_tudo(L, nome): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome; return o
ext = junta_tudo(g, 'exterior'); K.matriculas([[.470, 1, 0], [.420, -1, 0]], ext)
for s in (-1, 1):      # cavas das rodas, abertas para fora
    for e in (EIXO, -EIXO):
        a = [math.radians(-21 + i * 222 / 24) for i in range(25)]; A = [(s * .78, e + (RP + .004) * math.cos(t), ZR + (RP + .004) * math.sin(t)) for t in a]; B = [(s * .48, y, z) for _, y, z in A]; me = bpy.data.meshes.new('cava')
        me.from_pydata([(s * min(.845, _lado(y, max(.17, z)) - .004), y, z) for _, y, z in A] + B + [(s * .48, e, .30)], [], [(i, i + 1, i + 26, i + 25) for i in range(24)] + [(i + 25, i + 26, 50) for i in range(24)]); c = Vector((s * .71, e, .30))
        if sum((c - p.center).normalized().dot(p.normal) * p.area for p in me.polygons) < 0: me.flip_normals()
        o = bpy.data.objects.new('cava', me); COL.objects.link(o); me.shade_smooth(); me.set_sharp_from_angle(angle=.8); K._reg(o, 'junta')
K.juntar_ao(ext)
# ---- roda: 195/55 R15 com sete raios; a face de fora fica em +X
def vazio(n): e = bpy.data.objects.new(n, None); COL.objects.link(e); return e
R = K.rot(0, 0, -90); w = vazio('roda'); r = PNEU; J = .194      # com esta rotacao o eixo Y local passa a +X
K.torno((0, 0, 0), [(-.090, J), (-.0965, J + .030), (-.093, r * .955), (-.077, r), (.077, r), (.093, r * .955), (.0965, J + .030), (.090, J)], 'pneu', R, 72, frente=False)
for q in (-.050, -.017, .017, .050): K.torno((q, 0, 0), [(-.004, r + .0006), (.004, r + .0006)], 'pneu_sulco', R, 72, frente=False)
K.torno((0, 0, 0), [(.092, J + .002), (.085, J - .006), (.068, J - .012), (-.082, J - .016)], 'jante_escura', R, 60, frente=False); K.virar(K.NOVOS[-1]) if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) * p.area for p in K.NOVOS[-1].data.polygons) > 0 else None
K.torno((0, 0, 0), [(.091, J + .003), (.097, J - .003), (.092, J - .013), (.076, J - .017)], 'jante', R, 60, frente=False); K.torno((0, 0, 0), [(.040, .070), (.066, .069), (.072, .062), (.069, .046), (.075, .035), (.079, .030), (.079, .0005)], 'jante', R, 40, frente=False); para_fora(2)
for i in range(7):
    a = i * 2 * math.pi / 7 + math.pi / 2; d = Vector((0, math.cos(a), math.sin(a))); n = Vector((0, -d.z, d.y)); K.loft([[d * t + n * l * u + Vector((h + e, 0, 0)) for u, e in ((-1, -.032), (-1, -.006), (-.5, 0), (.5, 0), (1, -.006), (1, -.032))] for t, l, h in ((.055, .0200, .070), (.090, .0165, .076), (.140, .0170, .081), (J - .011, .0235, .085))], 'jante', 1); para_fora()
for i in range(5): a = i * 2 * math.pi / 5 + math.pi / 2; K.torno((.066, .050 * math.cos(a), .050 * math.sin(a)), [(.0, .008), (.010, .007), (.010, .0005)], 'jante_escura', R, 6, frente=False)
K.torno((.0795, 0, 0), [(0, .025), (.001, .0005)], 'emblema', R, 24, frente=False); para_fora(); K.grupo('roda_malha', w)
ext.data.validate(); t = vazio('travao'); K.travao(t, .134, 'interior_aluminio'); inn = vazio('interior'); interiores.fazer('polo', K, ext, inn)
q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)]); print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
for m in list(bpy.data.materials):
    m.use_backface_culling = True
    if m.name.startswith('luz_'): e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = e.inputs['Base Color'].default_value; e.inputs['Emission Strength'].default_value = 1
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True)
if len(sys.argv) > 2: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[2])
