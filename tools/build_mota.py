"""Mota do jogo: endireita o modelo, separa as pecas que mexem, junta o piloto e escreve jogo/carros/ktm/ktm.glb.
  MH=<makehuman/data> python tools/build_mota.py modelo.bin jogo/carros/ktm/ktm.glb
Modelo: "KTM 450 EXC" de Motocross 3D, CC BY 4.0 (ver docs/LICENCAS.md). A entrada e o modelo.bin da 0.26.7, que nao esta no repositorio; para mexer so em pecas abre o .glb do jogo no Blender.

O modelo original esta deitado 3,5 graus sobre o descanso, com o guiador virado. A versao 0.26.7 rodava as rodas em torno de um eixo que nao era o delas (2,8 graus a frente,
3,5 atras): o piso oscilava 4 cm para os lados em cada volta. Aqui o eixo de cada roda e medido no pneu e tudo e endireitado por ele."""
import json, os, struct, sys, numpy as np
from scipy.optimize import least_squares
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import piloto_motocross as pil
from piloto_motocross import rot, rot_entre
ENT, OUT = sys.argv[1], sys.argv[2]
X = np.array([1., 0, 0])

# ------------------------------------------------------------------ ler
b = open(ENT, 'rb').read(); n = struct.unpack('<I', b[:4])[0]; cab = json.loads(b[4:4+n]); p = 4+n; S = []; IMG = {}
for s in cab['superficies']:
    nv, ni = s['nv'], s['ni']; q = lambda t, w, k: np.frombuffer(b, t, k*w, p).reshape(-1, w)
    d = dict(parte=s['parte'], mat=s['mat'], cor=s['cor'], rug=s['rug'], met=s['met'], tex=s.get('tex')); d['v'] = q('<f4', 3, nv).astype(float); p += nv*12; d['n'] = q('<f4', 3, nv).astype(float); p += nv*12
    if 'tex' in s: d['uv'] = q('<f4', 2, nv); p += nv*8
    d['f'] = q('<i4', 3, ni//3)[:, [0, 2, 1]]; p += ni*4      # glTF: a frente e no sentido contrario ao dos ponteiros
    if s['parte'] in ('exterior', 'frente', 'roda_f', 'roda_t'): S.append(d)
for i, t in enumerate(cab['imagens'][:3]): IMG[i] = b[p:p+t]; p += t
for s in S:
    if s['parte'].startswith('roda'): s['v'] = s['v'] + np.array(cab[s['parte']])

# ------------------------------------------------------------------ endireitar
def pneu(parte): return np.vstack([s['v'] for s in S if s['parte'] == parte and s['mat'] == 'ktm_Tyres'])
def eixo_de(v): _, e = np.linalg.eigh(np.cov((v-v.mean(0)).T)); return e[:, 0]*np.sign(e[0, 0])
def circulo(v, nn):      # centro e raio pelo ponto mais afastado em cada 5 graus
    u = np.cross(nn, [0, 1, 0]); u /= np.linalg.norm(u); k = np.cross(nn, u); a, c = v@u, v@k; r = np.hypot(a-a.mean(), c-c.mean()); g = np.floor((np.arctan2(c-c.mean(), a-a.mean())+np.pi)/(np.pi/36))
    ex = [np.where(g == i)[0][np.argmax(r[g == i])] for i in range(72) if (g == i).any()]; s = least_squares(lambda q: np.hypot(a[ex]-q[0], c[ex]-q[1])-q[2], [a.mean(), c.mean(), .34], loss='soft_l1', f_scale=.001).x; h = v@nn
    return s[0]*u + s[1]*k + nn*(h.min()+h.max())/2, s[2]
def roda_(partes, R, o, t=np.zeros(3)):
    for s in S:
        if s['parte'] in partes: s['v'] = (s['v']-o)@R.T + o + t; s['n'] = s['n']@R.T
TUDO = ('exterior', 'frente', 'roda_f', 'roda_t'); nt = eixo_de(pneu('roda_t')); ct, _ = circulo(pneu('roda_t'), nt)
print('eixo da roda de tras torto %.2f graus' % np.degrees(np.arccos(nt[0]))); roda_(TUDO, rot_entre(nt, X), ct*[1, 0, 1])
nf = eixo_de(pneu('roda_f')); cf, _ = circulo(pneu('roda_f'), nf); print('eixo da roda da frente ainda torto %.2f graus' % np.degrees(np.arccos(nf[0]))); roda_(('frente', 'roda_f'), rot_entre(nf, X), cf, [-cf[0], 0, 0])
banco = np.vstack([s['v'] for s in S if s['mat'] == 'ktm_Black_Seat']); roda_(('exterior',), np.eye(3), np.zeros(3), [-(banco[:, 0].min()+banco[:, 0].max())/2, 0, 0])
RAIO = .342; EIXOS = {}
for r in ('roda_f', 'roda_t'):
    c, R_ = circulo(pneu(r), X); t = np.array([-c[0], RAIO-c[1], 0]); print(r, 'centro', c.round(4), 'raio', R_.round(4)); EIXOS[r] = c+t; e = RAIO/R_
    for s in S:
        if s['parte'] == r: s['v'] = (s['v']-c)*[1, e, e]      # centro na origem; os dois pneus ficam com o mesmo raio
for r in ('roda_f', 'roda_t'):
    c, _ = circulo(pneu(r), X); assert np.linalg.norm(c) < .0005 and np.degrees(np.arccos(eixo_de(pneu(r))[0])) < .05, 'a roda ainda abana'

# ------------------------------------------------------------------ separar: forquilha de baixo e braco de tras
def componentes(parte):
    Z = [s for s in S if s['parte'] == parte]; off = np.cumsum([0]+[len(s['v']) for s in Z]); Vv = np.vstack([s['v'] for s in Z]); F = np.vstack([s['f']+off[i] for i, s in enumerate(Z)])
    _, w = np.unique(np.round(Vv, 4), axis=0, return_inverse=True); w = w.ravel(); E = np.vstack([w[F][:, :2], w[F][:, 1:]]); m = w.max()+1
    lab = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (m, m)), directed=False)[1][w[F[:, 0]]]; k = 0
    lim = {c: (Vv[np.unique(F[lab == c])].min(0), Vv[np.unique(F[lab == c])].max(0)) for c in np.unique(lab)}
    for s in Z: s['comp'] = lab[k:k+len(s['f'])]; k += len(s['f'])
    return Z, lim
def separa(parte, nova, escolhe):
    Z, lim = componentes(parte); sai = {c for c, (a, z) in lim.items() if escolhe(a, z)}; print(nova, len(sai), 'pecas')
    for s in Z:
        m = np.isin(s['comp'], list(sai))
        if not m.any(): continue
        S.append({**s, 'parte': nova, 'f': s['f'][m]}); s['f'] = s['f'][~m]
separa('frente', 'garfo', lambda a, z: a[1] < .40 and (z[2] < -.47 or z[1] < .5))
separa('exterior', 'braco', lambda a, z: (z[1] < .53 and z[2] > .45 and a[1] < .47 and z[0]-a[0] < .3))
# eixo da direcao: as duas bainhas da forquilha dao a inclinacao, a porca do meio da mesa de cima da o sitio
bai = [s for s in S if s['parte'] == 'garfo' and s['mat'] == 'ktm_Shock_Metal']; vb = np.vstack([s['v'][np.unique(s['f'])] for s in bai]); vb = vb[vb[:, 0] > 0]; d = np.linalg.eigh(np.cov((vb-vb.mean(0)).T))[1][:, 2]; d *= np.sign(d[1]); d[0] = 0; d /= np.linalg.norm(d)
Z, lim = componentes('frente'); porca = [(a+z)/2 for a, z in lim.values() if a[1] > 1.07 and z[1] < 1.13 and abs(a[0]+z[0]) < .004 and z[0]-a[0] < .07 and a[2] < -.33 and z[2] > -.32][0]
COL = porca + d*((.88-porca[1])/d[1]); COL[0] = 0; print('direcao: %.1f graus, coluna %s' % (np.degrees(np.arctan2(d[2], d[1])), COL.round(3))); PIVO = np.array([0, .485, .165])

# ------------------------------------------------------------------ punhos do guiador e piloto
q = np.vstack([s['v'][np.unique(s['f'])] for s in S if s['parte'] == 'frente' and s['mat'] == 'ktm_Dark_Plastics']); cen, eix = {}, {}
for x in (-1, 1):
    k = q[(q[:, 0]*x > .25) & (q[:, 1] > 1.1) & (q[:, 2] > -.34)]; fim = (k[:, 0]*x).max(); c = []
    for a in np.arange(.28, fim-.01, .02):
        t = k[(k[:, 0]*x >= a) & (k[:, 0]*x < a+.02)]
        if len(t) > 5 and (np.abs(np.ptp(t[:, 1:], axis=0)-.041) < .006).all(): c.append((t.min(0)+t.max(0))/2)
    c = np.array(c); i, j = c[np.argmin(c[:, 0]*x)], c[np.argmax(c[:, 0]*x)]; e = pil.nz(j-i); eix[x] = e; cen[x] = j + e*((fim-abs(j[0]))-.064)
print('punhos: altura %.3f e %.3f, afastamento %.3f e %.3f' % (cen[-1][1], cen[1][1], -cen[-1][0], cen[1][0])); assert abs(cen[-1][1]-cen[1][1]) < .004 and abs(cen[-1][0]+cen[1][0]) < .006, 'guiador torto'
pil.ANCA = pil.V(0,1.075,.275); pil.CORPOS['deitado']['anca'] = pil.V(0,-.02,.20)
pil.PE['chao'] = (pil.V(-.30,.185,.17), pil.V(-.5,.2,-1), -.42); pil.CORPOS['parado'] = dict(anca=pil.V(-.075,-.045,-.03), dobra=-.04, olha=.03)      # e alta: escorrega no banco e chega ao chao com a ponta do pe
base, poses, cap, cabeca, tx = pil.fazer(cen, eix, COL, d)
IMG[3] = tx['fato']
def do_piloto(x, no):
    parte, m, v, nn, uv, f = x; cor, rug, met = pil.MATS[m]; return dict(parte=no, mat='pil_'+m, cor=cor, rug=rug, met=met, tex={'fato': 3}.get(m), v=v, n=pil.nz(nn), uv=uv, f=f)

# ------------------------------------------------------------------ escrever o .glb
blob = bytearray(); J = dict(asset=dict(version='2.0', generator='build_mota.py', copyright='Mota: KTM 450 EXC de Motocross 3D, CC BY 4.0, alterada. Piloto: feito para o jogo sobre a malha do MakeHuman (CC0)'), accessors=[], bufferViews=[], meshes=[], materials=[], nodes=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987)])
def vista(by, alvo=None):
    blob.extend(b'\0'*(-len(blob) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(by), **({'target': alvo} if alvo else {}))); blob.extend(by); return len(J['bufferViews'])-1
def acc(a, tipo, ct=5126, alvo=34962, lim=False):
    a = np.ascontiguousarray(a, '<f4' if ct == 5126 else '<u4'); e = dict(bufferView=vista(a.tobytes(), alvo), componentType=ct, count=len(a), type=tipo)
    if lim: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    J['accessors'].append(e); return len(J['accessors'])-1
for i in sorted(IMG): J['images'].append(dict(bufferView=vista(IMG[i]), mimeType='image/jpeg', name='ktm_%d' % i)); J['textures'].append(dict(source=i, sampler=0))
lin = lambda c: [float(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c]; MI = {}
NOME = {'ktm_Glass': 'luz_medios', 'ktm_Red_Reflector': 'luz_presenca'}      # o jogo acende os materiais com estes nomes
def material(s):
    m = NOME.get(s['mat'], s['mat'])
    if m not in MI:
        pb = dict(baseColorFactor=lin(s['cor'])+[1.0], roughnessFactor=float(s['rug']), metallicFactor=float(s['met']))
        if s.get('tex') is not None: pb['baseColorTexture'] = dict(index=int(s['tex']))
        MI[m] = len(J['materials']); J['materials'].append(dict(name=m, pbrMetallicRoughness=pb))
    return MI[m]
def malha(nome, sup, o=np.zeros(3), alvos=None):
    pr = []; tri = 0
    for i, s in enumerate(sup):
        if not len(s['f']): continue
        u, inv = np.unique(s['f'], return_inverse=True); at = dict(POSITION=acc(s['v'][u]-o, 'VEC3', lim=True), NORMAL=acc(pil.nz(s['n'][u]), 'VEC3'))
        if s.get('uv') is not None: at['TEXCOORD_0'] = acc(np.asarray(s['uv'])[u], 'VEC2')
        e = dict(attributes=at, indices=acc(inv.reshape(-1), 'SCALAR', 5125, 34963), material=material(s)); tri += len(s['f'])
        if alvos: e['targets'] = [dict(POSITION=acc((a[i][0]-s['v'])[u], 'VEC3', lim=True), NORMAL=acc((pil.nz(a[i][1])-s['n'])[u], 'VEC3')) for a in alvos.values()]
        pr.append(e)
    g = dict(name=nome, primitives=pr)
    if alvos: g.update(weights=[0.0]*len(alvos), extras=dict(targetNames=list(alvos)))
    J['meshes'].append(g); print('  %-10s %6d triangulos' % (nome, tri)); return len(J['meshes'])-1
def no(nome, pos=None, mesh=None, filhos=()):
    e = dict(name=nome)
    if pos is not None: e['translation'] = [float(x) for x in pos]
    if mesh is not None: e['mesh'] = mesh
    if filhos: e['children'] = list(filhos)
    J['nodes'].append(e); return len(J['nodes'])-1
P_ = lambda k: [s for s in S if s['parte'] == k]; EF, ET = EIXOS['roda_f'], EIXOS['roda_t']
rf = no('roda_f', EF-COL, malha('roda_f', P_('roda_f'))); gf = no('garfo', None, malha('garfo', P_('garfo'), COL), [rf]); fr = no('frente', None, malha('frente', P_('frente'), COL)); di = no('direcao', COL, None, [fr, gf])
rt = no('roda_t', ET-PIVO, malha('roda_t', P_('roda_t'))); br = no('braco', PIVO, malha('braco', P_('braco'), PIVO), [rt])
def do_corpo(k): ix = [i for i, x in enumerate(base) if x[0] == k]; return no(k, None, malha(k, [do_piloto(base[i], k) for i in ix], alvos={n_: [a[i] for i in ix] for n_, a in poses.items()}))
pi, me = do_corpo('piloto'), do_corpo('membros'); ca = no('capacete', cabeca['base'], None, [no('casco')]); J['nodes'][J['nodes'][ca]['children'][0]]['matrix'] = cap
raiz = no('mota', None, None, [no('exterior', None, malha('exterior', P_('exterior'))), di, br, pi, me, ca] + [no(k) for k in ('interior', 'volante', 'roda', 'travao')])
J.update(scenes=[dict(nodes=[raiz])], scene=0); blob.extend(b'\0'*(-len(blob) % 4)); J['buffers'] = [dict(byteLength=len(blob))]
h = json.dumps(J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 20+len(h)+8+len(blob)) + struct.pack('<II', len(h), 0x4E4F534A) + h + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))
r = lambda a: [round(float(x), 4) for x in a]
print('para dados.json:', json.dumps(dict(raio=RAIO, eixo_f=r(EF), eixo_t=r(ET), coluna=r(COL), eixo_dir=r(d), pivo=r(PIVO), cabeca=r(cabeca['base']), cabeca_mexe=dict(cabeca['mexe'].items())))); print('%.1f MB' % (os.path.getsize(OUT)/1e6))
