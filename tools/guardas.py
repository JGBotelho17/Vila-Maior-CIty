"""Autoestradas A32 e A41: divisoria de betao entre os dois sentidos, guardas laterais nos dois lados e nos ramos, borda das pontes (lancil ou passeio, guarda metalica e grade azul) e placas das saidas. Chamado por build_map.py depois das portagens e dos sitios.
Real, lido no local: numeros das saidas, destinos, cores e ordem das placas; dois muros de betao com terra ao meio, um so nos viadutos com laminas azuis em cima, e guarda metalica onde as faixas se afastam. Estimado: distancias e tamanhos das placas.
Nenhuma guarda pode cair no alcatrao: cada ponto e medido contra todo o piso (RALL) e a guarda abre onde uma faixa entra ou sai. Teste: tools/confere_cortes.py."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point
import autoestradas
from ruas import Ref, caixa, face, rail

PASSO, FOLGA = 2., .5            # metros entre pontos; distancia minima da guarda a qualquer alcatrao que nao seja o seu
JUNTAS = 7.                      # ate esta distancia entre as duas faixas ha um so separador de cimento; mais do que isso, uma guarda em cada lado
FEITAS = []                      # linhas de tudo o que foi posto, para o teste

def _via(m, r):
    """Pontos de 2 em 2 m, sentido, lado direito e se vai em cima de um tabuleiro."""
    s = np.arange(0, r.L + .01, PASSO); p = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]; t, n = m.frame(p); dk = np.zeros(len(s), bool)
    for a, b in getattr(r, 'vaos', []): dk |= (s > a - .6) & (s < b + .6)
    return s, p, t, n, dk
def _troca(ok, minimo):
    """Seguidas de pontos bons com pelo menos 'minimo' pontos."""
    i = 0; o = []
    while i < len(ok):
        if not ok[i]: i += 1; continue
        j = i
        while j + 1 < len(ok) and ok[j + 1]: j += 1
        if j - i + 1 >= minimo: o.append((i, j))
        i = j + 1
    return o
AZUL = (.07, .16, .52)
LANCIL = {True: .22, False: .13}      # altura da borda dos tabuleiros: lancil nas autoestradas, passeio nas ruas
def borda(m, B, r, xz, o, la, ab, y, s, i, j):
    """Um pedaco da borda de uma ponte, do ponto i ao j; 'o' aponta para fora. Autoestrada: lancil, guarda metalica e, atras, grade azul. Rua: passeio com a grade azul do lado de fora."""
    ae = r.cls == 'motorway'; h = LANCIL[ae]; q = lambda k, d, v: (xz[k][0] + o[k][0] * (la[k] + d), y[k] + v, xz[k][1] + o[k][1] * (la[k] + d)); d0 = .45 if ae else .04; n = (o[i][0], 0, o[i][1]); dn = (-n[0], 0, -n[2]); L = s[j] - s[i]
    cor = (.60, .59, .56) if ae else (.62, .61, .58); face(B['muro_reboco'], (q(i, d0, 0), q(j, d0, 0), q(j, d0, h), q(i, d0, h)), dn, (*cor, .1)); face(B['muro_reboco'], (q(i, d0, h), q(j, d0, h), q(j, ab, h), q(i, ab, h)), (0, 1, 0), (*(cor if ae else (.70, .68, .63)), .1))
    if ae:
        P = ((.42, .0), (.50, .05), (.58, .0), (.66, .05), (.74, .0))
        for (h0, o0), (h1, o1) in zip(P, P[1:]): face(B['rail'], (q(i, .95 - o0, h0), q(j, .95 - o0, h0), q(j, .95 - o1, h1), q(i, .95 - o1, h1)), (dn[0], (o0 - o1) * 8, dn[2]), (.50, .51, .52, .8))
        a = np.array(q(i, 1.01, 0))[[0, 2]]; e = Ref(a, a + np.array([o[i][1], -o[i][0]]), y[i]); caixa(B['detalhe'], e, -.04, .04, h, .72, -.05, .05, (.45, .46, .47), .6, 'fted')
    g = ab - .1; t0 = h + 1.0      # grade: corrimao em volume, que se ve ao longe; as tres barras e os postes sao desenhados por grade.gdshader
    for u, v in ((g - .05, dn), (g + .05, n)): face(B['rail'], (q(i, u, t0), q(j, u, t0), q(j, u, t0 + .1), q(i, u, t0 + .1)), v, (*AZUL, .1))
    face(B['rail'], (q(i, g - .05, t0 + .1), q(j, g - .05, t0 + .1), q(j, g + .05, t0 + .1), q(i, g + .05, t0 + .1)), (0, 1, 0), (*AZUL, .1)); face(B['gradil'], (q(i, g, h), q(j, g, h), q(j, g, t0), q(i, g, t0)), dn, (*AZUL, .85), ((s[i], 0), (s[j], 0), (s[j], 1), (s[i], 1)))
def _separador(m, c, y, dois, postes):
    """Muro de cimento New Jersey ao longo da linha c, com o perfil dos dois lados ('dois') ou so do lado da estrada, e as laminas azuis por cima onde passa nos viadutos."""
    t, n = m.frame(c); P = ((.30, -.9), (.30, .08), (.17, .33), (.08, .85)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    for i in range(len(c) - 1):
        B = m.chunks[m.cid(*((c[i] + c[i + 1]) / 2))]['betao']; q = lambda k, o, h, g: (c[k][0] + n[k][0] * o * g, y[k] + h, c[k][1] + n[k][1] * o * g)
        for g in (1, -1):       # +1: lado da estrada a que pertence
            Q = P if g > 0 or dois[i] else (P[0], P[-1])
            for (o0, h0), (o1, h1) in zip(Q, Q[1:]): face(B, (q(i, o0, h0, g), q(i + 1, o0, h0, g), q(i + 1, o1, h1, g), q(i, o1, h1, g)), (n[i][0] * g, (o0 - o1) / max(h1 - h0, .01), n[i][1] * g), (1, 1, 1, 1), ((s[i], h0), (s[i + 1], h0), (s[i + 1], h1), (s[i], h1)))
        face(B, (q(i, .08, .85, 1), q(i + 1, .08, .85, 1), q(i + 1, .08, .85, -1), q(i, .08, .85, -1)), (0, 1, 0), (1, 1, 1, 1), ((s[i], 0), (s[i + 1], 0), (s[i + 1], .16), (s[i], .16)))
    for k, d in ((0, c[0] - c[1]), (-1, c[-1] - c[-2])):       # topos
        q = lambda o, h: (c[k][0] + n[k][0] * o, y[k] + h, c[k][1] + n[k][1] * o); face(m.chunks[m.cid(*c[k])]['betao'], (q(.30, -.9), q(.08, .85), q(-.08, .85), q(-.30, -.9)), (d[0], 0, d[1]), (1, 1, 1, 1))
    for u in np.arange(1, s[-1], 2.):
        if np.interp(u, s, postes) < .5: continue
        p = np.array([np.interp(u, s, c[:, 0]), np.interp(u, s, c[:, 1])]); k = min(int(np.searchsorted(s, u)), len(c) - 1); r = Ref(p - n[k] * .14, p + n[k] * .14, float(np.interp(u, s, y)) + .85); caixa(m.chunks[m.cid(*p)]['detalhe'], r, 0, .28, 0, .58, -.05, .05, AZUL, .1, 'ftced')
    FEITAS.append(('separador', c)); return float(s[-1])

def _emenda(m, G, perto=7.):
    """Une as pontas de guardas de duas estradas seguidas (ou de um ramo e da faixa de onde sai): sem isto cada uma acabava enterrada, com um buraco entre as duas."""
    P = [(k, f, g[0][-f], g[0][-f] - g[0][1 if not f else -2], g[1][-f]) for k, g in enumerate(G) for f in (0, 1)]; C = []
    for a in range(len(P)):
        for b in range(a + 1, len(P)):
            (ka, fa, pa, da, na), (kb, fb, pb, db, nb) = P[a], P[b]; v = pb - pa; d = math.hypot(*v)
            if ka == kb or d > perto: continue
            da, db = da / math.hypot(*da), db / math.hypot(*db); u = v / d if d > .05 else da
            if da @ db < -.8 and na @ nb > .8 and (d < .6 or da @ u > .8 and -(db @ u) > .8): C.append((d, a, b))
    usadas = set()
    for d, a, b in sorted(C):
        if a in usadas or b in usadas: continue
        (ka, fa, pa, *_), (kb, fb, pb, *_) = P[a], P[b]; meio = (pa + pb) / 2
        if any(LineString([G[k][0][-f], meio]).distance(m.RALL) < .15 for k, f in ((ka, fa), (kb, fb))): continue
        usadas |= {a, b}
        for k, f in ((ka, fa), (kb, fb)): G[k][0][-f] = meio; G[k][2][f] = False
    return len(usadas) // 2
def faz(m):
    FEITAS.clear(); R = []
    for r in m.roads:
        if r.cls != 'motorway' or r.L < 6: continue
        s, p, t, n, dk = _via(m, r)
        if len(p) > 2: R.append(dict(r=r, s=s, p=p, t=t, n=n, dk=dk))
    if not R: return {}
    P = [q for q in R if not q['r'].link and hasattr(q['r'], 'meio')]; sep = met = 0.; dentro = lambda c: m.cabem(c, 6)
    piso = lambda c: m.RALL_D.distancias(shapely.points(c)); tab = lambda c: shapely.distance(m.DECKS, shapely.points(c))
    def limpo(c, ok, d):
        """Tira os pontos cujo troco ate ao seguinte passa a menos de d metros do alcatrao, mesmo que os pontos estejam bem."""
        mau = shapely.distance(shapely.linestrings(np.stack([c[:-1], c[1:]], 1)), m.RALL) < d; ok = ok.copy(); ok[:-1] &= ~mau; ok[1:] &= ~mau; return ok
    for q in P:
        r = q['r']; q['vao'] = np.interp(q['s'], r.t, r.meio); q['junto'] = q['vao'] <= JUNTAS; q['via'] = (q['dk'] | (np.interp(q['s'], r.t, r.ovia.astype(float)) > .01)) & q['junto']
    V = shapely.multipoints(np.concatenate([q['p'][q['via']] for q in P])); shapely.prepare(V)
    for q in P:       # um muro de cada lado da terra do meio; nos viadutos encostam os dois ao centro e fica um so
        r = q['r']; e, _ = autoestradas.lados(r, q['s']); k = np.clip(1 - (shapely.distance(V, shapely.points(q['p'])) - 24) / 60, 0, 1) if not V.is_empty else np.zeros(len(e)); k = k * k * (3 - 2 * k); c = q['p'] - q['n'] * (e + .35 + k * (np.minimum(q['vao'], JUNTAS) / 2 - .35))[:, None]
        dono = q['t'] @ np.array([.42, -.91]) > 0; ok = q['junto'] & dentro(c) & (piso(c) > .12) & (dono | (k < .8)); alt = np.interp(q['s'], r.t, r.h)      # o muro segue a altura do piso e nao as covas da terra do meio
        for i, j in _troca(limpo(c, ok, .11), 4):
            for a in range(i, j, 40):
                b = min(a + 40, j); x = np.unique(np.r_[np.arange(a, b, 2), b])
                if len(x) > 1: sep += _separador(m, c[x], alt[x], dono[x] & (k[x] > .3), (dono & (k > .3))[x].astype(float))
    altos = [(LineString(o.xz[max(i - 1, 0):i + 2]).buffer(o.w / 2 + 2), o, float(o.h[i])) for o in m.roads for i in np.nonzero(o.deck)[0] if len(o.xz) > 1]; arv = shapely.STRtree([a[0] for a in altos])
    def livre(c, r, alt):
        """Sem tabuleiros por perto, a nao ser o do proprio e os que passam bem por cima."""
        ok = tab(c) > .35
        for i in np.nonzero(~ok)[0]: ok[i] = all(altos[k][1] is r or altos[k][2] - alt[i] > 3.5 for k in arv.query(Point(c[i]), predicate='intersects'))
        return ok
    G = []
    for q in R:
        r = q['r']; L = autoestradas.lados(r, q['s']); alt = np.interp(q['s'], r.t, r.h)
        for sg in (1, -1):
            if sg < 0 and not r.link and 'junto' in q and q['junto'].all(): continue
            e = q['p'] + q['n'] * sg * (L[sg > 0] + .95)[:, None]; ok = ~q['dk'] & dentro(e) & (piso(e) > FOLGA) & livre(e, r, alt)
            if sg < 0 and 'junto' in q: ok &= ~q['junto']
            ok = limpo(e, ok, .15)
            for i, j in _troca(ok, 4):
                pi, pj = not (i and q['dk'][i - 1]), not (j + 1 < len(ok) and q['dk'][j + 1])       # onde encosta a uma ponte a guarda continua, sem se enterrar
                G.append([e[i:j + 1].copy(), q['n'][i:j + 1] * -sg, [pi, pj]])
    _emenda(m, G)
    for e, n, (pi, pj) in G:
        for a in range(0, len(e) - 1, 40):
            b = min(a + 40, len(e) - 1); rail(m, e[a:b + 1], n[a:b + 1], a == 0 and pi, b == len(e) - 1 and pj); FEITAS.append(('guarda', e[a:b + 1])); met += (b - a) * PASSO
    maus = [(t, c) for t, c in FEITAS if LineString(c).distance(m.RALL) < .1 or piso(c).min() < .1]; mal = len(maus)      # tem de dar zero
    for t, c in maus: print('guarda no alcatrao:', t, c[0].round(1), c[-1].round(1))
    return dict(separador_central_m=round(sep), guardas_autoestrada_m=round(met), guardas_em_cima_do_alcatrao=mal, **_placas(m))

# ---------------------------------------------------------------- placas das saidas
AZ, BR, OB = 'azul', 'branca', 'obras'
A32S, A32N, A41S = ['A32', 'Ol. Azeméis', 'Feira'], ['A32', 'Gaia', 'A41 CREP'], ['A41 CREP', 'Espinho', '(A1) Lisboa']; N222, N326 = ['N222', 'C. de Paiva', 'Canedo', 'Vila Maior'], ['N326', 'Gião', 'Louredo']
# faixa que acaba na saida, ramo que sai, numero, cor e linhas da saida, em frente (None: o resto da estrada saiu do mapa), distancia do pre-aviso
SAIDAS = [('222e7f18', '664f3033', '5', BR, N222, A32S, 1000), ('cd0b5780', '904733ab', '5', BR, N222, A32N, 1000), ('c2dec5d1', '60b8d8cc', '4', BR, N326, None, 1000),
          ('d30993bd', '482de5b1', '6', AZ, A41S, None, 1000), ('c0f4877c', '536b3eaa', '17', AZ, A32S, None, 500), ('3a926bd5', 'f1131c8f', '18', BR, ['Sandim'], None, 500)]
CORTADA = {'c2dec5d1': 'A32', 'd30993bd': 'A32', 'c0f4877c': 'A41', '3a926bd5': 'A41'}

def _tamanho(l, n, letra=.40): w = max(len(x) for x in l) * letra * .66 + .7; return round(max(w, len(l[0]) * letra * .66 + (1.9 if n else .7), 2.2), 2), round(len(l) * letra * 1.55 + .75, 2)
def _atras(m, r, falta):
    """Ponto a 'falta' metros antes do fim da faixa, seguindo para tras pelas faixas que la chegam."""
    s = r.L - falta
    for _ in range(6):
        if s >= 0: return r, s
        a = [q for q in m.roads if q.cls == 'motorway' and q is not r and q.v[-1] == r.v[0]]
        if not a: return None
        r = min(a, key=lambda q: q.link); s += r.L
    return None
def _chao(m, r, s, q): return float(np.interp(s, r.t, r.h)) if np.interp(s, r.t, r.deck.astype(float)) > .01 else float(m.bil(m.H, *q))
def _placas(m):
    V = {r.id[:8]: r for r in m.roads if r.cls == 'motorway'}; n = 0
    def poe(t, q, y, ang, **k): m.props.append(dict(t=t, x=round(float(q[0]), 2), y=round(float(y), 2), z=round(float(q[1]), 2), r=round(ang, 3), **k))
    for via, ramo, num, cor, linhas, frente, longe in SAIDAS:
        if via not in V or ramo not in V: continue
        r = V[via]; w, h = _tamanho(linhas, num); feito = 0
        for falta in (longe, 230):
            a = _atras(m, r, falta + (0 if falta > 300 else 0))
            if a is None: continue
            q, s = a
            for _ in range(40):       # nunca em cima de uma ponte
                if np.interp(s, q.t, q.deck.astype(float)) < .01: break
                s = max(s - 5, 4)
            p, t = m.at(q, s), m.tang(q, s); d = np.array([-t[1], t[0]]); ang = math.atan2(-t[0], -t[1])
            if falta > 300:       # pre-aviso: um painel na berma, com a distancia
                L = [*linhas, f'{longe} m']; w_, h_ = _tamanho(L, num, .34); c = p + d * (float(autoestradas.lados(q, s)[1]) + 1.7 + w_ / 2)
                if m.RALL.distance(LineString([c - d * w_ / 2, c + d * w_ / 2])) > .8: poe('painel', c, _chao(m, q, s, c), ang, w=w_, h=h_, alto=1.9, cor=cor, l=L, n=num, seta='', letra=.34); n += 1
                continue
            le, ld = (float(v) for v in autoestradas.lados(q, s)); e, f = p - d * (le + (1.9 if hasattr(q, 'nf') else .9)), p + d * (ld + 1.7); W = math.dist(e, f); y = _chao(m, q, s, p); meio = (e + f) / 2; poe('portico', meio, min(_chao(m, q, s, e), _chao(m, q, s, f), y), ang, w=round(W, 2), alto=7.2); n += 1      # portico por cima das faixas
            x = -W / 2 + 1. + w / 2; c = meio - d * x; poe('painel', c - t * .28, y, ang, w=w, h=h, alto=5.7, cor=cor, l=linhas, n=num, seta='saida', letra=.40)
            L, k = (frente, AZ) if frente else ([CORTADA[via], 'CORTADA', f'SAÍDA {num}'], OB); w2, h2 = _tamanho(L, ''); w2 = min(max(w2, 4.2), W - w - 1.6); c = meio - d * (x + w / 2 + .35 + w2 / 2); poe('painel', c - t * .28, y, ang, w=round(w2, 2), h=h2, alto=5.7, cor=k, l=L, n='', seta='frente' if frente else '', letra=.40)
        b = V[ramo]       # a seguir ao bico: numero, destino e seta
        for s in np.arange(20, min(b.L - 5, 160), 3.):
            p, t = m.at(b, s), m.tang(b, s); d = np.array([-t[1], t[0]]); L = linhas[-2:] if len(linhas) > 1 else linhas; w_, h_ = _tamanho(L, num, .30); w_ += .5; c = p - d * (b.w / 2 + 1.2 + w_ / 2)
            if np.interp(s, b.t, b.deck.astype(float)) > .01: continue
            if m.RALL.distance(LineString([c - d * w_ / 2, c + d * w_ / 2])) > .6: poe('painel', c, float(m.bil(m.H, *c)), math.atan2(-t[0], -t[1]), w=round(w_, 2), h=h_, alto=1.3, cor=cor, l=L, n=num, seta='direita', letra=.30); n += 1; break
    return dict(placas_de_autoestrada=n)
