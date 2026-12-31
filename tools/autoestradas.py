"""Piso liso nas autoestradas, acessos e portagens. Chamado por build_map.py.
perfil(): depois de resolvidas as alturas de todas as ruas, refaz so as da autoestrada como uma curva suave (sem quebras de inclinacao), a mesma altura onde duas faixas se encostam e
com a altura livre nos cruzamentos desnivelados. relevo(): no fim das obras no terreno, poe a malha exatamente a essa altura debaixo do alcatrao; debaixo dos tabuleiros a terra desce.
Porque: a media geral do pavimento (build_map.py) deixava a terra subir ate 0,8 m acima do tabuleiro na ponta dos viadutos e um serrilhado onde o acesso encosta a faixa. Teste: autoestradas."""
import math, collections as C, numpy as np, shapely
from scipy import sparse
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point
LAMBDA = {0: 60., 1: 30.}      # metros: ondas mais curtas do que cerca de 6 vezes isto desaparecem (0 faixa principal, 1 acessos)
LIVRE = 5.4                    # altura minima entre os eixos num cruzamento desnivelado
BORDA = 2.9                    # diagonal de um quadrado da malha: ate aqui os pontos seguram alcatrao
TALUDE = 14.

def _mw(roads): return [r for r in roads if r.cls == 'motorway' and len(r.v) > 1]
def _passos(r): return np.maximum(np.hypot(*np.diff(r.xz, axis=0).T), .3)      # distancias a serio: r.t e de antes de as curvas serem arredondadas
def _em(r, u): return np.interp(u, r.t, r.xz[:, 0]), np.interp(u, r.t, r.xz[:, 1])

def perfil(m, roads, hv, cruz):
    """cruz = [(vertice de cima, vertice de baixo)]. Muda hv."""
    R = _mw(roads)
    if not R: return
    vs = np.unique(np.concatenate([r.v for r in R])); ix = {int(v): i for i, v in enumerate(vs)}; h0 = hv[vs].copy(); n = len(vs); E = []      # E: [(indices, coeficientes, valor)]
    outras = C.defaultdict(set)
    for r in roads:
        if r.cls != 'motorway':
            for v in r.v:
                if int(v) in ix: outras[int(v)].add(r.cls)
    ds = np.zeros(n); wd = np.ones(n)
    for r in R:
        d = _passos(r); k = [ix[int(v)] for v in r.v]
        for i in range(len(d)): ds[k[i]] += d[i] / 2; ds[k[i + 1]] += d[i] / 2
        for i in np.nonzero(r.br)[0]: wd[k[i]] = .15
    for v, c in outras.items(): wd[ix[v]] = 25 if c - {'service', 'track', 'unknown'} else 1.5      # onde o acesso acaba numa rua, manda a rua
    for i in range(n): w = math.sqrt(max(ds[i], .5)) * wd[i]; E.append(((i,), (w,), w * h0[i]))
    def curva(a, b, c, d1, d2, lam): w = lam ** 2 / math.sqrt((d1 + d2) / 2); E.append(((a, b, c), (w / d1, -w * (1 / d1 + 1 / d2), w / d2), 0.))
    pontas = C.defaultdict(list)
    for r in R:
        k = [ix[int(v)] for v in r.v]; d = _passos(r); lam = LAMBDA[int(r.link)]
        for i in range(1, len(k) - 1): curva(k[i - 1], k[i], k[i + 1], d[i - 1], d[i], lam)
        for i, j in ((0, 1), (-1, -2)): u = r.xz[j] - r.xz[i]; l = max(float(np.hypot(*u)), .5); pontas[k[i]].append((k[j], u / l, l, lam))
    for v, L in pontas.items():
        for i in range(len(L)):
            for j in range(i):
                if L[i][0] != L[j][0] and float(L[i][1] @ L[j][1]) < -.8: curva(L[i][0], v, L[j][0], L[i][2], L[j][2], min(L[i][3], L[j][3]))
    enc = 0
    for r in R:       # faixas encostadas: mesma altura enquanto o alcatrao for comum
        cx = r.g.buffer(16).bounds
        for a in R:
            if a is r or not a.g.intersects(shapely.box(*cx)): continue
            d = shapely.distance(a.g, shapely.points(r.xz)); jt = (r.w + a.w) / 2; u = shapely.line_locate_point(a.g, shapely.points(r.xz)) * a.L / a.g.length
            for k in np.nonzero(d < jt + 3)[0]:
                if r.v[k] in a.v or not 0 < u[k] < a.L: continue
                j = int(np.clip(np.searchsorted(a.t, u[k]) - 1, 0, len(a.v) - 2)); f = float((u[k] - a.t[j]) / max(a.t[j + 1] - a.t[j], .1)); ya = hv[a.v[j]] * (1 - f) + hv[a.v[j + 1]] * f
                if a.lv[j] != r.lv[k] and not (a.br[j] or r.br[k]) or abs(ya - hv[r.v[k]]) > 3: continue
                w = 8. * math.sqrt(5) * float(np.clip((jt + 3 - d[k]) / 3, 0, 1)); E.append(((ix[int(r.v[k])], ix[int(a.v[j])], ix[int(a.v[j + 1])]), (w, -w * (1 - f), -w * f), 0.)); enc += 1
    extra = {}
    for volta in range(8):
        T = E + list(extra.values()); l = np.repeat(np.arange(len(T)), [len(e[0]) for e in T]); A = sparse.csr_matrix((np.concatenate([e[1] for e in T]), (l, np.concatenate([e[0] for e in T]))), (len(T), n)); h = spsolve((A.T @ A).tocsc(), A.T @ np.array([e[2] for e in T])); mau = 0
        y = lambda v: h[ix[int(v)]] if int(v) in ix else hv[v]
        for c, (cima, baixo) in enumerate(cruz):
            if int(cima) not in ix and int(baixo) not in ix: continue
            vao = y(cima) - y(baixo); quer = min(LIVRE, hv[cima] - hv[baixo])
            if vao > quer - .05: continue
            mau += 1; w = 12. * 2 ** volta; i, f, b = [], [], quer
            if int(cima) in ix: i.append(ix[int(cima)]); f.append(w)
            else: b -= hv[cima]
            if int(baixo) in ix: i.append(ix[int(baixo)]); f.append(-w)
            else: b += hv[baixo]
            extra[c] = (i, f, w * b)
        if not mau: break
    dif = h - h0; hv[vs] = h; m.STATS['autoestradas_perfil_max_m'] = round(float(np.abs(dif).max()), 2)
    m.log('autoestradas: perfil refeito em %d pontos, media %.2f m, p99 %.2f m, maximo %.2f m; %d encostos, %d cruzamentos segurados, %d por resolver' % (n, np.abs(dif).mean(), np.percentile(np.abs(dif), 99), np.abs(dif).max(), enc, len(extra), mau))

def relevo(m):
    H, G, HF = m.H, m.G, m.HALF; R = _mw(m.roads)
    if not R: return
    pontas = []; donos = C.defaultdict(set)
    for r in m.roads:
        for v in r.v: donos[int(v)].add(r.cls)
    for i in {int(v) for r in R for v in r.v}:
        if donos[i] - {'motorway', 'service', 'track', 'unknown'}: pontas.append(m.allp[i])
    num = np.zeros((m.NZ, m.NX)); den = np.zeros((m.NZ, m.NX)); perto = np.full((m.NZ, m.NX), 1e9); dono = np.zeros((m.NZ, m.NX)); lo = np.full((m.NZ, m.NX), 1e9); hi = np.full((m.NZ, m.NX), -1e9); teto = np.full((m.NZ, m.NX), 1e9)
    for r in R:
        s = np.arange(0, r.L + .25, .5); s = s[s <= r.L]; x, z = _em(r, s); y = np.interp(s, r.t, r.h); tx, tz, dy = (np.gradient(q, s) for q in (x, z, y)); l = np.hypot(tx, tz) + 1e-9; tx, tz, dy = tx / l, tz / l, dy / l; hw = r.w / 2
        if np.abs(np.r_[x, z]).min() > HF: continue
        # vaos de tabuleiro, tal como build_map.py os desenha: do vertice antes ao vertice depois, mais 1,5 m
        n = len(r.t); so = np.zeros(len(s), bool); i = 0
        while i < n:
            if not r.deck[i]: i += 1; continue
            j = i
            while j + 1 < n and r.deck[j + 1]: j += 1
            a, b = r.t[max(i - 1, 0)], r.t[min(j + 1, n - 1)]; ini, fim = (0. if i == 0 else a), (r.L if j == n - 1 else b); so |= (s >= ini + (0 if i == 0 else 2.6)) & (s <= fim - (0 if j == n - 1 else 2.6)); i = j + 1      # a terra so desce longe da ponta, senao o carro sentia a cova
        kd = cKDTree(np.c_[x, z]); i0, i1 = (int(np.clip((q - m.Z0) / G, 0, m.NZ - 1)) for q in (z.min() - 14, z.max() + 14)); j0, j1 = (int(np.clip((q - m.X0) / G, 0, m.NX - 1)) for q in (x.min() - 14, x.max() + 14))
        if i1 <= i0 or j1 <= j0: continue
        I, J = np.mgrid[i0:i1 + 1, j0:j1 + 1]; I, J = I.ravel(), J.ravel(); P = np.c_[J * G + m.X0, I * G + m.Z0]; d, k = kd.query(P, distance_upper_bound=hw + BORDA + 1); q = np.isfinite(d); I, J, P, d, k = I[q], J[q], P[q], d[q], k[q]
        e = P - np.c_[x[k], z[k]]; ao = e[:, 0] * tx[k] + e[:, 1] * tz[k]; la = np.abs(e[:, 0] * tz[k] - e[:, 1] * tx[k]); q = (np.abs(ao) < 3) & (la < hw + BORDA); I, J, k, ao, la = I[q], J[q], k[q], ao[q], la[q]
        yy = y[k] + dy[k] * ao; t = so[k]
        np.minimum.at(teto, (I[t], J[t]), yy[t] - .6)
        q = ~t; I, J, k, la, yy = I[q], J[q], k[q], la[q], yy[q]; w = np.maximum((1 - la / (hw + BORDA + .3)), .01) ** 2 * np.clip(np.minimum(s[k], r.L - s[k]) / 10, .05, 1)
        num[I, J] += w * yy; den[I, J] += w; lo[I, J] = np.minimum(lo[I, J], yy); hi[I, J] = np.maximum(hi[I, J], yy); b = la - hw; q = b < perto[I, J]; perto[I[q], J[q]] = b[q]; dono[I[q], J[q]] = yy[q]
    tem = den > 0; alvo = np.where(tem, num / np.maximum(den, 1e-12), 0); alvo = np.where(hi - lo > .8, dono, alvo)      # a alturas muito diferentes nao se mistura: fica a da faixa mais proxima
    # as outras ruas ficam como estavam, tirando as que se ligam a um acesso: ha ruas encostadas a trincheira, varios metros acima, e outras que passam por baixo
    vizinhas = shapely.union_all([l.buffer(r.w / 2 + 1.5, quad_segs=2) for r in m.roads if r.cls != 'motorway' and not any('motorway' in donos[int(v)] for v in r.v) for l in r.gp if l.length > 0]); viz = m.na_grelha(vizinhas); fora = m.ndimage.distance_transform_edt(~viz) * G
    tem &= ~(viz & (np.abs(alvo - H) > .3) & ((perto > 0) | (np.abs(alvo - H) > 2))); delta = np.where(tem, alvo - H, 0)
    if pontas:       # nas rotundas e ruas onde os acessos acabam, manda o cruzamento
        q = np.nonzero(tem); d = cKDTree(np.array(pontas)).query(np.c_[q[1] * G + m.X0, q[0] * G + m.Z0])[0]; a = np.clip((d - 5) / 14, 0, 1); delta[q] *= a * a * (3 - 2 * a)
    nd = m.ndimage; dist, ii = nd.distance_transform_edt(~tem, return_indices=True); dist *= G; u = np.clip(1 - dist / TALUDE, 0, 1); u = u * u * (3 - 2 * u)
    sob = teto < 1e8; dt = nd.distance_transform_edt(~sob) * G; u *= np.where(tem, 1, np.clip(fora / 5, 0, 1) * np.clip(dt / 4, 0, 1)); dH = delta[tuple(ii)] * u; H += dH; q = sob & ~tem; H[q] = np.minimum(H[q], teto[q])
    ab = np.abs(delta[tem]); m.STATS['autoestradas_terreno_max_m'] = round(float(ab.max()), 2); m.log('autoestradas: terreno acertado em %d pontos, media %.3f m, p99 %.2f m, maximo %.2f m' % (tem.sum(), ab.mean(), np.percentile(ab, 99), ab.max()))
