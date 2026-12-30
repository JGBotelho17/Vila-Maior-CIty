# Piloto de motocross da mota: fato, luvas, botas, capacete fechado e oculos, feitos aqui (sem marcas).
# Corpo de base: MakeHuman (CC0), https://github.com/makehumancommunity/makehuman, pasta makehuman/data
# E um modulo de build_mota.py: fazer(centros, eixos, coluna, eixo da direcao) devolve as malhas do piloto em varias poses, todas com os mesmos vertices,
# para o jogo passar de umas para as outras sem saltos (pe no chao, maos a seguir o guiador, tronco para dentro da curva).
# MH = pasta makehuman/data (3dobjs/base.obj, rigs/default.mhskel e rigs/default_weights.mhw)
import json, os, numpy as np, cv2
MH = os.environ.get('MH', 'makehuman/data').rstrip('/') + '/'
V = lambda *a: np.array(a, float)
def nz(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12)

partes = {}
def add(parte, mat, v, n, f):
    s = partes.setdefault(parte, {}).setdefault(mat, [[], [], [], 0])
    s[0].append(v); s[1].append(n); s[2].append(f + s[3]); s[3] += len(v)

def normais(v, f):
    n = np.zeros_like(v); fn = np.cross(v[f[:,1]] - v[f[:,0]], v[f[:,2]] - v[f[:,0]])
    for k in range(3): np.add.at(n, f[:,k], fn)
    return nz(n)

def volume(v, f): return np.einsum('ij,ij->', v[f[:,0]], np.cross(v[f[:,1]], v[f[:,2]])) / 6

def solido(parte, mat, v, f):
    c = v.mean(0)
    if volume(v - c, f) < 0: f = f[:, ::-1]
    add(parte, mat, v, normais(v, f), f)

def grelha(a, b, fecha_u=False, fecha_v=False):
    f = []
    for i in range(a - (0 if fecha_u else 1)):
        for j in range(b - (0 if fecha_v else 1)):
            p = i*b+j; q = ((i+1)%a)*b+j; r = ((i+1)%a)*b+(j+1)%b; s = i*b+(j+1)%b
            f += [(p,q,r), (p,r,s)]
    return np.array(f)

def suave(pts, sub=6):  # Catmull-Rom
    P = np.array(pts, float)
    if len(P) < 3: return P
    E = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); out = []
    for i in range(1, len(E)-2):
        p0,p1,p2,p3 = E[i-1:i+3]
        for t in np.linspace(0, 1, sub, endpoint=False):
            out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    out.append(P[-1]); return np.array(out)

def tubo(parte, mat, pts, r, lados=12, sub=1):
    P = suave(pts, sub) if sub > 1 else np.array(pts, float)
    m = len(P); R = np.interp(np.linspace(0,1,m), np.linspace(0,1,len(np.atleast_1d(r))), np.atleast_1d(r).astype(float))
    T = nz(np.gradient(P, axis=0))
    ref = V(1,0,0) if abs(T[0][0]) < .9 else V(0,1,0)
    u = nz(np.cross(T[0], ref)); aneis = []
    for i in range(m):
        u = nz(u - T[i]*np.dot(u, T[i])); w = np.cross(T[i], u)
        a = np.linspace(0, 2*np.pi, lados, endpoint=False)
        aneis.append(P[i] + R[i]*(np.outer(np.cos(a), u) + np.outer(np.sin(a), w)))
    v = np.vstack(aneis + [P[0:1], P[-1:]]); f = list(grelha(m, lados, fecha_v=True))
    for j in range(lados):
        f.append((m*lados, j, (j+1)%lados)); f.append((m*lados+1, (m-1)*lados+(j+1)%lados, (m-1)*lados+j))
    solido(parte, mat, v, np.array(f))

def rot(ax, a):
    ax = nz(np.array(ax, float)); K = np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]])
    return np.eye(3) + np.sin(a)*K + (1-np.cos(a))*K@K


MATS = {  # cor (sRGB), rugosidade, metal
 'botas': ((.86,.86,.84), .38, 0), 'bota_preta': ((.045,.045,.05), .5, 0), 'bota_cor': ((.93,.36,.03), .35, 0),
 'sola': ((.03,.03,.032), .85, 0), 'fivela': ((.62,.63,.65), .35, .8), 'punho': ((.05,.05,.055), .85, 0),
 'gola': ((.045,.045,.05), .9, 0), 'balaclava': ((.03,.03,.033), .95, 0),
 'capacete': ((1,1,1), .22, 0), 'cap_preto': ((.04,.04,.045), .45, 0), 'cap_forro': ((.05,.05,.055), .95, 0), 'pala': ((1,1,1), .3, 0),
 'oculos': ((.05,.05,.055), .4, 0), 'espuma': ((.02,.02,.022), .95, 0), 'lente': ((.62,.24,.05), .1, .8), 'fita': ((.93,.36,.03), .75, 0),
 'fita_preta': ((.04,.04,.045), .8, 0), 'fato': ((1,1,1), .82, 0)}
raw = [l.split() for l in open(MH+'3dobjs/base.obj')]
verts = np.array([[float(x) for x in l[1:4]] for l in raw if l and l[0]=='v'])
faces = []; g = ''
for l in raw:
    if not l: continue
    if l[0]=='g': g = l[1]
    elif l[0]=='f' and g=='body': faces.append([int(x.split('/')[0])-1 for x in l[1:]])
sk = json.load(open(MH+'rigs/default.mhskel')); W = json.load(open(MH+'rigs/default_weights.mhw'))['weights']
nb = len(verts)
body = sorted({i for f in faces for i in f})
# escala: 1,78 m, virado para -z
ymin = verts[body,1].min(); esc = 1.78/(verts[body,1].max()-ymin)
M = np.diag([-esc, esc, -esc]); rest = (verts - V(0,ymin,0)) @ M.T
J = {k: rest[ix].mean(0) for k,ix in sk['joints'].items()}
bones = sk['bones']
head = {b: J[bones[b]['head']] for b in bones}; tail = {b: J[bones[b]['tail']] for b in bones}
ordem = []
def visita(b):
    if b in ordem: return
    if bones[b]['parent']: visita(bones[b]['parent'])
    ordem.append(b)
for b in bones: visita(b)
total = np.zeros(nb)
for b,l in W.items():
    for i,w in l: total[i] += w

def rot_entre(a,b):
    a,b = nz(a),nz(b); ax = np.cross(a,b); s = np.linalg.norm(ax); c = np.dot(a,b)
    return np.eye(3) if s < 1e-8 else rot(ax/s, np.arctan2(s,c))

def ik(raiz, alvo, l1, l2, polo):
    d = alvo - raiz; L = min(np.linalg.norm(d), (l1+l2)*.999); u = nz(d)
    a = (l1*l1 - l2*l2 + L*L)/(2*L); h = np.sqrt(max(l1*l1-a*a, 0))
    p = nz(polo - u*np.dot(polo,u))
    return raiz + u*a + p*h, raiz + u*L

CEN_P, EIXO_P, PUNHO = {}, {}, {}      # meio, eixo e pulso de cada punho do guiador, na pose que esta a ser feita
ANCA = V(0,1.075,.20)      # bacia; build_xf17.py muda-a, tal como PE e PALA
PALA = True; PE = {'sentado': lambda x: (V(x*.195, .528, .19), V(x*.45, .3, -1), 0.0), 'chao': (V(-.40, .120, .02), V(-.5,.2,-1), 0.0)}      # pes nos poisa-pes e pe esquerdo no chao: (tornozelo, para onde aponta o joelho, inclinacao)
# o corpo a mexer-se com a mota: quanto a bacia sai do sitio (m), quanto as costas dobram para a frente (rad, negativo), quanto a cabeca compensa para olhar em frente, para onde apontam os cotovelos e os joelhos
COTOVELO = V(1.0, .1, .25); QUIETO = dict(anca=V(0,0,0), dobra=0.0, olha=0.0, cot=None, joelho=None); CORPO = QUIETO
CORPOS = {'frente': dict(anca=V(0,-.005,-.06), dobra=-.34, olha=.30, cot=V(1.0,.55,.10)), 'tras': dict(anca=V(0,.02,.19), dobra=-.24, olha=.22, cot=V(1.0,.25,.10)),
          'de_pe': dict(anca=V(0,.21,-.045), dobra=-.42, olha=.40, cot=V(1.0,.50,.10)), 'tronco': dict(anca=V(.075,-.012,.0), dobra=-.10, olha=.08, joelho=V(1.0,.35,-.62))}
COSTAS = {'root':.12,'spine05':.28,'spine04':.27,'spine03':.20,'spine02':.13}; PESCOCO = {'neck01':.25,'neck02':.25,'neck03':.2,'head':.3}
TRONCO = 0.0      # inclinacao do tronco para o lado, em radianos (positivo = direita)
def posar(pes):  # pes: lado -> (tornozelo, direcao do joelho, inclinacao do pe)
    lado = {s: 1 if head['upperleg01.'+s][0] > 0 else -1 for s in 'LR'}
    anca_rest = (head['upperleg01.L'] + head['upperleg01.R'])/2
    anca = ANCA + CORPO['anca']; dentro = np.sign(TRONCO)
    R = {}; P = {}; pedidos = {}
    inc = {'root':-.10,'spine05':-.14,'spine04':-.14,'spine03':-.10,'spine02':-.05,'spine01':-.02,'neck01':.12,'neck02':.14,'neck03':.08,'head':.10}
    for b in ordem:
        p = bones[b]['parent']
        Rp = R[p] if p else np.eye(3)
        P[b] = P[p] + Rp @ (head[b]-head[p]) if p else anca + (head[b]-anca_rest)
        Rb = Rp
        if b in inc: Rb = rot((0,0,-1), TRONCO*{'spine05':.4,'spine04':.35,'spine03':.25,'neck02':-.35,'head':-.35}.get(b, 0)) @ rot((1,0,0), inc[b] + CORPO['dobra']*COSTAS.get(b, 0) + CORPO['olha']*PESCOCO.get(b, 0)) @ Rp
        s = b[-1] if b[-2:] in ('.L','.R') else None
        if s:
            x = lado[s]; pe = pes[x]
            if b == 'upperleg01.'+s:
                h_ = head['upperleg01.'+s]; k_ = head['lowerleg01.'+s]; a_ = head['foot.'+s]
                joelho, torn = ik(P[b], pe[0], np.linalg.norm(k_-h_), np.linalg.norm(a_-k_), pe[1] if CORPO.get('joelho') is None or x != dentro else CORPO['joelho']*V(x,1,1))
                pedidos[s] = (joelho, torn)
                Rb = rot_entre(Rp@(k_-h_), joelho-P[b]) @ Rp
            elif b == 'lowerleg01.'+s:
                Rb = rot_entre(Rp@(head['foot.'+s]-head[b]), pedidos[s][1]-P[b]) @ Rp
            elif b == 'foot.'+s:
                Rb = rot((0,1,0), -x*.10) @ rot((1,0,0), pe[2])
            elif b == 'upperarm01.'+s:
                sh = head[b]; el = head['lowerarm01.'+s]; wr = head['wrist.'+s]
                punho = PUNHO[x]
                cot, wri = ik(P[b], punho, np.linalg.norm(el-sh), np.linalg.norm(wr-el), (COTOVELO if CORPO.get('cot') is None else CORPO['cot'])*V(x,1,1))
                pedidos['b'+s] = (cot, wri)
                Rb = rot_entre(Rp@(el-sh), cot-P[b]) @ Rp
            elif b == 'lowerarm01.'+s:
                Rb = rot_entre(Rp@(head['wrist.'+s]-head[b]), pedidos['b'+s][1]-P[b]) @ Rp
            elif b == 'wrist.'+s:
                # mao: dedos para a frente e um pouco para dentro, palma para baixo
                dedos = (head['finger3-1.'+s]-head[b]); larg = head['finger2-1.'+s]-head['finger5-1.'+s]
                palma = nz(np.cross(dedos, larg))
                if palma @ V(-head[b][0], 0, 0) < 0: palma = -palma   # em repouso a palma olha para dentro
                def base(a, n): a = nz(a); n = nz(n - a*(n@a)); return np.column_stack([a, n, np.cross(a,n)])
                ex = nz(EIXO_P[x]); fr = nz(V(0,-.10,-1) - ex*(V(0,-.10,-1)@ex))      # dedos perpendiculares ao punho do guiador
                Rb = base(fr, V(0,-1,.10)) @ base(dedos, palma).T
            elif b.startswith('finger') and b[6] in '2345':
                seg = b[8]; ang = {'1':.75,'2':1.25,'3':.9}[seg]
                eixo_d = np.array((1.0,0,0))
                Rb = rot(eixo_d, -ang) @ Rp
            elif b.startswith('finger1-'):
                Rb = rot((0,0,1), x*.35) @ Rp
        R[b] = Rb
    pos = np.zeros((nb,3))
    for b,l in W.items():
        ix = np.array([i for i,_ in l]); w = np.array([w for _,w in l])
        pos[ix] += w[:,None]*((rest[ix]-head[b]) @ R[b].T + P[b])
    sem = total < 1e-6; pos[~sem] /= total[~sem,None]
    return pos, P, R

# ------------------------------------------------------------------ utilidades
LAR, BRA, PRE, CIN = V(.93,.36,.03), V(.88,.88,.86), V(.055,.055,.062), V(.30,.31,.33)
def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
_r = np.random.default_rng(7); _K = [(_r.normal(size=(7,3)), _r.uniform(0, 6.28, 7)) for _ in range(4)]
def ruido(p, freq, k=0):  # ruido suave, -1..1
    d, f = _K[k]; return np.sin(p @ d.T * freq + f).sum(1)/3.2
def segm(p, a, b):  # posicao ao longo do segmento (0..1) e distancia ao eixo
    d = b-a; t = (p-a) @ d/(d@d); return t, p - (a + np.outer(t, d))
def bloco(parte, mat, c, tam, e=.35, Rm=np.eye(3), n=(12,20)):  # caixa de cantos redondos
    sp = lambda x: np.sign(x)*np.abs(x)**e
    T_, P_ = np.meshgrid(np.linspace(-np.pi/2, np.pi/2, n[0]), np.linspace(-np.pi, np.pi, n[1], endpoint=False), indexing='ij')
    v = np.stack([sp(np.cos(T_))*sp(np.cos(P_)), sp(np.sin(T_)), sp(np.cos(T_))*sp(np.sin(P_))], -1).reshape(-1,3)*np.array(tam)/2
    solido(parte, mat, v @ np.asarray(Rm).T + np.asarray(c), grelha(n[0], n[1], fecha_v=True))
def loft(parte, mat, aneis, tapa=True):  # aneis (m, k, 3) fechados em k
    S = np.array(aneis, float); a, b, _ = S.shape; v = S.reshape(-1,3); f = list(grelha(a, b, fecha_v=True))
    if tapa:
        v = np.vstack([v, S[0].mean(0)[None], S[-1].mean(0)[None]])
        for j in range(b): f += [(a*b, j, (j+1)%b), (a*b+1, (a-1)*b+(j+1)%b, (a-1)*b+j)]
    solido(parte, mat, v, np.array(f))

# ------------------------------------------------------------------ corpo: zonas e coordenadas de textura
vt = np.array([[float(x) for x in l[1:3]] for l in raw if l and l[0]=='vt'])
Q, QT = [], []; g = ''
for l in raw:
    if not l: continue
    if l[0]=='g': g = l[1]
    elif l[0]=='f' and g=='body':
        q = [x.split('/') for x in l[1:]]; Q.append([int(x[0])-1 for x in q]); QT.append([int(x[1])-1 for x in q])
Q, QT = np.array(Q), np.array(QT)
if volume(rest - rest[body].mean(0), Q[:, :3]) < 0: Q, QT = Q[:, ::-1], QT[:, ::-1]
dom = np.array(['']*nb, dtype='<U24'); peso = np.zeros(nb)
for b, l in W.items():
    for i, w in l:
        if w > peso[i]: peso[i] = w; dom[i] = b
OMB = {s: head['upperarm01.'+s] for s in 'LR'}; COT = {s: head['lowerarm01.'+s] for s in 'LR'}; PUN = {s: head['wrist.'+s] for s in 'LR'}
ANC = {s: head['upperleg01.'+s] for s in 'LR'}; JOE = {s: head['lowerleg01.'+s] for s in 'LR'}; TOR = {s: head['foot.'+s] for s in 'LR'}
lado = {s: np.sign(head['upperleg01.'+s][0]) for s in 'LR'}
def zona(i):
    b = dom[i]; y = rest[i,1]
    if b.startswith(('foot','toe')): return 'pe'
    if b.startswith(('upperleg','lowerleg')): return 'perna'
    if b.startswith(('finger','wrist','metacarpal')): return 'mao'
    if b.startswith(('upperarm','lowerarm')): return 'braco'
    if b.startswith(('head','jaw','eye','orb','oris','levator','temporalis','risorius','oculi','special','tongue')): return 'cabeca'
    if b.startswith('neck'): return 'pescoco'
    return 'tronco'
zv = np.array([zona(i) for i in range(nb)])
zq = []
for f in Q:
    z = list(zv[f]); zq.append(max(set(z), key=z.count))
zq = np.array(zq); cq = rest[Q].mean(1)
BAINHA = 1.005                       # altura (em repouso) da bainha da camisola
def braco_t(p):  # 0 no ombro, 1 no cotovelo, 2 no punho
    t = np.zeros(len(p)); r = np.zeros((len(p),3)); L = np.where(p[:,0]*lado['L'] > 0, 'L', 'R')
    for s in 'LR':
        m = L == s; t1, r1 = segm(p[m], OMB[s], COT[s]); t2, r2 = segm(p[m], COT[s], PUN[s])
        t[m] = np.where(t1 < 1, t1, 1+np.maximum(t2, 0)); r[m] = np.where((t1 < 1)[:,None], r1, r2)
    return t, r
def pregas(p, z):  # dobras do tecido em repouso: altura em metros
    a = np.zeros(len(p)); s = 1
    m = z == 'braco'
    if m.any():
        q = p[m]; t, r = braco_t(q); ang = np.arctan2(r[:,2], r[:,1]); x = t*.27/.043
        o = np.sin(2*np.pi*(x + .22*np.sin(ang+.6) + .45*ruido(q, 9)) )
        env = .25 + .85*np.exp(-((t-1.0)/.28)**2) + .75*sm(1.5, 1.85, t)
        a[m] = env*(.0042*o + .0025*ruido(q, 22, 1))
    m = z == 'perna'
    if m.any():
        q = p[m]; y = q[:,1]; yj = JOE['L'][1]; ang = np.arctan2(q[:,0], q[:,2])
        o = np.sin(2*np.pi*(y/.062 + .3*np.sin(ang) + .55*ruido(q, 7, 2)))
        tras = .5+.5*np.clip(q[:,2]/.05, -1, 1)
        env = .3 + .9*np.exp(-((y-yj)/.07)**2)*(.35+.65*tras) + .8*sm(.98, .86, np.abs(y-.02)) *sm(.72,.86,y) + .4*sm(.45,.36,y)
        a[m] = env*(.0048*o + .003*ruido(q, 17, 3))
    m = z == 'tronco'
    if m.any():
        q = p[m]; y = q[:,1]; o = np.sin(2*np.pi*(y/.075 + .5*np.abs(q[:,0])/.1 + .6*ruido(q, 6, 1)))
        env = .3 + .9*np.exp(-((y-1.10)/.075)**2) + .5*sm(.10,.17,np.abs(q[:,0]))*sm(1.38,1.28,y)
        env = np.where(y < BAINHA, .3, env)
        a[m] = env*(.0052*o + .003*ruido(q, 14, 2))
    return a

# ------------------------------------------------------------------ desenho do fato (cor de cada ponto, em repouso)
def pinta(p, n, z):
    c = np.tile(PRE, (len(p),1)); ax = np.abs(p[:,0]); y = p[:,1]; frente = p[:,2] < -.0
    def poe(m, cor, k=1): c[m] = c[m]*(1-k) + cor*k
    def faixa(d, a, b): return (d > a) & (d < b)
    # camisola: ombros cor de laranja, corte em V no peito, riscos brancos
    tr = (z == 'tronco') | (z == 'pescoco')
    cam = tr & (y > BAINHA)
    d = y - (1.265 + .62*ax)                                  # V no peito e nas costas
    d2 = y - (1.155 + .62*ax)
    poe(cam & (d > 0), LAR); poe(cam & faixa(d, -.022, 0), BRA); poe(cam & faixa(d, -.050, -.034), CIN); poe(cam & faixa(d2, -.012, .0), LAR)
    poe(cam & faixa(d, .070, .082) & (p[:,2] > .0), PRE); poe(tr & (np.hypot(ax/1.05, y-1.555) < .082 + .022*sm(.02, -.06, p[:,2])), PRE)
    lados_ = cam & (ax > .128 + .10*(y-1.1)) & (y < 1.27); poe(lados_, V(.10,.10,.11))
    br = z == 'braco'
    if br.any():
        t, r = braco_t(p[br]); cima = r[:,1]/(np.linalg.norm(r, axis=1)+1e-6); q = np.tile(PRE, (br.sum(),1))
        u = t + .16*cima
        q[u < .62] = LAR; q[(u >= .62) & (u < .70)] = BRA; q[(u > .76) & (u < .80)] = CIN
        m = (cima > .15) & (u > 1.12) & (u < 1.62) & (np.abs(((u-1.12) % .17)-.05) < .05 ); q[m] = LAR
        q[(t > 1.86)] = PRE*.8
        c[br] = q
    # calcas
    ca = (z == 'perna') | (z == 'pe') | (tr & (y <= BAINHA))
    s = p[:,2] + .02                                         # frente (-) / tras (+)
    lat = ax > .118 + .02*np.clip((y-.55)/.4, 0, 1)
    dg = (y - .70) + 1.1*s
    fora = ca & (ax > .085) & (n[:,0]*np.sign(p[:,0]) > .15)
    poe(fora & (dg > -.02) & (dg < .20), LAR); poe(fora & faixa(dg, -.047, -.02), BRA); poe(fora & faixa(dg, .20, .222), BRA); poe(fora & faixa(dg, -.085,-.067), CIN)
    dentro = ca & (n[:,0]*np.sign(p[:,0]) < -.25) & (y < .72); poe(dentro, V(.15,.145,.14))     # couro por dentro do joelho
    yj = JOE['L'][1]; joe = ca & (n[:,2] < -.25) & (np.abs(y-yj+.01) < .105); poe(joe, V(.12,.12,.13)); poe(joe & (np.abs(((y-yj+.01+.105) % .042)-.021) < .0035), V(.03,.03,.03))
    poe(ca & (np.abs(y-.985) < .016), V(.03,.03,.033))                                              # cos
    # luvas
    ma = z == 'mao'
    if ma.any():
        q = np.tile(PRE, (ma.sum(),1)); pm, nm_ = p[ma], n[ma]
        for sd in 'LR':
            e = np.sign(pm[:,0]) == lado[sd]
            dedos = nz(head['finger3-1.'+sd]-head['wrist.'+sd]); larg = nz(head['finger2-1.'+sd]-head['finger5-1.'+sd]); costas = nz(np.cross(dedos, larg))
            if costas @ V(lado[sd], .3, 0) < 0: costas = -costas
            k = (pm - head['wrist.'+sd]) @ dedos; L = (head['finger3-1.'+sd]-head['wrist.'+sd]) @ dedos; f = nm_ @ costas
            q[e & (f > .30) & (k > .25*L) & (k < .86*L)] = LAR; q[e & (f > .30) & (k > .86*L) & (k < 1.0*L)] = BRA
            q[e & (f > .35) & (k > 1.25*L) & (k < 1.55*L)] = CIN
        c[ma] = q
    # costuras, tecido e sujidade ligeira
    sombra = np.clip(1 + pregas(p, z)*38, .68, 1.12)
    gr = 1 + .035*ruido(p, 420, 1) + .03*ruido(p, 60, 2)
    po = np.clip(.10*sm(.75, .40, y)*(ruido(p, 24, 3)*.5+.6), 0, .16)*ca
    c = c*(sombra*gr)[:,None]; c = c*(1-po[:,None]) + V(.42,.33,.24)*po[:,None]
    return np.clip(c, 0, 1)

NT = 2048
usa = ~((zq == 'cabeca') & (cq[:,1] > 1.56))
def textura_fato():
    P_ = np.zeros((NT,NT,3), np.float32); N_ = np.zeros_like(P_); Zi = np.full((NT,NT), -1, np.int16)
    nomes = ['tronco','pescoco','braco','perna','pe','mao']; nr = normais(rest, np.vstack([Q[:,[0,1,2]], Q[:,[0,2,3]]]))
    if ((nr[body])*(rest[body]-rest[body].mean(0))).sum() < 0: nr = -nr
    for f, ft, z in zip(Q[usa], QT[usa], zq[usa]):
        for tr in ((0,1,2),(0,2,3)):
            u = vt[ft[list(tr)]]*NT; u[:,1] = NT - u[:,1]; i = f[list(tr)]
            x0, y0 = np.floor(u.min(0)-1.5).astype(int); x1, y1 = np.ceil(u.max(0)+1.5).astype(int)
            X, Y = np.meshgrid(np.arange(max(x0,0), min(x1,NT)), np.arange(max(y0,0), min(y1,NT)))
            a, b, c = u; D = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            if abs(D) < 1e-9: continue
            w1 = ((X+.5-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y+.5-a[1]))/D; w2 = ((b[0]-a[0])*(Y+.5-a[1])-(X+.5-a[0])*(b[1]-a[1]))/D; w0 = 1-w1-w2
            e = 1.6/np.sqrt(abs(D)); m = (w0 > -e) & (w1 > -e) & (w2 > -e); B = np.stack([w0[m],w1[m],w2[m]],1)
            dentro_ = (w0[m] >= -1e-6) & (w1[m] >= -1e-6) & (w2[m] >= -1e-6); yy, xx = Y[m], X[m]
            k = dentro_ | (Zi[yy,xx] < 0)
            P_[yy[k],xx[k]] = B[k] @ rest[i]; N_[yy[k],xx[k]] = B[k] @ nr[i]; Zi[yy[k],xx[k]] = nomes.index('pescoco' if z == 'cabeca' else z)
    img = np.full((NT,NT,3), PRE); m = Zi >= 0
    k = cv2.GaussianBlur(m.astype(np.float32), (0,0), 7)[...,None]; P_ = np.where(m[...,None], cv2.GaussianBlur(P_*m[...,None], (0,0), 7)/np.maximum(k, 1e-3), 0)
    img[m] = pinta(P_[m].astype(float), nz(N_[m].astype(float)), np.array(nomes)[Zi[m]])
    for _ in range(6):      # sangrar para fora das costuras
        k = cv2.blur(m.astype(np.float32), (3,3)); d = cv2.blur((img*m[...,None]).astype(np.float32), (3,3)); novo = (~m) & (k > 0)
        img[novo] = d[novo]/k[novo][:,None]; m = m | novo
    img = cv2.resize(img.astype(np.float32), (NT//2, NT//2), interpolation=cv2.INTER_AREA) if os.environ.get('TEX') == '1k' else img
    return cv2.imencode('.jpg', np.clip(img[...,::-1]*255+.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tobytes()

# ------------------------------------------------------------------ roupa
viz = [set() for _ in range(nb)]
for f in Q:
    for k in range(4): viz[f[k]] |= {f[(k+1)%4], f[k-1]}
mv = np.array([max(len(v), 1) for v in viz]); ligI = np.repeat(np.arange(nb), [len(v) for v in viz]); ligJ = np.array([j for v in viz for j in v])
def media(x): s = np.zeros_like(x); np.add.at(s, ligI, x[ligJ]); return s/(mv if x.ndim == 1 else mv[:,None])
FOLGA = {'tronco':.024,'braco':.017,'perna':.024,'pe':.02,'mao':.0045,'pescoco':.006,'cabeca':0}
fo = np.array([FOLGA[z] for z in zv])
fo = np.where((zv == 'tronco') & (rest[:,1] < BAINHA), .017, fo)
for _ in range(3): fo = (fo + media(fo))/2
fo[zv == 'mao'] = np.minimum(fo[zv == 'mao'], .007)
VOLTAS = {'pe':4,'perna':9,'tronco':9,'braco':5}
vz = np.array([VOLTAS.get(z, 0) for z in zv])
def fato(parte, pes):
    pos, P, R = posar(pes)
    alarga = (zv == 'tronco') & (rest[:,1] > 1.0); pos[alarga,0] *= 1.06
    tq = np.vstack([Q[:,[0,1,2]], Q[:,[0,2,3]]])
    for k in range(10):
        m = media(pos); a = vz > k; pos[a] = (pos[a]+m[a])/2
    n = normais(pos, tq); pos = pos + n*fo[:,None]
    # dividir a roupa em quatro e dar-lhe dobras; as maos ja tem malha fina
    def emite(sel, divide):
        q, qt, z = Q[sel], QT[sel], zq[sel]
        ch, inv = np.unique(np.stack([q.ravel(), qt.ravel()], 1), axis=0, return_inverse=True); F4 = inv.reshape(-1,4)
        p, r, uv = pos[ch[:,0]], rest[ch[:,0]], vt[ch[:,1]]; zz = zv[ch[:,0]].copy()
        if divide:
            for _ in range(1):
                ids = {}; ex = []
                def meio(a, b):
                    k = (min(a,b), max(a,b))
                    if k not in ids: ids[k] = len(p)+len(ex); ex.append((a,b,a,b))
                    return ids[k]
                nf, nz_ = [], []
                for f, zf in zip(F4, z):
                    m = [meio(f[k], f[(k+1)%4]) for k in range(4)]; c = len(p)+len(ex); ex.append(tuple(f))
                    nf += [(f[0],m[0],c,m[3]), (m[0],f[1],m[1],c), (c,m[1],f[2],m[2]), (m[3],c,m[2],f[3])]; nz_ += [zf]*4
                ex = np.array(ex); zz = np.concatenate([zz, zz[ex[:,0]]])
                p, r, uv = (np.vstack([a, a[ex].mean(1)]) for a in (p, r, uv)); F4 = np.array(nf); z = np.array(nz_)
        # soldar pela posicao em repouso para alisar e calcular normais sem costuras
        _, w = np.unique(np.round(r, 5), axis=0, return_inverse=True); w = w.ravel(); nw = w.max()+1
        def une(x): s = np.zeros((nw, x.shape[1])); np.add.at(s, w, x); return s/np.bincount(w)[:,None]
        pw, rw = une(p), une(r); Fw = w[F4]; tw = np.vstack([Fw[:,[0,1,2]], Fw[:,[0,2,3]]])
        if divide:
            ar = np.vstack([Fw[:,[0,1]],Fw[:,[1,2]],Fw[:,[2,3]],Fw[:,[3,0]]]); cnt = np.bincount(ar.ravel(), minlength=nw)[:,None]
            borda = np.zeros(nw, bool); eu, ec = np.unique(np.sort(ar, 1), axis=0, return_counts=True); borda[eu[ec == 1].ravel()] = True
            for _ in range(2):
                s = np.zeros_like(pw); np.add.at(s, ar[:,0], pw[ar[:,1]]); np.add.at(s, ar[:,1], pw[ar[:,0]]); pw = np.where(borda[:,None], pw, (pw + s/cnt)/2)
            zw = np.empty(nw, dtype='<U8'); zw[w] = zz
            nn = normais(pw, tw); al = pregas(rw, zw)
            al = al + np.where((zw == 'tronco'), .009*sm(BAINHA-.006, BAINHA+.004, rw[:,1]), 0)
            pw = pw + nn*al[:,None]
        nn = normais(pw, tw)
        t3 = np.vstack([F4[:,[0,1,2]], F4[:,[0,2,3]]])
        return pw[w], nn[w], np.c_[uv[:,0], 1-uv[:,1]], t3, np.concatenate([z, z]), rw[w][t3].mean(1)
    alto = {s: rest[:,1] for s in 'LR'}
    roupa = (np.isin(zq, ['tronco','braco','perna','pescoco']) | ((zq == 'cabeca') & (cq[:,1] < 1.53))) & ~((zq == 'perna') & (cq[:,1] < .30))
    *r, z3, c3 = emite(roupa, True); tr_ = (z3 == 'perna') | ((z3 == 'braco') & (braco_t(c3)[0] > .95))      # antebracos e pernas a parte: na primeira pessoa o resto fica escondido
    for p_, m in ((parte, ~tr_), ('membros', tr_)): texturados.append((p_, 'fato', *r[:3], r[3][m]))
    texturados.append(('membros', 'fato', *emite(zq == 'mao', False)[:4]))
    punhos('membros', P, R); botas('membros', P, R)
    return P, R

def anel(c, eixo, a, b, u=None, k=20, e=1.0):
    eixo = nz(eixo); u = nz(np.cross(eixo, V(0,0,1) if abs(eixo[2]) < .9 else V(1,0,0))) if u is None else nz(u - eixo*(u@eixo)); w = np.cross(eixo, u)
    q = np.linspace(0, 2*np.pi, k, endpoint=False); s = lambda x: np.sign(x)*np.abs(x)**e
    return c + np.outer(s(np.cos(q))*a, u) + np.outer(s(np.sin(q))*b, w)
def punhos(parte, P, R):
    for s in 'LR':
        w = P['wrist.'+s]; d = nz(P['wrist.'+s]-P['lowerarm01.'+s])
        larg = R['wrist.'+s] @ (head['finger2-1.'+s]-head['finger5-1.'+s])
        loft(parte, 'punho', [anel(w + d*h, d, r*1.12, r*.93, larg, 24) for h, r in ((-.062,.030),(-.060,.040),(-.048,.0425),(-.030,.0395),(-.012,.037),(.004,.036),(.008,.030))])

# ------------------------------------------------------------------ botas de motocross
def botas(parte, P, R):
    for s in 'LR':
        k, a = P['lowerleg01.'+s], P['foot.'+s]; x = lado[s]
        up = nz(k-a); fr = nz(V(0,0,-1) - up*(V(0,0,-1)@up)); la = np.cross(up, fr); la *= np.sign(la[0]*x)     # la: para fora
        Lp = np.linalg.norm(k-a)
        # cano: (altura, meia largura, meio fundo, avanco)
        perf = [(-.005,.046,.058,.004),(.05,.047,.057,.002),(.10,.050,.060,-.004),(.16,.056,.066,-.010),(.22,.061,.071,-.013),(.275,.063,.073,-.012),(.30,.064,.074,-.010)]
        perf = [(h*Lp/.42, *r) for h, *r in perf]
        S = suave([list(q) for q in perf], 4); S = [tuple(q) for q in S]
        def ponto(h, ang, dx=0.0):  # ang 0 = frente, + = fora
            q = [np.interp(h, [t[0] for t in S], [t[j] for t in S]) for j in (1,2,3)]
            sp = lambda v: np.sign(v)*np.abs(v)**.86
            return a + up*h + fr*(q[2] + (q[1]+dx)*sp(np.cos(ang))) + la*((q[0]+dx)*sp(np.sin(ang)))
        A_ = np.linspace(-np.pi, np.pi, 28, endpoint=False)
        loft(parte, 'botas', [[ponto(h, t) for t in A_] for h, *_ in S[::2]], tapa=False)
        topo = S[-1][0]
        loft(parte, 'bota_preta', [[ponto(topo-.022, t, .001) for t in A_], [ponto(topo-.020, t, .006) for t in A_], [ponto(topo+.004, t, .007) for t in A_], [ponto(topo+.010, t, .002) for t in A_], [ponto(topo+.002, t, -.008) for t in A_]], tapa=False)
        def placa(mat, h0, h1, a0, a1, alt, chan=.12, nh=8, na=10):   # placa saliente com bordos chanfrados
            G = []
            for i in range(nh):
                u = i/(nh-1); ln = []
                for j in range(na):
                    w = j/(na-1); b = min(min(u,1-u)*(h1-h0)/.008, min(w,1-w)*abs(a1-a0)*.065/.008, 1)
                    estr = 1 - chan*(u-.5)**2*2
                    ln.append(ponto(h0+(h1-h0)*u, (a0+a1)/2 + (a1-a0)*(w-.5)*estr, alt*np.sqrt(max(b,0)) - .002*(b <= 0)))
                G.append(ln)
            v = np.array(G).reshape(-1,3); f = grelha(nh, na); n = normais(v, f)
            if ((v.mean(0) - (a+up*(h0+h1)/2)) @ n.mean(0)) < 0: f = f[:, ::-1]; n = -n
            add(parte, mat, v, n, f)
        placa('bota_cor', .135*Lp/.42, topo-.034, -.62, .62, .008); placa('bota_preta', .055*Lp/.42, .125*Lp/.42, -.70, .70, .006)
        placa('bota_preta', .06*Lp/.42, .20*Lp/.42, 2.35, 3.93, .006)
        placa('bota_cor', .225*Lp/.42, topo-.034, 2.55, 3.73, .006)
        placa('bota_preta', .10*Lp/.42, topo-.05, -2.05, -1.1, .003)     # zona de borracha por dentro
        for h in (.095,.155,.215,.262):    # fivelas, do lado de fora
            h *= Lp/.42; placa('bota_preta', h-.010, h+.010, .72, 2.1, .0065); placa('fivela', h-.012, h+.012, 1.15, 1.62, .0115)
        # pe: segue a direcao do osso do pe
        Rf = R['foot.'+s]; f0 = Rf @ V(0,0,-1); u0 = Rf @ V(0,1,0); l0 = np.cross(u0, f0); l0 *= np.sign(l0[0]*x)
        base = -.082                       # sola abaixo do tornozelo
        #       z      meia larg, topo,  desvio para fora
        pe = [(-.082,.022,.012,0),(-.076,.033,.030,0),(-.055,.040,.048,0),(-.02,.043,.060,0),(.02,.044,.060,.000),(.06,.046,.040,.002),(.10,.049,.014,.004),(.14,.051,-.006,.004),(.175,.048,-.018,.002),(.198,.040,-.028,-.001),(.212,.024,-.040,-.003)]
        E = suave([list(q) for q in pe], 2)
        def secao(e, inf, mx=0., cima=None):
            z, w, t, d = e; t = t if cima is None else cima; h = (t-inf)/2; c = a + f0*z + u0*(inf+h) + l0*d
            q = np.linspace(0, 2*np.pi, 24, endpoint=False); sp = lambda v, p: np.sign(v)*np.abs(v)**p
            return c + np.outer(sp(np.cos(q), .62)*(w+mx), l0) + np.outer(sp(np.sin(q), .72)*h, u0)
        loft(parte, 'botas', [secao(e, base+.010) for e in E])
        loft(parte, 'sola', [secao((e[0]*1.02, e[1], 0, e[3]), base-.012, .004, base+.016) for e in E])
        loft(parte, 'bota_preta', [secao((e[0]+.004, e[1], e[2]+.003, e[3]), base+.012, .0035) for e in E if e[0] > .142])   # biqueira
        loft(parte, 'bota_preta', [secao((e[0]-.004, e[1], min(e[2], .022), e[3]), base+.012, .004) for e in E if e[0] < -.03])   # calcanhar
        for z in (.045,.092):    # correias do peito do pe
            es = [np.interp(z+dz, E[:,0], E[:,j]) for dz in (0,) for j in (1,2,3)]
            loft(parte, 'bota_cor' if z < .06 else 'bota_preta', [secao((z+dz, es[0], es[1]-(dz)*.5, es[2]), base+.02, m, es[1]-dz*.6+m) for dz, m in ((-.013,-.001),(-.011,.004),(.011,.004),(.013,-.001))])

# ------------------------------------------------------------------ capacete, pala e oculos (presos a cabeca)
texturados = []
CC = V(0,1.672,-.050); EC = V(.121,.146,.150)
def furos():      # os dois furos da casca: visor (frente) e pescoco (baixo), por transformacao conforme
    est = lambda d: (d[...,0] + 1j*d[...,2])/(1 - d[...,1] + 1e-9)           # estereografica a partir do cimo... inverso em baixo
    return est
def direcao(lat, lon): return np.stack([np.cos(lat)*np.sin(lon), np.sin(lat), -np.cos(lat)*np.cos(lon)], -1)
def latlon(d): return np.arcsin(np.clip(d[...,1], -1, 1)), np.arctan2(d[...,0], -d[...,2])
def f_visor(d):   # <0 dentro da abertura
    la, lo = latlon(d); return (np.abs(lo/1.08)**2.7 + np.abs((la-.085)/np.where(la > .085, .345, .36 - .08*np.clip(np.abs(lo),0,1)))**2.7) - 1
def f_pescoco(d): la, lo = latlon(d); return (-.74 + .05*np.cos(lo)) - la      # >0 dentro do furo de baixo
def raio(d):      # forma da casca: elipsoide + queixeira avancada + vincos
    la, lo = latlon(d); p = d*EC
    q = sm(-.12, -.42, la)*np.exp(-(lo/.80)**2)
    p[...,2] -= .062*q; p[...,0] *= 1 - .10*q; p[...,1] -= .006*q
    p[...,2] += .016*sm(-.1, .6, la)*sm(2.0, 2.9, np.abs(lo))            # nuca mais comprida
    vin = .005*np.exp(-((np.abs(lo) - (.42 + .35*sm(.5,1.2,la)))/.07)**2)*sm(.50, .72, la)*sm(1.5,1.2,la)      # nervuras no alto
    vin = vin + .004*np.exp(-((la + .05 - .10*np.cos(lo))/.05)**2)*sm(1.15, 1.5, np.abs(lo))
    return p + d*vin[...,None]
Hp = None
def pala(C, R):
    # pala: lamina curva com nervuras, por cima da testa
    nx, nz2 = 33, 22; X = np.linspace(-1, 1, nx); Zs = np.linspace(0, 1, nz2); G = np.zeros((nz2, nx, 3))
    for i, t in enumerate(Zs):
        larg = .108 - .010*t - .030*max(t-.72, 0)**1.4*4
        for j, x in enumerate(X):
            arco = .034*(1-np.abs(x)**2.4)*(1-.25*t) + .007*np.exp(-((abs(x)-.42)/.10)**2)*sm(0,.25,t)*(1-.5*t) - .010*sm(.86,1,abs(x))
            ponta = .022*(1-x*x)*t
            G[i,j] = V(x*larg, 1.765 + arco + .030*t - .020*t*t - .012*(1-t), -.105 - .150*t - ponta - .022*(1-x*x)*(1-t))
    v = G.reshape(-1,3); f = grelha(nz2, nx); n = normais(v, f)
    if n[:,1].mean() < 0: f = f[:, ::-1]; n = -n
    uvp = np.stack([np.tile(X*.5+.5, nz2), np.repeat(Zs, nx)], 1)
    texturados.append((C, 'pala', Hp(v), n @ R['head'].T, uvp, f)); vb = v - n*.0035; add(C, 'cap_preto', Hp(vb), -n @ R['head'].T, f[:, ::-1])
    contorno = [G[0,j] for j in range(nx)] + [G[i,-1] for i in range(1,nz2)] + [G[-1,j] for j in range(nx-2,-1,-1)] + [G[i,0] for i in range(nz2-2,-1,-1)]
    tubo(C, 'cap_preto', [Hp(p - V(0,.0017,0)) for p in contorno], .0024, 6)
    for s in (-1,1):   # apoios da pala
        c = V(s*.107,1.752,-.088); bloco(C, 'cap_preto', Hp(c), (.016,.044,.070), .5, R['head'] @ rot((1,0,0), .35)); bloco(C, 'fivela', Hp(c + V(s*.008,.004,.010)), (.006,.015,.015), .9, R['head'])
def capacete(R, P):
    global Hp
    Hp = lambda p: (np.asarray(p, float) - head['head']) @ R['head'].T + P['head']
    C = 'capacete'; est = lambda d: (d[...,0] + 1j*d[...,1])/(1 + d[...,2] + 1e-12)
    inv = lambda z: np.stack([2*z.real, 2*z.imag, 1-np.abs(z)**2], -1)/(1+np.abs(z)**2)[...,None]
    # eixo de projecao rodado: polos no centro do visor e no centro do pescoco, por Mobius
    b1 = direcao(np.array(.085), np.array(0.)); b2 = V(0,-1,.0)
    Z_ = lambda d: est(d); za, zb = Z_(b1*1.0), Z_(b2*1.0)
    nu, nv = 96, 40; us = np.linspace(0, 2*np.pi, nu, endpoint=False)
    def D(u, v):   # u angulo, v = log|w|
        np.seterr(all='ignore')
        w = np.exp(v + 1j*u); z = (za - w*zb)/(1 - w); return inv(z)
    vs = np.linspace(-5, 5, 2001); borda1, borda2 = [], []
    for u in us:
        d = D(np.full(2001, u), vs); fv = f_visor(d); fp = f_pescoco(d)
        i = np.where(fv < 0)[0]; j = np.where(fp > 0)[0]; v1 = vs[i.max()] if len(i) else -5; j = j[j > (i.max() if len(i) else 0)]; borda1.append(v1); borda2.append(vs[j.min()])
    b_1, b_2 = np.array(borda1), np.array(borda2)
    al = lambda b: np.real(np.fft.ifft(np.fft.fft(b)*(np.abs(np.fft.fftfreq(nu, 1/nu)) < 20)))
    b_1, b_2 = al(b_1), al(b_2)
    G = np.array([D(us, b_1 + (b_2-b_1)*t) for t in np.linspace(0, 1, nv)])     # (nv, nu, 3)
    S = CC + raio(G); cn = CC
    v = S.reshape(-1,3); f = grelha(nv, nu, fecha_v=True); n = normais(v, f)
    if ((v-cn)*n).sum() < 0: f = f[:, ::-1]; n = -n
    la, lo = latlon(G.reshape(-1,3)); uv = np.stack([lo/(2*np.pi)+.5, .5-la/np.pi], 1)
    # costura da textura atras
    tri = f; du = np.ptp(uv[tri][:,:,0], axis=1) > .5; vv, nn, uu = v[tri[du].ravel()], n[tri[du].ravel()], uv[tri[du].ravel()].copy()
    uu = uu.reshape(-1,3,2); uu[...,0] += (uu[...,0] < .5); uu = uu.reshape(-1,2)
    fx = np.vstack([tri[~du], np.arange(len(vv)).reshape(-1,3)+len(v)])
    texturados.append((C, 'capacete', Hp(np.vstack([v, vv])), np.vstack([n, nn]) @ R['head'].T, np.vstack([uv, uu]), fx))
    # interior e debruns
    vi = (v - n*.012).reshape(nv,nu,3)[::3, ::3]; fi = grelha(len(vi), nu//3, fecha_v=True); ni = normais(vi.reshape(-1,3), fi)
    if ((vi.reshape(-1,3)-cn)*ni).sum() > 0: fi = fi[:, ::-1]; ni = -ni
    add(C, 'cap_forro', Hp(vi.reshape(-1,3)), ni @ R['head'].T, fi)
    for k, r in ((0,.0062),(nv-1,.0062)):
        pts = [Hp(p) for p in S[k] - (n.reshape(nv,nu,3)[k])*.004]; tubo(C, 'cap_preto', pts + pts[:2], r, 6)
    # entradas de ar: queixeira (centro e lados) e testa
    def sup(la, lo, alt=0.):
        d = direcao(np.asarray(la, float), np.asarray(lo, float)); e = 1e-3
        p = raio(d); t1 = raio(direcao(np.asarray(la)+e, np.asarray(lo, float)))-p; t2 = raio(direcao(np.asarray(la, float), np.asarray(lo)+e))-p
        n_ = nz(np.cross(t1, t2)); n_ = n_*np.sign((n_*d).sum(-1, keepdims=True)); return CC + p + n_*np.asarray(alt)[...,None]
    def remendo(mat, la0, la1, lo0, lo1, alt, ce=.0, na=12, nb_=14, corte=0.):
        u, w = np.meshgrid(np.linspace(0,1,na), np.linspace(0,1,nb_), indexing='ij'); b = np.minimum(np.minimum(u,1-u)*abs(la1-la0)*.15, np.minimum(w,1-w)*abs(lo1-lo0)*.15)/.004
        L = lo0 + (lo1-lo0)*w + corte*(u-.5); g = sup(la0 + (la1-la0)*u + ce*(w-.5), L, alt*np.sqrt(np.clip(b,0,1)) - .001*(b <= 0))
        v = g.reshape(-1,3); f = grelha(na, nb_); n_ = normais(v, f)
        if ((v-CC)*n_).sum() < 0: f = f[:, ::-1]; n_ = -n_
        add(C, mat, Hp(v), n_ @ R['head'].T, f)
    remendo('cap_preto', -.50, -.37, -.20, .20, .003)
    for q in (-.10, 0, .10): remendo('fita', -.49, -.38, q-.012, q+.012, .006, na=8, nb_=6)
    for s in (-1,1):
        remendo('cap_preto', -.47, -.36, s*.34, s*.72, .003, ce=s*.10*s, corte=s*.06)
        remendo('cap_preto', .62, .74, s*.14, s*.34, .003, corte=-s*.05); remendo('cap_preto', .10, .30, s*2.35, s*2.60, .003, corte=s*.10)
    if PALA: pala(C, R)
    # oculos: aro, espuma e lente, dentro da abertura
    EO = V(.104,.140,.143)
    def oc(a, k, av):  # contorno superelipse; k escala; av avanco
        s = lambda x, p: np.sign(x)*np.abs(x)**p
        lo = .80*k*s(np.cos(a), .72); la = .045 + .235*k*s(np.sin(a), .75)
        la = la + np.where(np.sin(a) < 0, .13*k*np.exp(-(lo/.16)**2)*np.abs(np.sin(a)), 0)      # recorte do nariz
        d = direcao(la, lo); return CC + d*EO + nz(d*V(1,.3,1))*np.asarray(av)[...,None] if np.ndim(av) else CC + d*EO + nz(d*V(1,.3,1))*av
    a_ = np.linspace(0, 2*np.pi, 72, endpoint=False)
    def coroa(mat, cam):
        S = np.array([oc(a_, k, av) for k, av in cam]); v = S.reshape(-1,3); f = grelha(len(cam), 72, fecha_v=True); n = normais(v, f)
        m = len(cam)//2; c = v.reshape(len(cam),72,3)
        if n.reshape(len(cam),72,3)[m][:, 2].mean() > 0: f = f[:, ::-1]; n = -n
        add(C, mat, Hp(v), n @ R['head'].T, f)
    coroa('espuma', [(1.14,-.030),(1.13,-.004),(1.08,.000)]); coroa('oculos', [(1.10,-.004),(1.10,.009),(1.06,.014),(.97,.0145),(.90,.012),(.885,.005)])
    coroa('fita', [(1.045,.0135),(1.04,.0158),(1.00,.0162),(.995,.0138)])
    S = np.array([oc(a_, k, .0065+.004*(1-k*k)) for k in np.linspace(.90, .02, 12)]); v = S.reshape(-1,3); f = grelha(12, 72, fecha_v=True); n = normais(v, f)
    if n[:,2].mean() > 0: f = f[:, ::-1]; n = -n
    add(C, 'lente', Hp(v), n @ R['head'].T, f)
    # fita dos oculos a volta do casco
    for mat, a0, a1, alt in (('fita_preta', -.135, .135, .0030), ('fita', -.075, .075, .0042)):
        lo = np.concatenate([np.linspace(1.0, 2*np.pi-1.0, 60)]); g = []
        for q, al_ in ((a0,-.001),(a0+.008,alt),(a1-.008,alt),(a1,-.001)): g.append(sup(.055 + q*(1-.12*np.cos(lo)), lo, np.full(60, al_)))
        g = np.array(g); v = g.reshape(-1,3); f = grelha(4, 60); n = normais(v, f)
        if ((v-CC)*n).sum() < 0: f = f[:, ::-1]; n = -n
        add(C, mat, Hp(v), n @ R['head'].T, f)
    for s in (-1,1): bloco(C, 'oculos', Hp(CC + direcao(np.array(.05), np.array(s*.98))*V(.112,.14,.146)), (.012,.050,.034), .5, R['head'] @ rot((0,1,0), -s*.75))
    return CC

def tex_capacete():
    W_, H_ = 1024, 512; SS = 2; lo, la = np.meshgrid((np.arange(W_*SS)+.5)/(W_*SS)*2*np.pi-np.pi, np.pi/2-(np.arange(H_*SS)+.5)/(H_*SS)*np.pi)
    al = np.abs(lo); c = np.tile(BRA, (H_*SS, W_*SS, 1)).astype(float)
    def poe(m, cor): c[m] = cor
    d = la - (.30 + .42*(al-1.2))                                 # corte lateral em seta
    poe(d < 0, PRE); poe((d > 0) & (d < .10), LAR); poe((d > .15) & (d < .185), PRE)
    d2 = la - (-.42 + .30*al); poe((d2 < 0) & (al < 1.6), LAR); poe((d2 > 0) & (d2 < .05) & (al < 1.62), BRA)
    x = np.cos(la)*np.sin(lo); topo = la > .42
    poe(topo & (np.abs(x) < .20) & (np.abs(x) > .06), LAR); poe(topo & (np.abs(x) <= .035), PRE)
    poe((al > 2.55) & (la < .45) & (la > .28), LAR)
    c *= (1 + .012*np.random.default_rng(1).normal(size=c.shape[:2]))[...,None]
    c = cv2.resize(c.astype(np.float32), (W_, H_), interpolation=cv2.INTER_AREA)
    return cv2.imencode('.jpg', np.clip(c[...,::-1]*255+.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tobytes()
def tex_pala():
    n = 1024; x, t = np.meshgrid((np.arange(n)+.5)/n*2-1, (np.arange(n)+.5)/n); c = np.tile(LAR, (n,n,1)).astype(float); a = np.abs(x)
    c[a > .62 + .25*t] = PRE; c[(a > .55 + .25*t) & (a < .62 + .25*t)] = BRA; c[(a < .16 - .10*t)] = PRE; c[(a > .16 - .10*t) & (a < .20 - .10*t)] = BRA
    c = cv2.resize(c.astype(np.float32), (256,256), interpolation=cv2.INTER_AREA)
    return cv2.imencode('.jpg', np.clip(c[...,::-1]*255+.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])[1].tobytes()

# ------------------------------------------------------------------ poses
def lbs(P, R):
    pos = np.zeros((nb,3))
    for b, l in W.items():
        ix = np.array([i for i,_ in l]); w = np.array([w for _,w in l]); pos[ix] += w[:,None]*((rest[ix]-head[b]) @ R[b].T + P[b])
    sem = total < 1e-6; pos[~sem] /= total[~sem,None]; return pos
def pescoco(P, R):      # pele do pescoco em preto, gola e o fundo escuro por tras dos oculos
    pc = lbs(P, R); m = np.isin(zq, ['cabeca','pescoco']) & (cq[:,1] > 1.47) & (cq[:,1] < 1.60) & (np.abs(cq[:,0]) < .09)
    tq = np.vstack([Q[m][:,[0,1,2]], Q[m][:,[0,2,3]]]); n = normais(pc, np.vstack([Q[:,[0,1,2]], Q[:,[0,2,3]]])); ix, inv_ = np.unique(tq, return_inverse=True)
    add('piloto', 'balaclava', (pc + n*.003)[ix], n[ix], inv_.reshape(-1,3))
    e = nz(R['neck01'] @ V(0,1,0)); cg = P['neck01']*.45 + P['neck02']*.55
    loft('piloto', 'gola', [anel(cg + e*h + V(0,0,av), e, r*1.04, r*.98, V(1,0,0), 36) for h, r, av in ((-.085,.090,.004),(-.050,.088,.002),(-.030,.080,.000),(-.010,.0745,0),(.012,.072,-.002),(.016,.070,-.002),(.014,.066,-.002),(-.02,.064,0))], tapa=False)
def recolhe():      # tudo o que foi emitido, como lista de (parte, material, v, n, uv, f)
    r = [(p, m, v, n, uv, f) for p, m, v, n, uv, f in texturados]
    for p, ms in partes.items(): r += [(p, m, np.vstack(s[0]), np.vstack(s[1]), None, np.vstack(s[2])) for m, s in ms.items()]
    texturados.clear(); partes.clear(); return r
VIRA = {'guia_e1': .26, 'guia_e2': .62, 'guia_d1': -.26, 'guia_d2': -.62}      # rotacao da direcao em cada pose, em radianos
def fazer(cen, eixos, coluna, eixo):
    """devolve (superficies da pose base, {pose: [(v, n) por superficie]}, capacete no referencial da cabeca, {pose: posicao da cabeca; 'mexe': o que cada pose faz a cabeca, para dados.json}, texturas)"""
    pousado = PE['sentado']; sent = {-1: pousado(-1), 1: pousado(1)}; no_chao = {-1: PE['chao'], 1: pousado(1)}
    def pose(pes, vira=0.0, tronco=0.0, corpo=QUIETO):
        global TRONCO, CORPO
        TRONCO = tronco; CORPO = corpo; M_ = rot(eixo, vira)
        for x in (-1, 1): CEN_P[x] = coluna + M_ @ (cen[x]-coluna); EIXO_P[x] = M_ @ eixos[x]; PUNHO[x] = CEN_P[x] + V(0,.02,.085)
        for _ in range(8):      # acertar o pulso ate o punho do guiador passar pelo meio da mao fechada
            _, P, R = posar(pes); erro = {}
            for s in 'LR':
                x = int(lado[s]); buraco = np.mean([P['finger%d-%d.%s' % (d, k, s)] for d in (2,3,4,5) for k in (1,2,3)], axis=0) + V(0,-.004,.016)
                erro[x] = float(np.linalg.norm(CEN_P[x]-buraco)); PUNHO[x] = PUNHO[x] + CEN_P[x] - buraco
        P, R = fato('piloto', pes); pescoco(P, R); assert max(erro.values()) < .003, 'maos fora dos punhos: %s' % erro; print('  pose: maos a %.1f e %.1f mm dos punhos' % (erro[-1]*1000, erro[1]*1000)); return P, R
    P0, R0 = pose(sent); base = recolhe(); capacete(R0, P0); bloco('capacete', 'balaclava', Hp((0,1.655,-.045)), (.185,.25,.215), .9, R0['head'], (16,24))
    cap = [(p, m, v - P0['head'], n, uv, f) for p, m, v, n, uv, f in recolhe()]; cab = {'base': P0['head'], 'mexe': {}}; poses = {}; lado_ = lambda x: {**QUIETO, **CORPOS['tronco'], 'anca': CORPOS['tronco']['anca']*V(x,1,1)}
    for nome, a in {'parado': (no_chao,), **{k: (sent, x) for k, x in VIRA.items()}, 'tronco_e': (sent, 0.0, -.30, lado_(-1)), 'tronco_d': (sent, 0.0, .30, lado_(1)), **{k: (sent, 0.0, 0.0, CORPOS[k]) for k in ('frente', 'tras', 'de_pe')}}.items():
        P, R = pose(*a); r = recolhe(); assert [(x[1], len(x[2])) for x in r] == [(x[1], len(x[2])) for x in base]; poses[nome] = [(x[2], x[3]) for x in r]; cab[nome] = P['head']
        D_ = R['head'] @ R0['head'].T; cab['mexe'][nome] = [round(float(q), 4) for q in (*(P['head']-P0['head']), np.arctan2(D_[2,1]-D_[1,2], D_[1,1]+D_[2,2]), np.arctan2(D_[1,0]-D_[0,1], D_[0,0]+D_[1,1]))]      # dx, dy, dz, para cima, para a esquerda
    return base, poses, cap, cab, {'fato': textura_fato(), 'capacete': tex_capacete(), 'pala': tex_pala()}
