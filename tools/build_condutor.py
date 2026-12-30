"""Condutor sentado nos carros: o piloto da Famel (tools/piloto_motocross.py), sentado, mais leve e com esqueleto de 27 ossos, que o jogo dobra em cada carro (jogo/codigo/condutor.gd).
  MH=<makehuman/data> python tools/build_condutor.py jogo/carros/condutor/condutor.glb       (cerca de 1 minuto)
Precisa de tools/requirements-carros.txt (bpy), opencv-python-headless e scipy. O cabecalho de piloto_motocross.py diz onde ir buscar o corpo do MakeHuman (CC0).
Uma so imagem para tudo. 'malha_membros' (bracos do cotovelo para baixo, luvas e pernas) ve-se sempre; 'malha_tronco' e 'malha_capacete' somem na primeira pessoa.
Os ossos nao tem rotacao na pose de base, para o jogo so ter de dizer para onde cada um aponta."""
import json, os, struct, sys, numpy as np, bpy, cv2
from scipy.spatial import cKDTree
os.environ['TEX'] = '1k'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import piloto_motocross as pil
from piloto_motocross import V, nz, rot, ik, sm, head as H, rest, bones as B, W, nb, ordem, normais
OUT = sys.argv[1]; K = .955      # tamanho: 1,70 m
entre = pil.rot_entre
LAD = {s: float(pil.lado[s]) for s in 'LR'}

# peito mais direito e cintura mais larga do que no corpo de base; muda no sitio, para a roupa e a imagem verem o mesmo corpo
tc = np.array([d.startswith(('spine','breast','root','pelvis')) for d in pil.dom]); y_ = rest[:,1].copy(); lim = np.interp(y_, [.92,1.07,1.23,1.35,1.45], [-.100,-.102,-.112,-.104,-.072]); k_ = tc & (rest[:,2] < lim)
rest[k_,2] = lim[k_]+.15*(rest[k_,2]-lim[k_]); rest[tc,0] *= 1+.12*np.exp(-((y_[tc]-1.08)/.10)**2)

# ------------------------------------------------------------------ roupa de rua, como na Famel
GANGA, BLUSAO, LUVA = V(.125,.180,.29), V(.205,.142,.105), V(.105,.088,.078)
def pinta(p, n, z):
    c = np.tile(BLUSAO, (len(p),1)); y = p[:,1]; ax = np.abs(p[:,0]); ca = (z == 'perna') | (z == 'pe') | ((z == 'tronco') & (y <= pil.BAINHA)); c[ca] = GANGA; c[z == 'mao'] = LUVA
    gasto = np.clip(.5+.5*pil.ruido(p, 14, 2), 0, 1)*sm(-.02, -.09, p[:,2])*ca*np.exp(-((y-.62)/.20)**2); c = c*(1-gasto[:,None]*.55)+V(.36,.44,.56)*gasto[:,None]*.55
    t = (z == 'tronco') & (y > pil.BAINHA); c[t & (ax < .004) & (p[:,2] < 0)] = V(.55,.53,.48); c[t & (np.abs(y-pil.BAINHA-.028) < .003)] *= .5; c[t & (np.abs(y-1.36) < .0025)] *= .5; c[ca & (np.abs(y-.985) < .016)] = V(.10,.065,.04)
    couro = (z == 'tronco') | (z == 'braco'); uso = np.clip(.5+.5*pil.ruido(p, 24, 1), 0, 1)*couro*(y > pil.BAINHA); c = c*(1+.22*uso[:,None])      # couro com uso
    m = z == 'mao'      # costuras das luvas, que se veem de perto na primeira pessoa
    if m.any(): c[m] *= (1+.25*np.clip(pil.ruido(p[m], 90, 2), -1, 1))[:,None]
    sombra = np.clip(1+pil.pregas(p, z)*34, .68, 1.14); return np.clip(c*(sombra*(1+.05*pil.ruido(p, 420, 1)+.04*pil.ruido(p, 60, 2)))[:,None], 0, 1)
pil.pinta = pinta; pil.PALA = False; pil.FOLGA['mao'] = .003
# capacete integral moderno: uma casca por direcoes a partir do centro, a viseira por cima e o forro por baixo. Desenho proprio, sem marcas
CAP = V(0,1.655,-.060)
def sml(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def visor(la, lo):      # > 0 dentro da viseira: alta a frente, a afilar ate ao eixo, ao lado da cabeca
    a = np.abs(lo)/1.50; ci = .50-.30*a**2.2; ba = -.235+.10*a**2; return np.minimum(np.minimum(ci-la, la-ba), (1-a)*.9)
def casca(la, lo):
    d = np.stack([np.cos(la)*np.sin(lo), np.sin(la), -np.cos(la)*np.cos(lo)], -1); fr = np.cos(lo); ex = np.where(d[...,2:] < 0, V(.128,.150,.158), V(.128,.150,.150)); ex[...,1] = np.where(d[...,1] < 0, .175, .150)
    r = (np.abs(d/ex)**2.25).sum(-1)**(-1/2.25)
    r = r+.016*sml(-.25,-.48,la)*np.exp(-(lo/.62)**2)-.007*sml(-.25,-.7,la)*np.exp(-((np.abs(lo)-1.35)/.5)**2)      # queixeira a frente, faces mais metidas
    r = r+.007*sml(-.27,-.33,la)*sml(-.62,-.52,la)*np.exp(-(lo/.95)**6)      # labio por baixo da viseira
    ab = np.abs(np.abs(lo)-np.pi); r = r+.017*sml(.22,.50,la)*sml(.86,.60,la)*sml(1.05,.55,ab)      # aba atras
    for x0 in (-.30,.30): r = r+.007*np.exp(-((d[...,0]/np.maximum(np.cos(.95),.1)-x0)/.13)**4)*sml(.72,.82,la)*sml(1.18,1.02,la)*(fr > 0)      # entradas de ar no alto
    v = visor(la, lo); r = r-.0035*sml(-.02,.012,v)
    return d, r
def pinta_capacete(la, lo):
    c = np.tile(V(.80,.81,.82), la.shape+(1,)); a = np.abs(lo); GR, VM, PR = V(.050,.053,.060), V(.62,.035,.04), V(.018,.019,.022); m = lambda x, e=.006: sml(-e, e, x)[...,None]
    def poe(k, cor): nonlocal c; c = c*(1-k)+cor*k
    corte = -.56+.70*sml(.35,2.7,a); poe(m(corte-la), GR); poe(m(la-corte)*m(corte+.075-la), VM)      # de baixo ate atras, com risca vermelha
    x = np.cos(la)*np.sin(lo); alto = m(la-.52); poe(alto*m(.215-np.abs(x)), GR); poe(alto*m(np.abs(x)-.215)*m(.245-np.abs(x)), VM)      # faixa no alto
    fr = np.cos(lo) > 0
    for x0 in (-.18,.18): poe(m(.055-np.abs(x-x0))*m(la-.86)*m(.96-la)*fr[...,None], PR)      # bocas das entradas de ar
    poe(m(visor(la, lo)+.030), PR)      # borracha da viseira
    return c
def tex_capacete():
    h, w = 512, 1024; lo, la = np.meshgrid((np.arange(w)+.5)/w*2*np.pi-np.pi, np.pi/2-(np.arange(h)+.5)/h*np.pi); return pinta_capacete(la, lo)
def faz_capacete(P, R):      # (material, vertices, uv ou None, triangulos)
    Hc = lambda p: (np.asarray(p, float).reshape(-1,3)-H['head'])@R['head'].T+P['head']; nu, nv = 144, 84; lo = np.linspace(-np.pi, np.pi, nu+1)
    fundo = np.arctan2(-.118+.018*sml(.6,2.6,np.abs(lo)), np.where(np.abs(lo) < 1.57, .150, .125))      # corte de baixo, mais curto atras
    t = np.linspace(0, 1, nv)[:,None]; la = np.pi/2-.004+(fundo-np.pi/2+.004)*t; LO = np.tile(lo, (nv,1)); d, r = casca(la, LO); S = CAP+d*r[...,None]; tri = np.array(pil.grelha(nv, nu+1)); out = []
    uv = np.stack([LO/(2*np.pi)+.5, .5-la/np.pi], -1); fora = lambda v, f: f if ((v[f].mean(1)-CAP)*np.cross(v[f[:,1]]-v[f[:,0]], v[f[:,2]]-v[f[:,0]])).sum() > 0 else f[:, ::-1]
    v = S.reshape(-1,3); out.append(('capacete', Hc(v), uv.reshape(-1,2), fora(v, tri)))
    e = S[-1]; meio = V(0,e[:,1].mean(),CAP[2]+.004); anel = [e, e+V(0,-.005,0)+(meio-e)*V(.03,0,.03), e+V(0,-.004,0)+(meio-e)*V(.12,0,.12), e+(meio-e)*V(.20,0,.20)+V(0,.012,0), e+(meio-e)*V(.55,0,.55)+V(0,.03,0)]      # debrum e forro
    v = np.vstack(anel); f = np.array(pil.grelha(len(anel), nu+1)); q = np.cross(v[f[:,1]]-v[f[:,0]], v[f[:,2]]-v[f[:,0]]); out.append(('cap_debrum', Hc(v), None, f if q[:,1].sum() < 0 else f[:, ::-1]))
    a = np.linspace(-1.47, 1.47, 49); k = np.abs(a)/1.50; ci = .50-.30*k**2.2-.006; ba = -.235+.10*k**2+.006; b = np.linspace(0, 1, 15)[:,None]; la = ba+(ci-ba)*b; LO = np.tile(a, (15,1)); d, r = casca(la, LO)
    borda = np.minimum(np.minimum(b, 1-b)/.09, (1-np.abs(np.linspace(-1,1,49)))/.05).clip(0, 1); r = r+.0035*sml(-.02,.012,visor(la, LO))+.0005+.0042*borda**.5; v = (CAP+d*r[...,None]).reshape(-1,3); out.append(('viseira', Hc(v), None, fora(v, np.array(pil.grelha(15,49)))))
    for x in (-1,1):      # eixo da viseira
        an = np.linspace(0, 2*np.pi, 25)[:-1]; ds, rs = casca(np.array(.045), np.array(x*1.40)); n = nz(ds*V(1,.6,.7)); u = nz(np.cross(n, V(0,1,0))); w = np.cross(u, n); c = CAP+ds*rs
        v = np.vstack([c+(u*np.cos(an)[:,None]+w*np.sin(an)[:,None])*ra+n*al for ra, al in ((.024,-.006),(.023,.005),(.019,.0075),(.0,.0075))]); out.append(('cap_eixo', Hc(v), None, fora(v, np.array(pil.grelha(4, 24, fecha_v=True)))))
    return out
CORES = {k: V(*v[0]) for k, v in pil.MATS.items()}; CORES.update(botas=V(.085,.07,.06), bota_cor=V(.10,.085,.075), bota_preta=V(.05,.045,.042), fivela=V(.20,.20,.20), punho=BLUSAO*.7, gola=BLUSAO*.8, fita=V(.05,.05,.05), lente=V(.03,.035,.045), balaclava=V(.03,.03,.033), viseira=V(.020,.026,.036), cap_debrum=V(.02,.02,.022), cap_eixo=V(.05,.053,.06))

# ------------------------------------------------------------------ pose de base: sentado, maos nas 9 e um quarto (medidas do S2000, divididas pelo tamanho)
VOL = V(0,.77,.066); INCL = .384; RAIO = .172; ANCA = V(0,.400,.400); NV = V(0,np.sin(INCL),np.cos(INCL)); TV = V(0,np.cos(INCL),-np.sin(INCL)); PE = lambda x: V(x*.105,.262,-.300)
COSTAS = {'root': .16, 'spine05': .0, 'spine04': -.02, 'spine03': -.03, 'spine02': -.03, 'spine01': .0, 'neck01': -.02, 'neck02': -.02, 'neck03': -.02, 'head': -.02}
PUNHO = {}
def posar(_=None):
    R, P, me = {}, {}, {}; anca0 = (H['upperleg01.L']+H['upperleg01.R'])/2
    for b in ordem:
        p = B[b]['parent']; Rp = R[p] if p else np.eye(3); Rb = rot((1,0,0), COSTAS[b])@Rp if b in COSTAS else Rp; P[b] = P[p]+Rp@(H[b]-H[p]) if p else ANCA/K+Rb@(H[b]-anca0)
        s = b[-1] if b[-2:] in ('.L','.R') else ''; x = LAD.get(s, 0)
        if s:
            n = b[:-2]
            if n == 'upperleg01':
                k, a = H['lowerleg01.'+s], H['foot.'+s]; me['j'+s] = ik(P[b], PE(x)/K, np.linalg.norm(k-H[b]), np.linalg.norm(a-k), V(x*.30,1,-.2)); Rb = entre(Rp@(k-H[b]), me['j'+s][0]-P[b])@Rp
            elif n == 'lowerleg01': Rb = entre(Rp@(H['foot.'+s]-H[b]), me['j'+s][1]-P[b])@Rp
            elif n == 'foot': Rb = rot((0,1,0), -x*.12)@rot((1,0,0), .55)
            elif n == 'clavicle': Rb = rot((0,1,0), x*.16)@rot((0,0,1), -x*.04)@Rp      # ombros um pouco a frente
            elif n == 'upperarm01':
                c, w = H['lowerarm01.'+s], H['wrist.'+s]; me['b'+s] = ik(P[b], PUNHO[s], np.linalg.norm(c-H[b]), np.linalg.norm(w-c), V(x*.85,-1,.10)); Rb = entre(Rp@(c-H[b]), me['b'+s][0]-P[b])@Rp
            elif n == 'lowerarm01': Rb = entre(Rp@(H['wrist.'+s]-H[b]), me['b'+s][1]-P[b])@Rp; e = nz(me['b'+s][1]-P[b])
            if n in ('wrist','lowerarm01','lowerarm02'):
                d, la = H['finger3-1.'+s]-H['wrist.'+s], H['finger2-1.'+s]-H['finger5-1.'+s]; base = lambda a, u: (lambda a, u: np.column_stack([a, u, np.cross(a, u)]))(nz(a), nz(u-nz(a)*(u@nz(a))))
                M = base(-NV*.90+V(-x*.42,0,0), TV)@base(d, la).T
                if n == 'wrist': Rb = M
                else:      # a torcao do pulso reparte-se pelo antebraco
                    A = Rb if n == 'lowerarm01' else me['a'+s]; me.setdefault('a'+s, A); e = nz(me['b'+s][1]-P['lowerarm01.'+s]); D = M@A.T; q = 2*np.arctan2(e@V(D[2,1]-D[1,2], D[0,2]-D[2,0], D[1,0]-D[0,1])/2, (np.trace(D)+1)/2); Rb = rot(e, q*(.25 if n == 'lowerarm01' else .70))@A
            elif n.startswith('finger'):
                d, la = H['finger3-1.'+s]-H['wrist.'+s], H['finger2-1.'+s]-H['finger5-1.'+s]; pal = nz(np.cross(d, la)); pal = pal if pal@V(-x,0,0) > 0 else -pal; ei = nz(np.cross(d, pal)); k = int(n[-1])-1
                Rb = Rp@rot(ei, (.80,1.10,.80)[k]) if n[6] in '2345' else entre(Rp@(H['finger1-2.'+s]-H[b]), nz(TV*.80-NV*.45+V(-x*.55,0,0)))@Rp if k == 0 else rot(nz(np.cross(nz(Rp@(H['finger1-3.'+s]-H['finger1-2.'+s])), nz(TV*.75-NV*.65))), (.35,.35)[k-1])@Rp      # o polegar pousa ao longo do aro
        R[b] = Rb
    pos = np.zeros((nb,3)); tot = np.zeros(nb)
    for b, l in W.items(): i = np.array([a for a, _ in l]); w = np.array([c for _, c in l]); pos[i] += w[:,None]*((rest[i]-H[b])@R[b].T+P[b]); tot[i] += w
    pos[tot > 0] /= tot[tot > 0, None]; return pos, P, R
for s in 'LR': PUNHO[s] = (VOL+V(LAD[s]*RAIO,0,0)+NV*.08)/K
for _ in range(12):      # acertar o pulso ate o aro passar pelo meio da mao fechada
    _, P, R = posar()
    for s in 'LR': PUNHO[s] = PUNHO[s]+(VOL+V(LAD[s]*RAIO,0,0))/K-np.mean([P['finger%d-%d.%s' % (d, k, s)] for d in (2,3,4,5) for k in (1,2,3)], axis=0)-R['wrist.'+s]@nz(H['finger3-1.'+s]-H['wrist.'+s])*-.004
pil.posar = posar; pos0, P, R = posar(); pil.fato('piloto', None); pil.pescoco(P, R); roupa = pil.recolhe(); cap = [('capacete', m, v, None, uv, f) for m, v, uv, f in faz_capacete(P, R)]; pil.recolhe()

# ------------------------------------------------------------------ esqueleto do jogo
LS = {s: '_e' if LAD[s] < 0 else '_d' for s in 'LR'}
def osso(b):
    while b:
        n, s = (b[:-2], LS[b[-1]]) if b[-2:] in ('.L','.R') else (b, '')
        if n.startswith('finger1'): return 'polegar'+s
        if n.startswith('finger'): return ('dedos' if n.endswith('-1') else 'pontas')+s
        for k, v in (('upperleg','coxa'),('lowerleg','perna'),('foot','pe'),('upperarm','braco'),('lowerarm01','antebraco'),('lowerarm02','radio'),('wrist','mao'),('clavicle','ombro'),('shoulder','ombro')):
            if n.startswith(k): return v+s
        for k, v in (('spine01','peito'),('spine02','peito'),('breast','peito'),('spine','tronco'),('neck','pescoco'),('root','bacia'),('pelvis','bacia')):
            if n.startswith(k): return v
        if n == 'head': return 'cabeca'
        b = B[b]['parent']
OS = [('bacia',None,'root'),('tronco','bacia','spine05'),('peito','tronco','spine02'),('pescoco','peito','neck01'),('cabeca','pescoco','head')]
for s in 'LR':
    e = LS[s]; OS += [('ombro'+e,'peito','clavicle.'+s),('braco'+e,'ombro'+e,'upperarm01.'+s),('antebraco'+e,'braco'+e,'lowerarm01.'+s),('radio'+e,'antebraco'+e,'lowerarm02.'+s),('mao'+e,'radio'+e,'wrist.'+s),('dedos'+e,'mao'+e,'finger3-1.'+s),('pontas'+e,'dedos'+e,'finger3-2.'+s),('polegar'+e,'mao'+e,'finger1-1.'+s),('coxa'+e,'bacia','upperleg01.'+s),('perna'+e,'coxa'+e,'lowerleg01.'+s),('pe'+e,'perna'+e,'foot.'+s)]
IO = {n: i for i, (n, *_) in enumerate(OS)}; PO = np.array([P[b] for *_, b in OS])*K; PO[0] = ANCA; we = np.zeros((nb,len(OS)))
for b, l in W.items():
    for i, w in l: we[i, IO[osso(b)]] += w
we /= np.maximum(we.sum(1, keepdims=True), 1e-9); usa = np.array(pil.body); KD = cKDTree(pos0[usa])
def pesos(v): d, i = KD.query(v, k=4); w = 1/(d+1e-4)**2; return np.einsum('ij,ijk->ik', w/w.sum(1, keepdims=True), we[usa[i]])

# ------------------------------------------------------------------ reduzir, guardando o desenho da imagem
AT = np.zeros((1536,1024,3)); img = cv2.imdecode(np.frombuffer(pil.textura_fato(), np.uint8), 1)[...,::-1]/255.; AT[:1024] = cv2.resize(img, (1024,1024), interpolation=cv2.INTER_AREA); AT[1024:] = tex_capacete()
usado = np.zeros((1024,1024), np.uint8)      # as cores lisas (botas, punhos, oculos) vao para um canto livre da imagem
for _, m, v, n, uv, f in roupa:
    if m == 'fato': cv2.fillPoly(usado, [np.round(t*1024).astype(np.int32) for t in np.asarray(uv)[f]], 1)
usado = cv2.dilate(usado, np.ones((9,9), np.uint8)); usadas = sorted({m for _, m, *_ in roupa+cap if m not in ('fato','capacete')}); lado_ = 12; livre = []
for y in range(4, 1010, lado_+2):
    for x in range(4, 1010, lado_+2):
        if len(livre) < len(usadas) and not usado[y:y+lado_, x:x+lado_].any(): livre.append((x, y))
assert len(livre) == len(usadas), 'sem espaco para as cores'
COR = {m: ((x+lado_/2)/1024, (y+lado_/2)/1536) for m, (x, y) in zip(usadas, livre)}
for m, (x, y) in zip(usadas, livre): AT[y:y+lado_, x:x+lado_] = CORES[m]
def reduz(v, f, uv, alvo):
    _, w0, w = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True); w = w.ravel(); F = w[f]; bom = (F[:,0] != F[:,1]) & (F[:,1] != F[:,2]) & (F[:,0] != F[:,2]); F = F[bom]; me = bpy.data.meshes.new('m'); me.from_pydata(v[w0].tolist(), [], F.tolist())
    ul = me.uv_layers.new(); ul.data.foreach_set('uv', uv[f[bom]].reshape(-1)); o = bpy.data.objects.new('m', me); bpy.context.collection.objects.link(o)
    if len(F) > alvo: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = alvo/len(F); d.use_collapse_triangulate = True; d.delimit = {'UV'}
    m2 = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m2.calc_loop_triangles(); a = np.array([x.co[:] for x in m2.vertices]); t = np.array([x.vertices[:] for x in m2.loop_triangles]); lp = np.array([x.loops[:] for x in m2.loop_triangles]); u = np.zeros(len(m2.loops)*2); m2.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1,2)[lp]; bpy.data.objects.remove(o); return a, t, u
MAL = {'membros': [], 'tronco': [], 'capacete': []}
def junta(m, v, t, u, w, nn=None):      # u: por canto de cada triangulo
    n = normais(v, t) if nn is None else nn; k = np.c_[t.reshape(-1), np.round(u.reshape(-1,2), 5)]; q, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); vi = q[:,0].astype(int); MAL[m].append((v[vi]*K, inv.reshape(-1,3), n[vi], u.reshape(-1,2)[i], w[vi]))
def corta(v, t, u, w):      # bracos (logo acima do cotovelo) e pernas a um lado, tronco ao outro
    n = normais(v, t); mem = w[:, [i for k, i in IO.items() if k.split('_')[0] in ('braco','antebraco','radio','mao','dedos','pontas','polegar','coxa','perna','pe')]].sum(1)[t].mean(1) > .5
    for s in 'LR':
        a, b = P['upperarm01.'+s], P['lowerarm01.'+s]; q = w[:, [IO[k+LS[s]] for k in ('ombro','braco')]].sum(1)[t].mean(1) > .5; q &= ((v[t].mean(1)-a)@(b-a))/((b-a)@(b-a)) < .74; mem &= ~q
        if not (q.any() and mem.any()): continue
        la = lambda f: {(int(x), int(y)) for g in f for x, y in ((g[0],g[1]),(g[1],g[2]),(g[2],g[0]))}; fora = la(t[q]); bordo = [e for e in la(t[mem]) if (e[1], e[0]) in fora]      # tampa na ponta da manga
        if len(bordo) > 2:
            i = sorted({x for e in bordo for x in e}); c = len(i); de = {x: k for k, x in enumerate(i)}; vv = np.vstack([v[i], v[i].mean(0)]); uu = u[np.nonzero((t == i[0]) & mem[:,None])][0]; tt = np.array([(de[y], de[x], c) for x, y in bordo])
            junta('membros', vv, tt, np.tile(uu, (len(tt),3,1)), np.vstack([w[i], w[i].mean(0)]), np.tile(nz(a-b), (c+1,1))); print('  tampa', s, len(tt))
    for m, q in (('membros', mem), ('tronco', ~mem)):
        if q.any(): junta(m, v, t[q], u[q], w, n)
f_fato = [x for x in roupa if x[1] == 'fato']; o = np.cumsum([0]+[len(x[2]) for x in f_fato]); lote = {'mao': [], 'resto': []}
for x, a in zip(f_fato, o): lote['mao' if len(x[5]) < 9000 and pesos(x[2])[:, [IO[k+e] for k in ('mao','dedos','pontas','polegar') for e in ('_e','_d')]].sum(1).mean() > .5 else 'resto'].append(x)
def une(l): o = np.cumsum([0]+[len(x[2]) for x in l]); return np.vstack([x[2] for x in l]), np.vstack([np.asarray(x[5])+a for x, a in zip(l, o)]), np.vstack([np.asarray(x[4]) for x in l])
for k, alvo in (('resto', 8600), ('mao', 3000)): v, f, uv = une(lote[k]); v, t, u = reduz(v, f, uv*V(1,1024/1536), alvo); corta(v, t, u, pesos(v))
rig = lambda n, o: np.eye(len(OS))[np.full(n, IO[o])]
RED = {'botas': .22, 'bota_cor': .10, 'bota_preta': .10, 'sola': .22, 'fivela': .06, 'punho': .8, 'gola': .4}
for _, m, v, n, uv, f in roupa:
    if m == 'fato' or m == 'fivela': continue
    f = np.asarray(f); v, t, u = reduz(v, f, np.tile(COR[m], (len(v),1)), int(len(f)*RED.get(m, .25))); w = pesos(v)
    corta(v, t, u, w)
for _, m, v, n, uv, f in cap:
    f = np.asarray(f); u0 = np.asarray(uv)*V(1,1/3)+V(0,2/3) if uv is not None else np.tile(COR[m], (len(v),1)); v, t, u = reduz(v, f, u0, 4600 if m == 'capacete' else 10**6); junta('capacete', v, t, u, rig(len(v), 'cabeca'))

# ------------------------------------------------------------------ escrever o .glb
blob = bytearray(); G = dict(asset=dict(version='2.0', generator='build_condutor.py', copyright='Feito para o jogo sobre a malha do MakeHuman (CC0)'), accessors=[], bufferViews=[], meshes=[], nodes=[], samplers=[dict(magFilter=9729, minFilter=9987)], textures=[dict(source=0, sampler=0)], images=[dict(mimeType='image/jpeg', name='roupa')],
    materials=[dict(name=n, pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), roughnessFactor=r, metallicFactor=0.0)) for n, r in (('condutor', .78), ('cond_capacete', .25))])
def vista(by, alvo=None): blob.extend(b'\0'*(-len(blob) % 4)); G['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(by), **({'target': alvo} if alvo else {}))); blob.extend(by); return len(G['bufferViews'])-1
def acc(a, tipo, ct=5126, alvo=34962, lim=False):
    a = np.ascontiguousarray(a, {5126:'<f4', 5123:'<u2'}[ct]); e = dict(bufferView=vista(a.tobytes(), alvo), componentType=ct, count=len(a), type=tipo)
    if lim: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    G['accessors'].append(e); return len(G['accessors'])-1
G['images'][0]['bufferView'] = vista(cv2.imencode('.jpg', np.clip(AT[...,::-1]*255+.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tobytes())
for i, (n, p, _) in enumerate(OS): G['nodes'].append(dict(name=n, translation=(PO[i]-(PO[IO[p]] if p else 0)).tolist(), **({'children': c} if (c := [k for k, q in enumerate(OS) if q[1] == n]) else {})))
inv = np.tile(np.eye(4), (len(OS),1,1)); inv[:,3,:3] = -PO; G['skins'] = [dict(joints=list(range(len(OS))), inverseBindMatrices=acc(inv.reshape(-1,16), 'MAT4', alvo=None), skeleton=0)]; total = 0; nos = [0]
for nome, l in MAL.items():
    o = np.cumsum([0]+[len(x[0]) for x in l]); v, n, u, w = (np.vstack([x[k] for x in l]) for k in (0,2,3,4)); t = np.vstack([x[1]+a for x, a in zip(l, o)]); i = np.argsort(-w, 1)[:, :4]; w = np.take_along_axis(w, i, 1); w /= w.sum(1, keepdims=True); i[w == 0] = 0; total += len(t); print('  %-9s %5d triangulos, %5d vertices' % (nome, len(t), len(v)))
    G['meshes'].append(dict(name=nome, primitives=[dict(attributes=dict(POSITION=acc(v, 'VEC3', lim=True), NORMAL=acc(nz(n), 'VEC3'), TEXCOORD_0=acc(u, 'VEC2'), JOINTS_0=acc(i, 'VEC4', 5123), WEIGHTS_0=acc(w, 'VEC4')), indices=acc(t.reshape(-1), 'SCALAR', 5123, 34963), material=int(nome == 'capacete'))]))
    G['nodes'].append(dict(name='malha_'+nome, mesh=len(G['meshes'])-1, skin=0)); nos.append(len(G['nodes'])-1)
print('  total', total); G.update(scenes=[dict(nodes=nos)], scene=0); blob.extend(b'\0'*(-len(blob) % 4)); G['buffers'] = [dict(byteLength=len(blob))]
h = json.dumps(G, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(h)+len(blob))+struct.pack('<II', len(h), 0x4E4F534A)+h+struct.pack('<II', len(blob), 0x004E4942)+bytes(blob))
r = lambda a: np.round(a*K, 3)
for s in 'LR': print(LS[s], 'ombro', r(P['upperarm01.'+s]), 'cotovelo', r(P['lowerarm01.'+s]), 'pulso', r(P['wrist.'+s]), 'pedido', r(PUNHO[s]), 'pe', r(P['foot.'+s]))
print('olhos', r((P['eye.L']+P['eye.R'])/2), 'cimo do capacete', MAL['capacete'][0][0][:,1].max().round(3))
