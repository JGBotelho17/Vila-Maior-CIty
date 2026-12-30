"""Condutor sentado nos carros: um so modelo, leve, com esqueleto de 17 ossos, que o jogo dobra em cada carro (jogo/codigo/condutor.gd).
  MH=<makehuman/data> python tools/build_condutor.py jogo/carros/condutor/condutor.glb       (menos de 1 minuto)
Precisa de tools/requirements-carros.txt (bpy) e scipy. Corpo de base: MakeHuman (CC0), https://github.com/makehumancommunity/makehuman, pasta makehuman/data
(3dobjs/base.obj, rigs/default.mhskel e rigs/default_weights.mhw). Nao e a cara de ninguem: bone, oculos escuros e cabelo curto feitos aqui.
As cores vao nos vertices: nao ha texturas e cada malha e desenhada de uma vez. 'corpo' (bracos e pernas) ve-se sempre; 'cabeca' (com o tronco) some na primeira pessoa.
Os ossos nao tem rotacao na pose de base, para o jogo so ter de dizer para onde cada um aponta."""
import json, os, struct, sys, numpy as np, bpy
from scipy.spatial import cKDTree
MH = os.environ.get('MH', 'makehuman/data').rstrip('/') + '/'; OUT = sys.argv[1]
V = lambda *a: np.array(a, float)
nz = lambda a: a/(np.linalg.norm(a, axis=-1, keepdims=True)+1e-12)
def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def rot(ax, a):
    ax = nz(np.array(ax, float)); K = np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def entre(a, b):
    a, b = nz(a), nz(b); x = np.cross(a, b); s = np.linalg.norm(x); return np.eye(3) if s < 1e-8 else rot(x/s, np.arctan2(s, a@b))
def ik(p, q, l1, l2, polo):
    d = q-p; L = min(np.linalg.norm(d), (l1+l2)*.999); u = nz(d); a = (l1*l1-l2*l2+L*L)/(2*L); n = nz(polo-u*(polo@u)); return p+u*a+n*np.sqrt(max(l1*l1-a*a, 0)), p+u*L

# ------------------------------------------------------------------ corpo do MakeHuman, 1,74 m, virado para -z
raw = [l.split() for l in open(MH+'3dobjs/base.obj')]; vv = np.array([[float(x) for x in l[1:4]] for l in raw if l and l[0] == 'v']); Q = []; g = ''
for l in raw:
    if l and l[0] == 'g': g = l[1]
    elif l and l[0] == 'f' and g == 'body': Q.append([int(x.split('/')[0])-1 for x in l[1:]])
Q = np.array(Q); nb = len(vv); usa = np.unique(Q); y0 = vv[usa,1].min(); esc = 1.74/(vv[usa,1].max()-y0); rest = (vv-V(0,y0,0))*V(-esc,esc,-esc)
sk = json.load(open(MH+'rigs/default.mhskel')); W = json.load(open(MH+'rigs/default_weights.mhw'))['weights']; B = sk['bones']; J = {k: rest[i].mean(0) for k, i in sk['joints'].items()}; H = {b: J[B[b]['head']] for b in B}
f3 = np.vstack([Q[:,[0,1,2]], Q[:,[0,2,3]]])
# corpo neutro: peito direito, cintura e ombros um pouco mais largos
dm = {}
for b, l in W.items():
    for i, w in l:
        if w > dm.get(i, ('', 0))[1]: dm[i] = (b, w)
tc = np.array([dm.get(i, ('', 0))[0].startswith(('spine','breast','root','pelvis')) for i in range(nb)]); h = rest[:,1]; lim = np.interp(h, [.90,1.05,1.20,1.32,1.42], [-.098,-.100,-.108,-.100,-.070])
k = tc & (rest[:,2] < lim); rest[k,2] = lim[k]+.12*(rest[k,2]-lim[k]); rest[tc,0] *= 1+.13*np.exp(-((h[tc]-1.06)/.10)**2)
vol = np.einsum('ij,ij->', rest[f3[:,0]], np.cross(rest[f3[:,1]], rest[f3[:,2]]))
if vol < 0: Q = Q[:, ::-1]; f3 = np.vstack([Q[:,[0,1,2]], Q[:,[0,2,3]]])
ordem = []
def visita(b):
    if b not in ordem:
        if B[b]['parent']: visita(B[b]['parent'])
        ordem.append(b)
for b in B: visita(b)

# ------------------------------------------------------------------ pose de base: sentado, maos nas 9 e um quarto (medidas do S2000)
ANCA = V(0,.415,.47); VOL = V(0,.77,.066); INCL = .384; RAIO = .172; NV = V(0,np.sin(INCL),np.cos(INCL)); TV = V(0,np.cos(INCL),-np.sin(INCL)); PE = lambda x: V(x*.115,.255,-.30)
LAD = {s: float(np.sign(H['upperleg01.'+s][0])) for s in 'LR'}
P, R = {}, {}; meta = {}; costas = {'root': .36, 'spine05': -.05, 'spine04': -.05, 'spine03': -.05, 'spine02': -.05, 'spine01': -.03, 'neck01': -.05, 'neck02': -.04, 'neck03': -.02, 'head': -.02}
for b in ordem:
    p = B[b]['parent']; Rp = R[p] if p else np.eye(3); anca0 = (H['upperleg01.L']+H['upperleg01.R'])/2
    P[b] = P[p]+Rp@(H[b]-H[p]) if p else ANCA+(H[b]-anca0); Rb = rot((1,0,0), costas[b])@Rp if b in costas else Rp
    if b == 'root': P[b] = ANCA+Rb@(H[b]-anca0)
    s = b[-1] if b[-2:] in ('.L','.R') else ''; x = LAD.get(s, 0)
    if s:
        n = b[:-2]
        if n == 'upperleg01':
            k, a = H['lowerleg01.'+s], H['foot.'+s]; meta['j'+s] = ik(P[b], PE(x), np.linalg.norm(k-H[b]), np.linalg.norm(a-k), V(x*.28,1,-.2)); Rb = entre(Rp@(k-H[b]), meta['j'+s][0]-P[b])@Rp
        elif n == 'lowerleg01': Rb = entre(Rp@(H['foot.'+s]-H[b]), meta['j'+s][1]-P[b])@Rp
        elif n == 'foot': Rb = rot((0,1,0), -x*.12)@rot((1,0,0), .62)
        elif n == 'upperarm01':
            c, w = H['lowerarm01.'+s], H['wrist.'+s]; alvo = VOL+V(x*(RAIO+.028),0,0)+NV*.075-TV*.012
            meta['b'+s] = ik(P[b], alvo, np.linalg.norm(c-H[b]), np.linalg.norm(w-c), V(x*.55,-1,.15)); Rb = entre(Rp@(c-H[b]), meta['b'+s][0]-P[b])@Rp
        elif n == 'lowerarm01':
            Rb = entre(Rp@(H['wrist.'+s]-H[b]), meta['b'+s][1]-P[b])@Rp
        elif n in ('wrist','lowerarm02'):
            d, la = H['finger3-1.'+s]-H['wrist.'+s], H['finger2-1.'+s]-H['finger5-1.'+s]; base = lambda a, u: (lambda a, u: np.column_stack([a, u, np.cross(a, u)]))(nz(a), nz(u-nz(a)*(u@nz(a))))
            M = base(-NV*.94+V(-x*.34,0,0), TV)@base(d, la).T
            if n == 'wrist': Rb = M
            else: e = nz(meta['b'+s][1]-P[b]); D = M@Rp.T; q = np.arctan2(e@V(D[2,1]-D[1,2], D[0,2]-D[2,0], D[1,0]-D[0,1]), np.trace(D)+1)*1.0; Rb = rot(e, q)@Rp      # o antebraco roda metade do pulso
        elif n.startswith('finger'):
            d, la = H['finger3-1.'+s]-H['wrist.'+s], H['finger2-1.'+s]-H['finger5-1.'+s]; pal = nz(np.cross(d, la)); pal = pal if pal@V(-x,0,0) > 0 else -pal; ei = nz(np.cross(d, pal)); k = int(n[-1])-1
            Rb = Rp@(rot(ei, (.80,1.15,.85)[k]) if n[6] in '2345' else rot(ei, (.30,.35,.35)[k]))
    R[b] = Rb
pos = np.zeros((nb,3)); tot = np.zeros(nb)
for b, l in W.items():
    i = np.array([a for a, _ in l]); w = np.array([c for _, c in l]); pos[i] += w[:,None]*((rest[i]-H[b])@R[b].T+P[b]); tot[i] += w
pos[tot > 0] /= tot[tot > 0, None]

# ------------------------------------------------------------------ esqueleto do jogo
def osso(b):
    while b:
        n = b[:-2] if b[-2:] in ('.L','.R') else b; s = {'L': '_e' if LAD['L'] < 0 else '_d', 'R': '_e' if LAD['R'] < 0 else '_d'}.get(b[-1] if n != b else '', '')
        for k, v in (('upperleg','coxa'),('lowerleg','perna'),('foot','pe'),('upperarm','braco'),('lowerarm','antebraco'),('wrist','mao')):
            if n.startswith(k): return v+s
        if n.startswith(('clavicle','shoulder','spine01','spine02','breast')): return 'peito'
        if n.startswith('spine'): return 'tronco'
        if n.startswith('neck'): return 'pescoco'
        if n == 'head': return 'cabeca'
        if n in ('root','pelvis'): return 'bacia'
        b = B[b]['parent']
OS = [('bacia',None,'root'),('tronco','bacia','spine05'),('peito','tronco','spine02'),('pescoco','peito','neck01'),('cabeca','pescoco','head')]
for s in 'LR':
    e = '_e' if LAD[s] < 0 else '_d'; OS += [('braco'+e,'peito','upperarm01.'+s),('antebraco'+e,'braco'+e,'lowerarm01.'+s),('mao'+e,'antebraco'+e,'wrist.'+s),('coxa'+e,'bacia','upperleg01.'+s),('perna'+e,'coxa'+e,'lowerleg01.'+s),('pe'+e,'perna'+e,'foot.'+s)]
IO = {n: i for i, (n, *_) in enumerate(OS)}; PO = np.array([P[b] for *_, b in OS]); PO[0] = ANCA
we = np.zeros((nb,len(OS)))
for b, l in W.items():
    for i, w in l: we[i, IO[osso(b)]] += w
we /= np.maximum(we.sum(1, keepdims=True), 1e-9)

# ------------------------------------------------------------------ roupa: zonas, folga e cores
dom = we.argmax(1); nomes = np.array([n.split('_')[0] for n, *_ in OS]); zv = nomes[dom]; yr = rest[:,1]
def normais(v, f):
    n = np.zeros_like(v); q = np.cross(v[f[:,1]]-v[f[:,0]], v[f[:,2]]-v[f[:,0]])
    for k in range(3): np.add.at(n, f[:,k], q)
    return nz(n)
viz = np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); viz = np.vstack([viz, viz[:, ::-1]]); cnt = np.maximum(np.bincount(viz[:,0], minlength=nb), 1)
def media(x): s = np.zeros_like(x); np.add.at(s, viz[:,0], x[viz[:,1]]); return s/(cnt if x.ndim == 1 else cnt[:,None])
BAINHA, GOLA = .97, H['neck01'][1]+.012
cq = rest[Q].mean(1); zq = zv[Q[:,0]]; bra = np.isin(zq, ['braco','antebraco']); pul = {s: H['wrist.'+s] for s in 'LR'}; dp = np.minimum(*[np.linalg.norm(cq-pul[s], axis=1) for s in 'LR'])
Z = np.full(len(Q), 'casaco', dtype='<U8'); Z[(cq[:,1] < BAINHA) & ~bra & (zq != 'mao')] = 'calcas'; Z[(zq == 'mao') | (bra & (dp < .012))] = 'mao'; Z[zq == 'pe'] = 'sapato'
Z[np.isin(zq, ['cabeca','pescoco']) | (np.isin(zq, ['peito']) & (cq[:,1] > GOLA+.02) & (np.abs(cq[:,0]) < .075))] = 'cabeca'
r_ = np.random.default_rng(5); K = [(r_.normal(size=(6,3)), r_.uniform(0,6.28,6)) for _ in range(3)]
ruido = lambda p, f, k=0: np.sin(p@K[k][0].T*f+K[k][1]).sum(1)/3
def peca(z, folga, voltas, dobra=0.0, triang=1000):      # malha de uma zona: alisa, engorda, faz dobras e reduz
    s = Z == z; q = pos.copy()
    for _ in range(voltas): q = (q+media(q))/2
    n = normais(q, f3); d = dobra*(np.sin(rest@V(9,95,30)+2.4*ruido(rest, 7))*.6+ruido(rest, 15, 1)*.5) if dobra else 0
    q = q+n*(folga+d)[:,None] if dobra else q+n*folga
    ix, inv = np.unique(Q[s], return_inverse=True); v, t = reduz(q[ix], inv.reshape(-1,4), triang); return v, t, ix
def reduz(v, f, alvo):
    m = bpy.data.meshes.new('m'); m.from_pydata(v.tolist(), [], f.tolist()); o = bpy.data.objects.new('m', m); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; tr = len(f)*(f.shape[1]-2)
    if tr > alvo: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = alvo/tr; d.use_collapse_triangulate = True
    m2 = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m2.calc_loop_triangles(); a = np.array([x.co[:] for x in m2.vertices]); t = np.array([x.vertices[:] for x in m2.loop_triangles]); bpy.data.objects.remove(o); return a, t
KD = cKDTree(pos[usa])
def pesos(v): d, i = KD.query(v, k=4); w = 1/(d+1e-4); return np.einsum('ij,ijk->ik', w/w.sum(1, keepdims=True), we[usa[i]])
def repouso(v): d, i = KD.query(v, k=3); w = 1/(d+1e-4); return np.einsum('ij,ijk->ik', w/w.sum(1, keepdims=True), rest[usa[i]])
MAL = {'corpo': [], 'cabeca': []}
def junta(m, v, t, cor, w=None, n=None): MAL[m].append((v, t, normais(v, t) if n is None else n, np.broadcast_to(cor, (len(v),3)) if np.ndim(cor) == 1 else cor, pesos(v) if w is None else w))
CASACO, GANGA, PELE, CABELO, BONE = V(.30,.33,.37), V(.115,.165,.27), V(.78,.57,.45), V(.075,.052,.038), V(.055,.058,.068)

v, t, _ = peca('casaco', .016, 6, .0032, 2300); r = repouso(v); c = np.tile(CASACO, (len(v),1))*(1+.06*ruido(r, 30, 2))[:,None]; tr = pesos(v)[:, [IO['tronco'],IO['peito'],IO['bacia']]].sum(1) > .6
c[tr & (np.abs(r[:,0]) < .012) & (r[:,2] < 0)] *= .45; c[tr & (r[:,1] < BAINHA+.03)] *= .7
c[pesos(v)[:, [IO['antebraco_e'],IO['antebraco_d']]].sum(1)*(np.minimum(*[np.linalg.norm(r-pul[s], axis=1) for s in 'LR']) < .045) > .3] *= .6; c = np.clip(c, 0, 1); n = normais(v, t); br = pesos(v)[:, [i for k, i in IO.items() if 'braco' in k]].sum(1)[t].mean(1) > .5
for m, q in (('corpo', br), ('cabeca', ~br)): ix, inv = np.unique(t[q], return_inverse=True); junta(m, v[ix], inv.reshape(-1,3), c[ix], n=n[ix])      # o tronco vai com a cabeca: na primeira pessoa tapava o volante
def naPose(b, q): return (np.asarray(q)-H[b])@R[b].T+P[b]      # do corpo em pe para a pose, preso a um osso
def aneis(m, A, cor, o, tapa=False):      # superficie a passar por aneis de pontos
    A = np.asarray(A); a, b, _ = A.shape; v = A.reshape(-1,3); t = []
    for i in range(a-1):
        for j in range(b): p, q = i*b+j, i*b+(j+1)%b; t += [(p,q,q+b),(p,q+b,p+b)]
    if tapa: v = np.vstack([v, A[0].mean(0), A[-1].mean(0)]); t += [x for j in range(b) for x in ((a*b,(j+1)%b,j),(a*b+1,(a-1)*b+j,(a-1)*b+(j+1)%b))]
    t = np.array(t); n = normais(v, t); c0 = A.mean((0,1))
    if ((v-np.repeat(A.mean(1), b, 0)[:len(v)] if not tapa else v-c0)*n[:len(v)]).sum() < 0: t = t[:, ::-1]
    junta(m, v, t, cor, np.eye(len(OS))[np.full(len(v), IO[o])])
an = np.linspace(0, 2*np.pi, 20, endpoint=False); ck, sk_ = np.cos(an), np.sin(an); NK = H['neck01']      # gola e punhos tapam a borda do casaco
def gola(k, y, a, b): return naPose('spine01', np.stack([a*ck, NK[1]+y+0*ck-.028*np.clip(-sk_, 0, 1)*k+.010*np.clip(sk_, 0, 1), NK[2]+.004+b*sk_], -1))
aneis('cabeca', [gola(1,-.034,.108,.104), gola(1,-.012,.094,.092), gola(1,.012,.079,.077), gola(1,.034,.071,.069), gola(1,.038,.067,.065), gola(1,.022,.063,.061)], CASACO, 'peito')
for s in 'LR':
    a, d = H['wrist.'+s], nz(H['wrist.'+s]-H['lowerarm01.'+s]); u = nz(np.cross(d, V(0,0,1))); w = np.cross(d, u); e = '_e' if LAD[s] < 0 else '_d'
    aneis('corpo', [naPose('lowerarm02.'+s, a+d*z+np.outer(ck, u)*x+np.outer(sk_, w)*x) for z, x in ((-.060,.040),(-.052,.0445),(-.030,.042),(-.004,.038),(.002,.036),(-.002,.030))], CASACO*.62, 'antebraco'+e)
v, t, _ = peca('calcas', .013, 6, .0026, 1300); r = repouso(v); g = np.clip(.5+.5*ruido(r, 14), 0, 1)*sm(.02,-.08,r[:,2])*np.exp(-((r[:,1]-.62)/.2)**2); c = GANGA*(1-g[:,None]*.5)+V(.36,.44,.56)*g[:,None]*.5; junta('corpo', v, t, np.clip(c*(1+.08*ruido(r, 30, 2))[:,None], 0, 1))
v, t, _ = peca('mao', .0, 0, 0, 1700); junta('corpo', v, t, PELE)
for s in 'LR':      # sapatilhas: aneis ao longo do pe
    a = H['foot.'+s]; e = '_e' if LAD[s] < 0 else '_d'; x = LAD[s]
    def corte(z, w, y0_, y1, dx=0.0): return naPose('foot.'+s, np.stack([a[0]+x*dx+w*np.sign(ck)*np.abs(ck)**.8, (y0_+y1)/2+(y1-y0_)/2*np.sign(sk_)*np.abs(sk_)**.75, np.full(20, a[2]-z)], -1))
    pe = [(-.066,.020,.045,0),(-.060,.032,.075,0),(-.035,.038,.098,0),(.0,.040,.108,0),(.04,.042,.092,.002),(.08,.046,.070,.004),(.12,.048,.056,.004),(.155,.044,.048,.001),(.180,.032,.040,-.003),(.190,.016,.030,-.004)]
    aneis('corpo', [corte(z, w, .008, y, d) for z, w, y, d in pe], V(.10,.10,.11), 'pe'+e, True); aneis('corpo', [corte(z*1.02, w+.004, -.006, .020, d) for z, w, y, d in pe], V(.80,.79,.76), 'pe'+e, True)
v, t, _ = peca('cabeca', 0, 0, 0, 2000); ol = np.array([J[k] for k in sk['joints'] if k.startswith('eye.')]).reshape(-1,3); r = repouso(v); CAB = H['head']
topo = rest[usa,1].max(); olho = np.mean([H['eye.L'][1], H['eye.R'][1]]); frente = rest[usa][np.abs(rest[usa][:,0]) < .02][:,2]; frente = rest[usa][(np.abs(rest[usa][:,0]) < .02) & (rest[usa][:,1] > olho+.02)][:,2].min(); print('olhos %.3f topo %.3f testa %.3f' % (olho, topo, frente))
c = np.tile(PELE, (len(v),1)); barba = (r[:,1] < olho-.052) & (r[:,1] > olho-.135) & (r[:,2] < CAB[2]-.01); c[barba] = PELE*V(.80,.78,.78); lab = barba & (np.abs(r[:,1]-olho+.076) < .008) & (np.abs(r[:,0]) < .026) & (r[:,2] < frente+.02); c[lab] = V(.62,.36,.32)
or_ = (np.abs(r[:,0]) > .068) & (r[:,1] < olho+.020) & (r[:,1] > olho-.075); cb = ~or_ & (r[:,1] > olho-.070) & (r[:,2] > CAB[2]-.030+.5*np.clip(olho-r[:,1], 0, .1)); c[cb] = CABELO
junta('cabeca', v, t, c)
Rh, Ph = R['head'], P['head']; poe = lambda q: (np.asarray(q)-CAB)@Rh.T+Ph      # da cabeca em pe para a pose
wh = lambda v: np.eye(len(OS))[np.full(len(v), IO['cabeca'])]
cab_f = np.isin(zq, ['cabeca'])
# cabelo e bone: as mesmas faces da cabeca, um pouco mais para fora
def casca(sel, folga, alvo, cor, alisa=2):
    q = pos.copy()
    for _ in range(alisa): q = (q+media(q))/2
    q = q+normais(q, f3)*folga; ix, inv = np.unique(Q[sel], return_inverse=True); v, t = reduz(q[ix], inv.reshape(-1,4), alvo); junta('cabeca', v, t, cor, wh(v))
bone = cab_f & (cq[:,1] > olho+.040+.10*np.clip(cq[:,2]-frente, 0, .2)*-1); casca(bone, .014, 420, BONE, 6)
cz = rest[usa][(rest[usa][:,1] > olho+.03) & (rest[usa][:,1] < olho+.06)]; m0, m1 = cz.min(0), cz.max(0); mc = (m0+m1)/2; mr = (m1-m0)/2      # fita do bone, que lhe acerta a borda
aneis('cabeca', [poe(np.stack([mc[0]+(mr[0]+f)*ck, olho+y+.012*sk_*-1+0*ck, mc[2]+(mr[2]+f)*sk_], -1)) for y, f in ((.026,.004),(.027,.013),(.046,.016),(.060,.013),(.066,.004))], BONE*1.25, 'cabeca')
# pala do bone: folha curva, com as duas faces
def folha(G, cor, m='cabeca'):
    a, b, _ = G.shape; v = poe(G.reshape(-1,3)); t = []
    for i in range(a-1):
        for j in range(b-1): p = i*b+j; t += [(p,p+1,p+b+1),(p,p+b+1,p+b)]
    t = np.array(t)
    for f in (t, t[:, ::-1]): junta(m, v, f, cor, wh(v))
u = np.linspace(-1, 1, 11); aba = lambda k: np.stack([u*.074*(1-.10*k), olho+.050-.030*u*u*1.0-.016*k+0*u, frente-.004+.055*u*u-k*(.078*(1-.55*u*u))], -1); folha(np.array([aba(k) for k in (0,.5,1)]), BONE*1.25)
# oculos escuros: duas lentes curvas, ponte e hastes
for x in (-1, 1):
    q = np.linspace(-1, 1, 7); L = np.array([[V(x*(.033+.026*a), olho+.004+h*(.019-.004*a*a*np.sign(h)), frente-.012+.012*((.033+.026*a)/.055)**2*1.6) for a in q] for h in (-1,0,1)]); folha(L, V(.018,.018,.022))
    folha(np.array([[V(x*.058, olho+.012+h, frente+.002), V(x*.076, olho+.012+h, frente+.045), V(x*.080, olho+.010+h, frente+.10)] for h in (-.003,.003)]), V(.02,.02,.024))
folha(np.array([[V(a*.010, olho+.010+h, frente-.014) for a in (-1,0,1)] for h in (-.003,.003)]), V(.02,.02,.024))

# ------------------------------------------------------------------ escrever o .glb
blob = bytearray(); G = dict(asset=dict(version='2.0', generator='build_condutor.py', copyright='Feito para o jogo sobre a malha do MakeHuman (CC0)'), accessors=[], bufferViews=[], meshes=[], nodes=[], materials=[dict(name='condutor', pbrMetallicRoughness=dict(roughnessFactor=.8, metallicFactor=0.0))])
def acc(a, tipo, ct=5126, alvo=34962, lim=False, norm=False):
    a = np.ascontiguousarray(a, {5126:'<f4', 5123:'<u2', 5121:'u1'}[ct]); blob.extend(b'\0'*(-len(blob) % 4)); G['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, **({'target': alvo} if alvo else {}))); blob.extend(a.tobytes())
    e = dict(bufferView=len(G['bufferViews'])-1, componentType=ct, count=len(a), type=tipo, **({'normalized': True} if norm else {}))
    if lim: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    G['accessors'].append(e); return len(G['accessors'])-1
lin = lambda c: np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
for i, (n, p, _) in enumerate(OS): G['nodes'].append(dict(name=n, translation=(PO[i]-(PO[IO[p]] if p else 0)).tolist(), **({'children': c} if (c := [k for k, q in enumerate(OS) if q[1] == n]) else {})))
inv = np.tile(np.eye(4), (len(OS),1,1)); inv[:,3,:3] = -PO; G['skins'] = [dict(joints=list(range(len(OS))), inverseBindMatrices=acc(inv.reshape(-1,16), 'MAT4', alvo=None), skeleton=0)]; total = 0; nos = [0]
for nome, l in MAL.items():
    o = np.cumsum([0]+[len(x[0]) for x in l]); v = np.vstack([x[0] for x in l]); t = np.vstack([x[1]+a for x, a in zip(l, o)]); n = np.vstack([x[2] for x in l]); c = np.vstack([x[3] for x in l]); w = np.vstack([x[4] for x in l])
    i = np.argsort(-w, 1)[:, :4]; w = np.take_along_axis(w, i, 1); w /= w.sum(1, keepdims=True); i[w == 0] = 0; total += len(t); print('  %-8s %5d triangulos, %5d vertices' % (nome, len(t), len(v)))
    G['meshes'].append(dict(name='malha_'+nome, primitives=[dict(attributes=dict(POSITION=acc(v, 'VEC3', lim=True), NORMAL=acc(n, 'VEC3'), COLOR_0=acc(np.c_[lin(c), np.ones(len(c))], 'VEC4'), JOINTS_0=acc(i, 'VEC4', 5123), WEIGHTS_0=acc(w, 'VEC4')), indices=acc(t.reshape(-1), 'SCALAR', 5123, 34963), material=0)]))
    G['nodes'].append(dict(name='malha_'+nome, mesh=len(G['meshes'])-1, skin=0)); nos.append(len(G['nodes'])-1)
print('  total', total); G.update(scenes=[dict(nodes=nos)], scene=0); blob.extend(b'\0'*(-len(blob) % 4)); G['buffers'] = [dict(byteLength=len(blob))]
h = json.dumps(G, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(h)+len(blob))+struct.pack('<II', len(h), 0x4E4F534A)+h+struct.pack('<II', len(blob), 0x004E4942)+bytes(blob))
for s in 'LR': print(s, LAD[s], 'pulso', P['wrist.'+s].round(3), 'pedido', meta['b'+s][1].round(3), 'tornozelo', P['foot.'+s].round(3), 'joelho', P['lowerleg01.'+s].round(3))
print('olhos na pose', (P['eye.L']+P['eye.R'])/2)
