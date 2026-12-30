"""Carrocarias de raiz: o que os guioes build_golf.py, build_golf3.py e build_punto.py tem em comum.
Um corpo implicito F(x, y, z) <= 0 passa a malha; janelas, luzes, portas e grelhas sao recortes desenhados em vista de lado (y, z), de frente ou de tras (x, z) e de cima (x, y).
Eixos: frente = +Y, direita = +X, chao em z = 0, metros. Uso: corpo(F, ...), recortes, montar(), pecas soltas, fechar(), roda e exportar()."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from scipy.interpolate import PchipInterpolator as PC
from skimage.measure import marching_cubes
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pecas_carro as K, interiores
def curva(P): P = sorted(P); return PC([p[0] for p in P], [p[1] for p in P], extrapolate=True)
def smax(L, k):
    r = L[0]
    for b in L[1:]: h = np.maximum(k - np.abs(r - b), 0) / k; r = np.maximum(r, b) + h * h * k * .25
    return r
F = None; b = None; COL = None; CAMADA = None; NOMES = []; Z = {}; MAT = {}; EIXO = RP = ZR = 0.0
def grad(P, h=1e-3): return np.stack([F(*(P + np.eye(3)[i] * h).T) - F(*(P - np.eye(3)[i] * h).T) for i in range(3)], 1) / (2 * h)
def corpo(f, eixo, rp, zr, d=.024, larg=.96, comp=2.22, alto=1.58):
    """Malha da metade direita. eixo: meia distancia entre eixos; rp: raio da cava; zr: altura do centro da roda."""
    global F, b, COL, CAMADA, NOMES, EIXO, RP, ZR
    F, EIXO, RP, ZR = f, eixo, rp, zr; X = np.arange(-d, larg, d); Y = np.arange(-comp, comp + d, d); H = np.arange(.10, alto, d); V, T, _, _ = marching_cubes(F(*np.meshgrid(X, Y, H, indexing='ij')), 0); V = V * d + np.array([X[0], Y[0], H[0]]); T = T[:, ::-1]
    for _ in range(3): g = grad(V); V -= g * (F(*V.T) / (g * g).sum(1))[:, None]
    bpy.ops.wm.read_factory_settings(use_empty=True); COL = bpy.context.scene.collection; b = bmesh.new(); vs = [b.verts.new(v) for v in V]
    for t in T:
        try: b.faces.new([vs[i] for i in t])
        except ValueError: pass
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.003); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=(1, 0, 0), clear_inner=True, dist=1e-4)
    b.normal_update(); g_ = [f for f in b.faces]; N_ = grad(np.array([tuple(f.calc_center_median()) for f in g_]))
    if sum(Vector(n).dot(f.normal) for n, f in zip(N_[::50], g_[::50])) < 0: bmesh.ops.reverse_faces(b, faces=g_)
    CAMADA = b.faces.layers.int.new('r'); NOMES = ['pintura']; Z.clear(); MAT.clear(); K.preparar(MAT, None)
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
def circulo(y, z, r, n=40, rz=None): return [(y + r * math.cos(a), z + (rz or r) * math.sin(a)) for a in [i * 2 * math.pi / n for i in range(n)]]
def redondo(c, d, r=.35, n=8): return [(c[0] + d[0] * math.copysign(abs(math.cos(a)) ** r, math.cos(a)), c[1] + d[1] * math.copysign(abs(math.sin(a)) ** r, math.sin(a))) for a in [i * math.pi / 2 / n for i in range(4 * n)]]
def cantos(P, r=.03, n=4):      # poligono com os cantos boleados
    Q = [np.array(p, float) for p in P]; out = []
    for i, q in enumerate(Q):
        a, c = Q[i - 1], Q[(i + 1) % len(Q)]; la, lc = np.linalg.norm(a - q), np.linalg.norm(c - q); d = min(r, .45 * la, .45 * lc); u = q + (a - q) / la * d; v = q + (c - q) / lc * d; out += [tuple(u * (1 - k) ** 2 + 2 * q * k * (1 - k) + v * k * k) for k in np.linspace(0, 1, n + 1)]
    return out
def encolher(P, m):      # o mesmo contorno, m metros para dentro: para borrachas e aros
    from shapely.geometry import Polygon
    q = Polygon(P).buffer(0).buffer(-m, join_style=1); q = max(q.geoms, key=lambda g: g.area) if hasattr(q, 'geoms') else q; return list(q.exterior.coords)[:-1]
def montar():
    """Fecha os recortes e separa a malha por zonas."""
    for f in b.faces:      # o fundo e trocado por uma chapa lisa
        if f.normal.z < -.9 and f.calc_center_median().z < .24: 
            if 'cava' not in NOMES: NOMES.append('cava')
            f[CAMADA] = NOMES.index('cava')
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4])
    for f in b.faces: Z.setdefault(NOMES[f[CAMADA]], []).append([tuple(v.co) for v in f.verts])
    print({k: len(v) for k, v in Z.items()})
def une(destino, *nomes):
    for n in nomes: Z.setdefault(destino, []).extend(Z.pop(n, []))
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
            t = [c for i, c in enumerate(t) if c != t[i - 1]]; t = t if s > 0 else t[::-1]      # dois cantos iguais deixavam um buraco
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
def lente(m, a): x = K.mat(m); x.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = a; x.surface_render_method = 'BLENDED'
def lisas(*nomes, desvio=0.0):
    for n in nomes:
        if Z.get(n): v, f, nn = zona(n, desvio); obj(n, v, f, n, nn)
def piscas(nome, frente=None):      # uma zona de pisca passa a dois materiais, um por lado
    v, f, nn = zona(nome, .001)
    for s, m in ((1, 'luz_pisca_dir'), (-1, 'luz_pisca_esq')): obj(m, v, [q for q in f if v[q[0]][0] * s > 0], m, nn)
def _vira(teste):      # normais da ultima peca para o lado certo
    if sum(teste(p.normal) * p.area for p in K.NOVOS[-1].data.polygons) < 0: K.virar(K.NOVOS[-1])
def barra(xs, z, h, d, m, saliente, s=1):      # friso horizontal que acompanha a frente (s = 1) ou a traseira (s = -1); z pode ser funcao de x
    q = z if callable(z) else (lambda x: z); K.loft([[(x, _acha(x, q(x) + a, s) + s * (saliente + e), q(x) + a) for a, e in ((-h, -d), (-h, 0), (-h * .4, .004), (h * .4, .004), (h, 0), (h, -d))] for x in xs], m, 0); _vira(lambda n: n.y * s)
def faixa(ys, z, h, d, m, s, sub=0):      # friso ao longo do lado s, com as pontas a morrer na chapa
    q = z if callable(z) else (lambda y: z); K.loft([[(s * (_lado(y, q(y) + a) + e * (0 if y in (ys[0], ys[-1]) else 1)), y, q(y) + a) for a, e in ((-h, 0), (-h * .75, d), (h * .7, d), (h, 0))] for y in ys], m, sub); _vira(lambda n: n.x * s)
def passos(a, c, n): return [a + (c - a) * i / n for i in range(n + 1)]
def puxador(s, y0, z0, m='pintura', comp=.085):      # cova escura e pega
    x0 = _lado(y0, z0); K.loft([[(s * (_lado(y0 + .052 * math.cos(a) * k, z0 + .034 * math.sin(a) * k) + d), y0 + .052 * math.cos(a) * k, z0 + .034 * math.sin(a) * k) for a in [i * math.pi / 10 for i in range(20)]] for k, d in ((1, .0015), (.85, .001), (.4, .0008), (.01, .0008))], 'junta', 0, False); _vira(lambda n: n.x * s)
    K.loft([[(s * (x0 + d + e), y, z0 + .002 + h) for d, h in ((0, -.013), (.018, -.015), (.027, 0), (.018, .014), (0, .012))] for y, e in ((y0 - comp, -.012), (y0 - comp * .8, .006), (y0, .010), (y0 + comp * .7, .006), (y0 + comp * .9, -.012))], m, 1, True)
def espelho(s, y, z, larg=.176, alto=.066, m='pintura', pe='plastico'):      # retrovisor de fora: pe, concha e vidro
    x0 = _lado(y + .02, z - .02); K.loft([[(s * q, y + e + r * math.cos(a), h + r * .7 * math.sin(a)) for a in [i * math.pi / 5 for i in range(10)]] for q, e, h, r in ((x0 - .02, .030, z - .036, .050), (x0 + .025, .018, z - .030, .042), (x0 + .060, .005, z - .018, .040))], pe, 1, True); k = larg / .176; g = alto / .066
    K.loft([[(s * q, max(y - .075, y + e + r * math.cos(a)), h + u * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in [i * math.pi / 6 for i in range(12)]] for q, e, h, r, u in ((x0 + .040, -.008, z - .010, .045, .038 * g), (x0 + .055, -.012, z - .004, .070, .058 * g), (x0 + .04 + .070 * k, -.018, z, .085, .067 * g), (x0 + .04 + .135 * k, -.026, z, .078, .062 * g), (x0 + .04 + .168 * k, -.036, z - .002, .050, .046 * g), (x0 + .04 + larg, -.040, z - .002, .030, .026 * g))], m, 2, True)
    K.torno((s * (x0 + .04 + .085 * k), y - .077, z - .002), [(0, .049), (.002, .0005)], 'espelho', Matrix.Diagonal((1.5 * k, 1, 1.02 * g, 1)), 28, frente=True)
def escovas(L):      # escovas do para-brisas: [(x0, y0, x1, y1)]
    for x0, y0, x1, y1 in L: K.tubo([(x, y + .03 * math.sin(math.pi * i / 8), _cima(x, y + .03 * math.sin(math.pi * i / 8)) + .012) for i, (x, y) in enumerate([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t) for t in passos(0, 1, 8)])], .0065, 'plastico', 6)
def antena(y, comp=.17): h = _cima(0, y); K.tubo([(0, y, h), (0, y - .02, h + .035), (0, y - .11, h + comp)], .004, 'junta', 6); K.torno((0, y, h + .006), [(-.016, .022), (.010, .016), (.022, .0005)], 'plastico', K.rot(90), 16)
def optica(s, x, z, r, m='luz_medios', fundo=.040, dentro=.014, R=None, lupa=True, aro='cromado'):      # farol redondo: refletor, aro cromado e lampada
    y = _acha(x, z, 1) - dentro; R = R or K.rot(-8, 0, -s * (6 + 70 * max(0, x - .52))); K.torno((s * x, y, z), [(-fundo, .010), (-fundo * .9, r * .5), (-fundo * .55, r * .82), (0, r)], m, R, 32, frente=False); K.NOVOS[-1].data.flip_normals(); K.torno((s * x, y, z), [(0, r), (.004, r * 1.05), (0, r * 1.12)], aro, R, 32, frente=False)
    if lupa: K.torno((s * x, y - fundo * .6, z), [(.022, .0005), (.018, .014), (.008, .024), (0, .027)], 'espelho', R, 20, frente=False)
def aba(y0, y1, meia, m='pintura', cai=.0, luz=True):      # aba no fim do tejadilho, com a terceira luz de travao
    sec = []
    for x in passos(-meia, meia, 14): k = 1 - .30 * abs(x / meia) ** 4; h = _cima(x, y0); zt = _cima(x, y0 - .10) - cai; y = y1 - .050 * k; sec.append([(x, y0 - .02, h - .004), (x, y0 - .06, h + .003), (x, y0 - .15, zt + .002), (x, y, zt - .014), (x, y + .004, zt - .032), (x, y0 - .15, zt - .042), (x, y0 - .08, zt + cai - .03)])
    K.loft(sec, m, 1, True)
    if luz: K.caixa((0, y1 + .005, _cima(0, y0 - .10) - cai - .042), (.26, .022, .016), 'luz_travao', .003, K.rot(-10))
def aba_cava(s, e, larg=.016, alto=.007, m='pintura', a0=-6, a1=186):      # rebordo da chapa a volta da roda
    sec = []
    for t in [math.radians(a) for a in passos(a0, a1, 36)]:
        l = []
        for r, d in ((RP - .003, -.030), (RP - .003, alto * .5), (RP + larg * .35, alto), (RP + larg, 0), (RP + larg + .004, -.004)): y, z, k = e + r * math.cos(t), max(.19, ZR + r * math.sin(t)), max(r, RP + .004); l.append((s * (_lado(e + k * math.cos(t), max(.19, ZR + k * math.sin(t))) + d), y, z))
        sec.append(l)
    K.loft(sec, m, 0); _vira(lambda n: n.x * s)
def tampa_deposito(y, z, r=.076, lado=1): K.tubo([(lado * (_lado(a, c) - .0005), a, c) for a, c in circulo(y, z, r, 32)], .0022, 'junta', 6, True)
def emblema_vw(z, s, r, y=None):      # disco escuro com aro e as duas letras
    y = (_acha(0, z, s) if y is None else y) + s * .004; T = K.rot(24) @ K.rot(0, 0, 180) if s > 0 else K.rot(-4)
    K.torno((0, y, z), [(.010, r), (-.004, r), (-.007, r * .95), (-.004, r * .87)], 'cromado', T, 40, frente=True); K.torno((0, y, z), [(-.0035, r * .88), (-.0042, .0005)], 'emblema', T, 32, frente=True)
    for P in ([(-.36, .74), (0, .10), (.36, .74)], [(-.76, .30), (-.38, -.70), (0, .0), (.38, -.70), (.76, .30)]): K.tubo([Vector((0, y, z)) + T.to_3x3() @ Vector((a * r, -.005, c * r)) for a, c in P], r * .075, 'cromado', 6)
def vazio(n): e = bpy.data.objects.new(n, None); COL.objects.link(e); return e
def fechar(chapas, fundo=(1.36, 3.60)):
    """Junta tudo em 'exterior', poe matriculas [[z, 1 frente ou -1 tras, inclinacao]], fundo (largura, comprimento e, se nao for .02, o meio) e cavas das rodas."""
    global b
    K.caixa((0, fundo[2] if len(fundo) > 2 else .02, .172), (*fundo[:2], .012), 'junta', 0); b.free(); g = list(K.NOVOS); K.NOVOS.clear(); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in g]; bpy.context.view_layer.objects.active = g[0]; bpy.ops.object.join(); ext = bpy.context.view_layer.objects.active; ext.name = 'exterior'; ext.data.name = 'exterior'; K.matriculas(chapas, ext)
    for s in (-1, 1):
        for e in (EIXO, -EIXO):
            a = [math.radians(-21 + i * 222 / 24) for i in range(25)]; A = [(s * .82, e + (RP + .004) * math.cos(t), ZR + (RP + .004) * math.sin(t)) for t in a]; B = [(s * .50, y, z) for _, y, z in A]; me = bpy.data.meshes.new('cava')
            me.from_pydata([(s * min(.89, _lado(y, max(.17, z)) - .004), y, z) for _, y, z in A] + B + [(s * .50, e, .32)], [], [(i, i + 1, i + 26, i + 25) for i in range(24)] + [(i + 25, i + 26, 50) for i in range(24)]); c = Vector((s * .75, e, .32))
            if sum((c - p.center).normalized().dot(p.normal) * p.area for p in me.polygons) < 0: me.flip_normals()
            o = bpy.data.objects.new('cava', me); COL.objects.link(o); me.shade_smooth(); me.set_sharp_from_angle(angle=.8); K._reg(o, 'junta')
    K.juntar_ao(ext); ext.data.validate(); return ext
R_ = K.rot(0, 0, -90)      # com esta rotacao o eixo Y local passa a +X, a face de fora da roda
def pneu(r, J, l=.104):
    """Pneu e aro: r raio de fora, J raio da jante, l meia largura."""
    K.torno((0, 0, 0), [(-l, J), (-l - .006, J + .030), (-l - .002, r * .955), (-l + .016, r), (l - .016, r), (l + .002, r * .955), (l + .006, J + .030), (l, J)], 'pneu', R_, 72, frente=False)
    for q in (-.055, -.018, .018, .055): K.torno((q, 0, 0), [(-.004, r + .0006), (.004, r + .0006)], 'pneu_sulco', R_, 72, frente=False)
    K.torno((0, 0, 0), [(l + .002, J + .002), (l - .006, J - .006), (l - .024, J - .012), (-l + .009, J - .016)], 'jante_escura', R_, 60, frente=False); q = K.NOVOS[-1]
    if sum(p.normal.dot(Vector((0, p.center.y, p.center.z))) * p.area for p in q.data.polygons) > 0: K.virar(q)
    K.torno((0, 0, 0), [(l + .001, J + .003), (l + .007, J - .003), (l + .002, J - .013), (l - .014, J - .017)], 'jante', R_, 60, frente=False); para_fora()
def raio(a, P, m='jante'):      # raio de jante: P = [(distancia ao centro, meia largura, x, desvio de lado)]
    a += math.pi / 2; d = Vector((0, math.cos(a), math.sin(a))); n = Vector((0, -d.z, d.y)); K.loft([[d * t + n * (l * u + k) + Vector((h + e, 0, 0)) for u, e in ((-1, -.030), (-1, -.006), (-.5, 0), (.5, 0), (1, -.006), (1, -.030))] for t, l, h, k in P], m, 1); para_fora()
def exportar(nome, ext, disco=.152, cor='interior_escuro'):
    K.grupo('roda_malha', bpy.data.objects['roda']); K.travao(vazio('travao'), disco, cor); interiores.fazer(nome, K, ext, vazio('interior'))
    for o in bpy.data.objects['interior'].children_recursive:      # o que do habitaculo ficou fora da carrocaria: o forro corta-se, o resto e aviso
        if o.type != 'MESH': continue
        V = np.array([tuple(o.matrix_world @ v.co) for v in o.data.vertices]); fora = F(np.abs(V[:, 0]), V[:, 1], V[:, 2]) > .001; g = {}; B = bmesh.new(); B.from_mesh(o.data); tira = []
        for p in B.faces:
            if any(fora[v.index] for v in p.verts):
                m = o.data.materials[p.material_index].name
                if m == 'interior_teto': tira.append(p)
                else: k = (m, *np.round(V[p.verts[0].index] / .15).astype(int)); g[k] = g.get(k, 0) + 1
        M = o.matrix_world; I = M.inverted()
        for q in B.verts:      # cantos do painel e das portas que furavam a chapa: encolhem ate caberem
            if not fora[q.index]: continue
            for _ in range(24):
                p = M @ q.co
                if F(np.array([abs(p.x)]), np.array([p.y]), np.array([p.z]))[0] < -.006: break
                q.co = I @ Vector((p.x * .985, p.y - math.copysign(.004, p.y - .1), p.z - (.006 if p.z > .5 else -.006)))
        bmesh.ops.delete(B, geom=tira, context='FACES'); B.to_mesh(o.data); B.free()
        for k, n in sorted(g.items()): print('encolhido para caber:', o.name, k[0], [round(float(c) * .15, 2) for c in k[1:]], n)
    q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)]); print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
    for m in list(bpy.data.materials):
        m.use_backface_culling = True
        if m.name.startswith('luz_'): e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = e.inputs['Base Color'].default_value; e.inputs['Emission Strength'].default_value = 1
    bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format='GLB', export_yup=True)
