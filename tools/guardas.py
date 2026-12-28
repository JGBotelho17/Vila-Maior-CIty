"""Autoestradas A32 e A41: separador central, guardas laterais nos dois lados e nos ramos, e placas das saidas. Chamado por build_map.py depois das portagens e dos sitios.
Real, lido no local: numeros das saidas, destinos, cores e ordem das placas; separador em blocos de cimento onde as duas faixas correm juntas e guarda metalica onde se afastam. Estimado: distancias e tamanhos das placas.
Nenhuma guarda pode cair no alcatrao: cada ponto e medido contra todo o piso (RALL) e a guarda abre onde uma faixa entra ou sai. Teste: tools/confere_cortes.py."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point
from ruas import rail

PASSO, FOLGA = 2., .5            # metros entre pontos; distancia minima da guarda a qualquer alcatrao que nao seja o seu
JUNTAS = 7.                      # ate esta distancia entre as duas faixas ha um so separador de cimento; mais do que isso, uma guarda em cada lado
BETAO = (.60, .59, .56)
FEITAS = []                      # linhas de tudo o que foi posto, para o teste

def _via(m, r):
    """Pontos de 2 em 2 m, sentido, lado direito e se vai em viaduto."""
    s = np.arange(0, r.L + .01, PASSO); p = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]; t, n = m.frame(p); return s, p, t, n, np.interp(s, r.t, r.deck.astype(float)) > .01
def _opostas(R):
    """Para cada faixa principal, a mais perto que anda ao contrario: distancia e ponto."""
    P = [LineString(q['p']) for q in R]; T = shapely.STRtree(P)
    for q in R:
        n = len(q['p']); q['d'] = np.full(n, 1e3); q['o'] = np.zeros((n, 2)); q['wo'] = np.zeros(n); q['vo'] = np.zeros(n, bool)
        for i, p in enumerate(q['p']):
            pt = Point(p)
            for k in T.query(pt.buffer(45)):
                o = R[k]
                if o is q: continue
                z = P[k].project(pt); c = np.array(P[k].interpolate(z).coords[0]); j = min(int(round(z / PASSO)), len(o['p']) - 1)
                if o['t'][j] @ q['t'][i] > -.7 or not 0 < z < P[k].length: continue
                d = math.dist(c, p)
                if d < q['d'][i] and (c - p) @ q['n'][i] < 0: q['d'][i], q['o'][i], q['wo'][i], q['vo'][i] = d, c, o['r'].w, o['dk'][j]      # a outra faixa fica sempre a esquerda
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
def _separador(m, c, piso_):
    """Perfil de cimento New Jersey ao longo da linha c."""
    _, n = m.frame(c); y = np.maximum(m.bil(m.H, c[:, 0], c[:, 1]), piso_); y = np.convolve(np.pad(y, 3, 'edge'), np.ones(7) / 7, 'valid'); P = ((.30, -1.2), (.30, .08), (.17, .33), (.08, .85)); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]
    for i in range(len(c) - 1):
        B = m.chunks[m.cid(*((c[i] + c[i + 1]) / 2))]['betao']; q = lambda k, o, h, g: (c[k][0] + n[k][0] * o * g, y[k] + h, c[k][1] + n[k][1] * o * g)
        for g in (1, -1):
            for (o0, h0), (o1, h1) in zip(P, P[1:]):
                f = [q(i, o0, h0, g), q(i + 1, o0, h0, g), q(i + 1, o1, h1, g), q(i, o1, h1, g)]; u = [(s[i], h0), (s[i + 1], h0), (s[i + 1], h1), (s[i], h1)]; v = np.array([n[i][0] * g, (o0 - o1) / max(h1 - h0, .01), n[i][1] * g])
                if np.cross(np.subtract(f[2], f[0]), np.subtract(f[1], f[0])) @ v < 0: f, u = f[::-1], u[::-1]
                B.quad(*f, v / np.linalg.norm(v), uv=u)
        f = [q(i, .08, .85, 1), q(i + 1, .08, .85, 1), q(i + 1, .08, .85, -1), q(i, .08, .85, -1)]; f = f if np.cross(np.subtract(f[2], f[0]), np.subtract(f[1], f[0]))[1] > 0 else f[::-1]; B.quad(*f, (0, 1, 0), uv=((s[i], 0), (s[i + 1], 0), (s[i + 1], .16), (s[i], .16)))
    for k, d in ((0, c[0] - c[1]), (-1, c[-1] - c[-2])):       # topos
        B = m.chunks[m.cid(*c[k])]['betao']; d = d / np.hypot(*d); a = [(c[k][0] + n[k][0] * o, y[k] + h, c[k][1] + n[k][1] * o) for o, h in ((.30, -1.2), (.08, .85), (-.08, .85), (-.30, -1.2))]; a = a if np.cross(np.subtract(a[2], a[0]), np.subtract(a[1], a[0])) @ np.array([d[0], 0, d[1]]) > 0 else a[::-1]; B.quad(*a, (d[0], 0, d[1]))
    FEITAS.append(('separador', c)); return float(s[-1])

def faz(m):
    FEITAS.clear(); R = []
    for r in m.roads:
        if r.cls != 'motorway' or r.L < 6: continue
        s, p, t, n, dk = _via(m, r)
        if len(p) > 2: R.append(dict(r=r, s=s, p=p, t=t, n=n, dk=dk))
    if not R: return {}
    P = [q for q in R if not q['r'].link]; _opostas(P); sep = met = 0.; dentro = lambda c: np.abs(c).max(1) < m.HALF - 6
    piso = lambda c: m.RALL_D.distancias(shapely.points(c)); tab = lambda c: shapely.distance(m.DECKS, shapely.points(c))
    for q in P:       # separador: so de um dos lados, sempre o mesmo, para nao sair a dobrar
        vao = q['d'] - q['r'].w / 2 - q['wo'] / 2; u = (q['o'] - q['p']) / np.maximum(q['d'], .1)[:, None]; c = q['p'] + u * (q['r'].w / 2 + vao / 2)[:, None]; q['junto'] = (q['d'] < 900) & (vao <= JUNTAS)
        dono = q['t'] @ np.array([.42, -.91]) > 0; ok = q['junto'] & dono & ~(q['dk'] & q['vo']) & dentro(c) & (piso(c) > .32) & (tab(c) > .1)
        alt = np.interp(q['s'], q['r'].t, q['r'].h)      # o separador segue a altura do piso e nao as covas da terra do meio
        for i, j in _troca(ok, 3):
            for a in range(i, j, 40): b = min(a + 40, j); sep += _separador(m, c[a:b + 1], alt[a:b + 1])
    for q in R:
        r = q['r']; obra = hasattr(r, 'fechada')
        for sg in (1, -1):
            if sg < 0 and not r.link and q['junto'].all(): continue
            e = q['p'] + q['n'] * sg * (r.w / 2 + .95); ok = ~q['dk'] & dentro(e) & (piso(e) > FOLGA) & (tab(e) > .35)
            if sg < 0 and not r.link: ok &= ~q['junto']
            for i, j in _troca(ok, 4):
                for a in range(i, j, 40):
                    b = min(a + 40, j)
                    if b - a < 2: continue
                    rail(m, e[a:b + 1], q['n'][a:b + 1] * -sg, a == i, b == j); FEITAS.append(('guarda', e[a:b + 1])); met += (b - a) * PASSO
    mal = sum(1 for _, c in FEITAS if LineString(c).distance(m.RALL) < .1 or piso(c).min() < .1)      # tem de dar zero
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
                L = [*linhas, f'{longe} m']; w_, h_ = _tamanho(L, num, .34); c = p + d * (q.w / 2 + 1.7 + w_ / 2)
                if m.RALL.distance(LineString([c - d * w_ / 2, c + d * w_ / 2])) > .8: poe('painel', c, _chao(m, q, s, c), ang, w=w_, h=h_, alto=1.9, cor=cor, l=L, n=num, seta='', letra=.34); n += 1
                continue
            e, f = p - d * (q.w / 2 + .9), p + d * (q.w / 2 + 1.7); W = math.dist(e, f); y = _chao(m, q, s, p); meio = (e + f) / 2; poe('portico', meio, min(_chao(m, q, s, e), _chao(m, q, s, f), y), ang, w=round(W, 2), alto=7.2); n += 1      # portico por cima das faixas
            x = -W / 2 + 1. + w / 2; c = meio - d * x; poe('painel', c - t * .28, y, ang, w=w, h=h, alto=5.7, cor=cor, l=linhas, n=num, seta='saida', letra=.40)
            L, k = (frente, AZ) if frente else ([CORTADA[via], 'CORTADA', f'SAÍDA {num}'], OB); w2, h2 = _tamanho(L, ''); w2 = min(max(w2, 4.2), W - w - 1.6); c = meio - d * (x + w / 2 + .35 + w2 / 2); poe('painel', c - t * .28, y, ang, w=round(w2, 2), h=h2, alto=5.7, cor=k, l=L, n='', seta='frente' if frente else '', letra=.40)
        b = V[ramo]       # a seguir ao bico: numero, destino e seta
        for s in np.arange(20, min(b.L - 5, 160), 3.):
            p, t = m.at(b, s), m.tang(b, s); d = np.array([-t[1], t[0]]); L = linhas[-2:] if len(linhas) > 1 else linhas; w_, h_ = _tamanho(L, num, .30); w_ += .5; c = p - d * (b.w / 2 + 1.2 + w_ / 2)
            if np.interp(s, b.t, b.deck.astype(float)) > .01: continue
            if m.RALL.distance(LineString([c - d * w_ / 2, c + d * w_ / 2])) > .6: poe('painel', c, float(m.bil(m.H, *c)), math.atan2(-t[0], -t[1]), w=round(w_, 2), h=h_, alto=1.3, cor=cor, l=L, n=num, seta='direita', letra=.30); n += 1; break
    return dict(placas_de_autoestrada=n)
