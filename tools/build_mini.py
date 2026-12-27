#!/usr/bin/env python3
"""Passa o "Mini Cooper S" de cenobyte (Sketchfab, CC BY 4.0) para um Mini Cooper D de 2009 no formato do jogo.
Uso: build_mini.py modelo.glb saida.glb [saida.blend]        (precisa de bpy, numpy e scipy)
O original e um carro velho e enferrujado, com uma so textura. Aqui a textura so serve para saber de que e feita cada peca: cada pedaco de malha recebe um material do jogo.
Muda-se o que distingue o Cooper D do Cooper S: sai a entrada de ar do capo (a chapa e refeita), a grelha passa a ter barras na horizontal e saem as duas ponteiras do meio.
As riscas do capo e da mala sao cortadas na chapa, por isso continuam pretas quando se muda a cor do carro. O habitaculo e a funcao 'mini' de interiores.py.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros. Escala 0,05: 3,70 m de comprimento e 2,467 m entre eixos, como na ficha."""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import RBFInterpolator
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import pecas_carro as K, interiores
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[1]); COL = bpy.context.scene.collection
E, AV = .05, .0577; T = Matrix.Translation((0, AV, 0)) @ Matrix.Diagonal((E, E, E, 1)); FORA = [o for o in bpy.data.objects]; L = {o.name: o for o in FORA if o.type == 'MESH'}
im = next(n.image for n in bpy.data.materials['material'].node_tree.nodes if n.type == 'TEX_IMAGE' and any(l.to_socket.name == 'Base Color' for s in n.outputs for l in s.links)); W, H = im.size; PX = np.array(im.pixels[:], np.float32).reshape(H, W, -1)[:, :, :3]
MAT = {}; K.preparar(MAT, None)
K.COR.update(pintura=((.78, .78, .77), .04, .3), riscas=((.010, .010, .011), .1, .22), vidro=((.012, .014, .016), 0, .03), plastico=((.020, .020, .021), 0, .6), junta=((.004, .004, .004), 0, .9), farol_vidro=((.6, .63, .66), 0, .03), farol_fundo=((.42, .43, .44), .7, .25), luz_medios=((.85, .87, .9), .5, .12), luz_travao=((.42, .006, .007), 0, .1), luz_marcha_atras=((.55, .55, .55), 0, .12), refletor=((.42, .008, .008), 0, .12), luz_pisca_esq=((.55, .20, .03), 0, .12), luz_pisca_dir=((.55, .20, .03), 0, .12), jante=((.56, .57, .59), .7, .28), pneu=((.014, .014, .014), 0, .85), emblema=((.012, .012, .014), .3, .25))
def material(obj, a, b, cor, uv, n):
    """De que e feito um pedaco de malha: caixa a-b (unidades do modelo), cor e sitio na textura."""
    r, g, z = cor; c = (a + b) / 2; d = b - a; luz = (r + g + z) / 3
    if not -.05 < uv[0] < 1.15: return None if c[2] > 18.2 and c[1] < 14 else 'preto'      # forros escondidos; os do habitaculo saem
    if obj.startswith('Front_Glass'): return 'farol_vidro'
    if obj.startswith('Object011'): return 'luz_travao'
    if 'window' in obj.lower(): return 'plastico' if obj.startswith('rear_window') and d[2] < 1.2 else 'vidro'
    if obj.startswith('headlight'):
        if r - z > 100: return 'luz_pisca_dir' if c[0] > 0 else 'luz_pisca_esq'
        return 'luz_medios' if r - z > 25 and c[1] < 30.5 else 'cromado' if r < 175 and g - r > 8 else 'farol_fundo'
    if 'bumper' in obj and r > 200 and r - g > 80: return 'luz_medios' if c[1] > 0 else 'refletor'
    if obj.startswith('main_hull') and d[2] < 2 and a[1] > 12 and b[1] < 20 and a[2] > 17.5: return 'plastico'      # fundo do para-brisas
    if obj.startswith('door') and 5.7 < a[1] and b[1] < 7.2 and a[2] > 18.4 and r - g < 28: return 'espelho'
    if d[2] < 1.4 and 18.0 < c[2] < 19.9 and abs(c[0]) > 9 and r - g < 45: return 'cromado'      # friso por baixo dos vidros
    if obj.startswith('spoiler'): return 'plastico' if luz < 85 else 'pintura'
    if r - g >= 15 and r > 75: return 'pintura'
    if obj.startswith('main_hull') and a[2] > 25.5 and b[1] - a[1] > 1.5: return 'pintura'      # tejadilho
    return 'plastico' if luz < 98 else 'cromado'
def ilhas(me):
    pa = list(range(len(me.vertices)))
    def f(a):
        while pa[a] != a: pa[a] = pa[pa[a]]; a = pa[a]
        return a
    for p in me.polygons:
        for q in p.vertices[1:]: pa[f(q)] = f(p.vertices[0])
    G = {}
    for p in me.polygons: G.setdefault(f(p.vertices[0]), []).append(p)
    return G.values()
PARTES = {}; PONTAS = []
for nome, o in L.items():
    if nome.startswith(('Tyre', 'interior')): continue
    me = o.data; M = o.matrix_world; uv = me.uv_layers.active.data
    for g in ilhas(me):
        V = np.array([M @ me.vertices[i].co for p in g for i in p.vertices]); U = np.array([np.mean([uv[i].uv for i in p.loop_indices], 0) for p in g]); ar = np.array([p.area for p in g]); c = np.array([PX[int(v % 1 * (H - 1)), int(u % 1 * (W - 1))] for u, v in U]); c = (c * ar[:, None]).sum(0) / ar.sum() * 255
        a, b = V.min(0), V.max(0); m = material(nome, a, b, c, np.average(U, axis=0, weights=ar), len(g))
        if nome.startswith('front_hood') and m and abs(a[0]) < 4.4 and b[0] < 4.4 and a[1] > 30.3 and b[1] < 34.3 and a[2] > 15: continue      # entrada de ar do Cooper S
        if nome.startswith(('rear_bumper', 'main_hull')) and b[1] < -30 and abs(a[0]) < 2.4 and abs(b[0]) < 2.4 and b[2] < 7.4 and m == 'cromado': continue      # ponteiras do Cooper S
        if m is None: continue
        s = nome.split('_Car')[0]; PARTES.setdefault((s, m), []).append([[tuple(T @ (M @ me.vertices[i].co)) for i in p.vertices] for p in g])
def tampa_capo(b):
    """Fecha o buraco da entrada de ar com chapa que continua a curva do capo a volta."""
    B = [e for e in b.edges if e.is_boundary and all(abs(v.co.x) < .23 and 1.55 < v.co.y < 1.79 for v in e.verts)]; r = bmesh.ops.holes_fill(b, edges=B, sides=0); f = r['faces']; print('buraco do capo:', len(B), 'arestas,', len(f), 'tampas')
    dentro_ = {v for q in f for v in q.verts}; f = bmesh.ops.triangulate(b, faces=f)['faces']
    for _ in range(3): es = list({e for q in f if q.is_valid for e in q.edges if not e.is_boundary and e.calc_length() > .02}); r = bmesh.ops.subdivide_edges(b, edges=es, cuts=1); f = list({q for v in r['geom_inner'] if isinstance(v, bmesh.types.BMVert) for q in v.link_faces}); f = bmesh.ops.triangulate(b, faces=f)['faces'] or f
    alvo = [v for v in b.verts if abs(v.co.x) < .235 and 1.53 < v.co.y < 1.80]; viz = np.array([tuple(v.co) for v in b.verts if (.235 <= abs(v.co.x) < .42 and 1.35 < v.co.y < 1.80) or (abs(v.co.x) < .235 and 1.25 < v.co.y <= 1.53)] + [tuple(v.co) for v in b.verts if abs(v.co.x) < .235 and v.co.y > 1.80 and v.co.z > .70])
    z = RBFInterpolator(viz[:, :2], viz[:, 2], smoothing=1e-5, kernel='thin_plate_spline', neighbors=80)(np.array([(v.co.x, v.co.y) for v in alvo]))
    for v, q in zip(alvo, z): v.co.z = q
RISCA = [(.075, .205), (.217, .225)]      # meia largura: risca larga e filete por fora
for (s, m), G in PARTES.items():
    v, f = [], []
    for g in G:
        for q in g: f.append(list(range(len(v), len(v) + len(q)))); v += q
    me = bpy.data.meshes.new(s); me.from_pydata(v, [], f); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-4)
    if (s, m) == ('front_hood', 'pintura'): tampa_capo(b)
    ris = m == 'pintura' and s in ('front_hood', 'rear_hood')
    if ris:
        for x in [k * q for t in RISCA for q in t for k in (-1, 1)]: bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0), dist=1e-5)
    b.to_mesh(me); b.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); o = bpy.data.objects.new(s, me); COL.objects.link(o); K._reg(o, m)
    if ris:
        me.materials.append(K.mat('riscas'))
        for p in me.polygons:
            if any(q0 < abs(p.center.x) < q1 for q0, q1 in RISCA): p.material_index = 1
print({k: sum(len(g) for g in G) for k, G in PARTES.items()})
def bvh(teste):
    v, f = [], []
    for o in K.NOVOS:
        if teste(o): k = len(v); v += [q.co.copy() for q in o.data.vertices]; f += [[i + k for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f)
TUDO = bvh(lambda o: True)
def acha(x, z, s, B=TUDO): h = B.ray_cast(Vector((x, 4 * s, z)), Vector((0, -s, 0)))[0]; return h.y if h else None
# ---- grelhas: barras na horizontal a frente da rede, ate onde a grelha chega
GR = bvh(lambda o: o.name.startswith('front_bumper') and o.data.materials[0].name == 'plastico')
def barras(zs, r, m, sai):
    for z in zs:
        n = 0
        while n < 60 and (y := acha(n * .01, z, 1, GR)) and y > 1.72 and abs(acha(n * .01, z, 1) - y) < .004: n += 1
        if n < 6: print('AVISO: grelha sem largura em', z); continue
        x1 = (n - 1) * .01; X = [-x1 + 2 * x1 * i / 24 for i in range(25)]; K.tubo([(x, (acha(x, z, 1, GR) or 1.75) + sai, z) for x in X], r, m, 8)
barras((.542, .572, .602, .632), .0062, 'cromado', .004); barras((.275, .305, .335, .365), .005, 'plastico', .004)
# ---- luzes de tras: pisca e marcha-atras redondos por cima do vidro vermelho
for s in (-1, 1):
    for z, r, m in ((.812, .034, 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq'), (.742, .022, 'luz_marcha_atras')):
        x = s * .672; h = TUDO.ray_cast(Vector((x, -4, z)), Vector((0, 1, 0)))
        if h[0]: n = h[1] if h[1].y < 0 else -h[1]; K.torno((0, 0, 0), [(.004, r), (-.004, r * .97), (-.007, r * .6), (-.008, .0005)], m, None, 28, frente=True); K.NOVOS[-1].data.transform(Matrix.Translation(h[0]) @ n.to_track_quat('-Y', 'Z').to_matrix().to_4x4())
def asas(z, s, k):      # emblema simples: disco com duas asas de tres barras
    y = max(s * acha(q, z + d, s) for q in (0, .05) for d in (-.012, 0, .012)) * s + s * .006; R = K.rot(20, 0, 180) if s > 0 else K.rot(-12); K.torno((0, y, z), [(.008, .024 * k), (-.003, .024 * k), (-.005, .021 * k)], 'cromado', R, 32, frente=True); K.torno((0, y, z), [(-.003, .022 * k), (-.0035, .0005)], 'emblema', R, 28, frente=True)
    for q in (-1, 1):
        for i, l in enumerate((.050, .043, .034)): K.caixa(Vector((0, y, z)) + R.to_3x3() @ Vector((q * k * (.026 + l / 2), 0, k * (.009 - i * .009))), (l * k, .005, .0055 * k), 'cromado', .001, R)
asas(.722, 1, 1.0); asas(.905, -1, .95)
a, b = acha(.27, .632, -1), acha(.40, .632, -1); K.texto('COOPER D', (.335, min(acha(.335, .632, -1), (a + b) / 2) - .004, .632), .020, 'cromado', K.rot(0, 0, math.degrees(math.atan2(b - a, .13))), .004, 0); K.ponteira(.42, -1.730, .262, .022, .20)
def junta_tudo(L, nome): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = nome; o.data.name = nome; return o
g = list(K.NOVOS); K.NOVOS.clear(); ext = junta_tudo(g, 'exterior'); K.matriculas([[.435, 1, 0], [.722, -1, 6]], ext); K.juntar_ao(ext)
def vazio(n): e = bpy.data.objects.new(n, None); COL.objects.link(e); return e
# ---- roda: a de tras do lado direito, centrada, com a face de fora em +X
w = vazio('roda'); R_ = [L['Tyre_02_Tread_0'], L['Tyre_02_Rim_0']]; P = np.array([o.matrix_world @ v.co for o in R_[:1] for v in o.data.vertices]); c = (P.min(0) + P.max(0)) / 2; print('raio da roda %.4f' % ((P.max(0) - P.min(0))[2] / 2 * E))
for o, m in zip(R_, ('pneu', 'jante')): me = o.data.copy(); me.transform(Matrix.Diagonal((E, E, E, 1)) @ Matrix.Translation(-Vector(c)) @ o.matrix_world); q = bpy.data.objects.new(m, me); COL.objects.link(q); K._reg(q, m); [setattr(p, 'material_index', 0) for p in me.polygons]
K.grupo('roda_malha', w); t = vazio('travao'); K.travao(t, .140, 'interior_aluminio')
for o in FORA: bpy.data.objects.remove(o)
inn = vazio('interior'); interiores.fazer('mini', K, ext, inn)
q = [ext.matrix_world @ Vector(k) for k in ext.bound_box]; print('exterior', [round(min(p[i] for p in q), 3) for i in range(3)], [round(max(p[i] for p in q), 3) for i in range(3)]); print('triangulos', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'})
x = K.mat('farol_vidro'); x.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .14; x.surface_render_method = 'BLENDED'
for m in list(bpy.data.materials):
    if m.name not in MAT: bpy.data.materials.remove(m); continue
    m.use_backface_culling = True
    if m.name.startswith('luz_'): e = m.node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = e.inputs['Base Color'].default_value; e.inputs['Emission Strength'].default_value = 1
bpy.ops.export_scene.gltf(filepath=sys.argv[2], export_format='GLB', export_yup=True)
if len(sys.argv) > 3: bpy.ops.wm.save_as_mainfile(filepath=sys.argv[3])
