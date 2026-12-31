"""Estradas que saem do mapa: trocos das autoestradas para la dos nos de Sandim e de Giao/Louredo, estradas soltas e pontas que passavam do limite. Chamado por build_map.py.
Pedido e aprovado pelo dono do projeto sobre uma imagem do mapa. Os cortes seguem os riscos dele; os trocos sem uso dentro dos nos passam a terreno.
aplica(): depois de resolvidas as alturas da rede inteira, para as ruas que ficam nao mudarem de altura. Tira as ruas de FORA, corta o que passa do limite e larga os grupos sem ligacao ao resto da rede. As de FECHADAS ficam so ate certo ponto, com piso mas fora de estradas.json
(GPS, transito, corridas e missoes leem so esse ficheiro). remates(): barreira em cada ponta. Teste: tools/confere_cortes.py."""
import copy, math, collections as C
import numpy as np, shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point

FORA = '''e1d4c92a f9d9da09 5365a085 5e36945c 6780ffee 61757a21 2cffb00d a0c73168 5aa834fe 4b9fc87d df728dad bc455fba 53efa5b4 075b3b3c c4811bbe d73cc586 71ead911 e52f04dc 5aa3221a 62dcef0c 5a2baf12 9cd5982b 5e4e5595 d6ae1fae
c87224e8 55f35cee ddabf65c 295164a4 3be69fa8 a64c2c07 7d9daf90'''.split()
FECHADAS, POR_CIMA, SOBRA = ('61757a21', 'a0c73168'), '3bca7845', 40.      # A32 a sul de Giao: fica ate 40 m para la do viaduto do acesso, fechada, para ele nao passar por cima de nada
MARGEM = 7.                    # as ruas acabam a esta distancia do limite do mapa
SOLTAS_QUE_FICAM = [(419, -396), (302, -1913)]      # rua pedonal e ponte de um trilho: nunca levaram a lado nenhum de carro, mas veem-se bem e nao tem corte
ATE = {'52e2d0ae': (40, True), '7075d4ca': (25, True), '8dbbd4fa': (24.5, False)}      # ruas que saem da ligacao Cavadinhas-Mosteiro, em Sandim: ficam so os primeiros metros, com barreira no fim (metros, fechada). Rua do Mosteiro para poente, Vereda de Mourilhe e Rua de Sao Bras, que acaba onde ja acabava
PONTAS = []                    # (ponto, sentido para fora, largura, tipo): 'fim' na borda, 'no' junto a uma autoestrada, 'obras' num troco fechado

TIRADAS = []                   # as ruas inteiras que sairam ou foram cortadas, ver sombra()

def sombra(folga):
    """Chao das ruas tiradas. Nenhuma casa nova pode aparecer ai: alem de nao existir, mudava o lugar das outras na lista, e com ele o aspeto das casas e dos muros do mapa inteiro."""
    return shapely.union_all([r.g.buffer(r.w / 2 + folga, quad_segs=5) for r in TIRADAS])
def junta(p): return any(t == 'no' and math.dist(q, p) < .5 for q, _, _, t in PONTAS)
def ativo(m): return bool(m.CFG.get('cortes'))
def _pedaco(r, a, b):
    """Os vertices a..b de uma rua, como rua nova."""
    q = copy.copy(r); s = r.t[a]; q.t = r.t[a:b + 1] - s; q.xz = r.xz[a:b + 1].copy(); q.L = float(q.t[-1]); f = [x * r.L for x in r.fix]
    q.fix = {round((x - s) / q.L, 6) for x in f if s - .01 <= x <= r.t[b] + .01} | {0., 1.}
    for k in ('br', 'tn', 'lv', 'v', 'h', 'deck'): setattr(q, k, getattr(r, k)[a:b + 1].copy())
    q.g = LineString(q.xz); return q
def _para_fora(r, i): d = r.xz[i] - r.xz[1 if i == 0 else -2]; return d / max(float(np.hypot(*d)), 1e-6)

def aplica(m, roads):
    PONTAS.clear(); TIRADAS.clear(); inteiras = list(roads); antes = sum(r.g.intersection(m.AREA).length for r in roads); fora = [r for r in roads if r.id[:8] in FORA]; falta = set(FORA) - {r.id[:8] for r in fora}
    if falta and m.HALF >= 3584: raise ValueError('cortes: trocos que ja nao existem na fonte: %s' % sorted(falta))      # num mapa de ensaio mais pequeno e normal faltarem
    fica = [r for r in roads if not any(r is q for q in fora)]; via = next((r for r in fica if r.id[:8] == POR_CIMA), None)
    nos = cKDTree(np.concatenate([[r.xz[int(np.argmin(np.abs(r.t - f * r.L)))] for f in sorted(r.fix)] for r in fica]))
    for r in fora:
        c = r.g.intersection(via.g) if via is not None and r.id[:8] in FECHADAS else None
        presas = [i for i in (0, -1) if nos.query(r.xz[i])[0] < .3]
        if c is not None and not c.is_empty and presas:
            u = r.g.project(c.centroid) * r.L / r.g.length; k = int(np.searchsorted(r.t, u + SOBRA)) if presas[0] == 0 else int(np.searchsorted(r.t, u - SOBRA))
            q = _pedaco(r, 0, min(k, len(r.t) - 1)) if presas[0] == 0 else _pedaco(r, max(k, 0), len(r.t) - 1); q.fechada = True; q.limite = 0; fica.append(q)
            j = 0 if presas[0] == 0 else -1; PONTAS.append((q.xz[j].copy(), -_para_fora(q, j), q.w, 'obras')); PONTAS.append((q.xz[-1 - j if j == 0 else 0].copy(), _para_fora(q, -1 if j == 0 else 0), q.w, 'fim')); continue
        for i in presas:
            p = r.xz[i]; mais = [q for q in fica if min(math.dist(q.xz[0], p), math.dist(q.xz[-1], p)) < .3 or q.g.distance(Point(p)) < .1]
            if mais: PONTAS.append((p.copy(), -_para_fora(r, i), r.w, 'no'))
    o = []; bordas = []
    for r in fica:
        d = m.cabem(r.xz, MARGEM)
        if r.id[:8] in ATE:
            a, fechada = ATE[r.id[:8]]; k = int(np.searchsorted(r.t, a, 'right')) - 1
            if 2 <= k < len(d) - 1 and d[:k + 1].all():
                q = _pedaco(r, 0, k); o.append(q); bordas.append((q, -1))
                if fechada: q.fechada = True; q.limite = 0
                continue
        if d.all(): o.append(r); continue
        i = 0
        while i < len(d):
            if not d[i]: i += 1; continue
            j = i
            while j + 1 < len(d) and d[j + 1]: j += 1
            if j - i >= 2:
                q = _pedaco(r, i, j); o.append(q)
                if hasattr(r, 'fechada'): q.fechada = True
                if i > 0: bordas.append((q, 0))
                if j < len(d) - 1: bordas.append((q, -1))
            i = j + 1
    # grupos sem ligacao: conta-se pelos pontos de ligacao, que duas ruas ligadas tem no mesmo sitio
    P = []; dono = []
    for k, r in enumerate(o):
        for f in sorted(r.fix | {0., 1.}): P.append(r.xz[int(np.argmin(np.abs(r.t - f * r.L)))]); dono.append(k)
    pai = list(range(len(o)))
    def raiz(a):
        while pai[a] != a: pai[a] = pai[pai[a]]; a = pai[a]
        return a
    for a, b in cKDTree(np.array(P)).query_pairs(.3): pai[raiz(dono[a])] = raiz(dono[b])
    comp = C.defaultdict(list)
    for k in range(len(o)): comp[raiz(k)].append(o[k])
    grupos = sorted(comp.values(), key=lambda g: -sum(r.L for r in g)); sai = set()
    for g in grupos[1:]:
        if any(r.g.distance(Point(p)) < 40 for r in g for p in SOLTAS_QUE_FICAM): continue
        sai |= {id(r) for r in g}
    roads[:] = [r for r in o if id(r) not in sai]
    ficaram = {id(r) for r in roads}; TIRADAS.extend(r for r in inteiras if id(r) not in ficaram); G = shapely.STRtree([r.g for r in roads]); n = 0; SO = shapely.union_all([r.g for r in TIRADAS]).difference(shapely.union_all([r.g for r in roads]).buffer(.5))
    for r in roads:       # viaduto que so passava por cima de uma rua que saiu: fica em aterro
        k = 0
        while k < len(r.deck):
            if not r.deck[k]: k += 1; continue
            j = k
            while j + 1 < len(r.deck) and r.deck[j + 1]: j += 1
            if j > k:
                l = LineString(r.xz[k:j + 1])
                if l.crosses(SO) and not any(roads[i] is not r and l.crosses(roads[i].g) for i in G.query(l)): r.deck[k:j + 1] = False; n += 1; m.log('viaduto que passa a aterro', r.name, r.xz[k].round(), round(float(r.t[j] - r.t[k])))
            k = j + 1
    m.STATS['viadutos_que_passam_a_aterro'] = n
    for q, i in bordas:
        if id(q) not in sai: PONTAS.append((q.xz[i].copy(), _para_fora(q, i), q.w, 'fim'))
    m.STATS['estradas_tiradas_km'] = round((antes - sum(r.g.length for r in roads)) / 1000, 1); m.STATS['pontas_rematadas'] = C.Counter(p[3] for p in PONTAS); m.STATS['grupos_soltos_tirados'] = sum(1 for g in grupos[1:] if id(g[0]) in sai)
    m.log('cortes', m.STATS['estradas_tiradas_km'], 'km', dict(m.STATS['pontas_rematadas']), 'grupos soltos', m.STATS['grupos_soltos_tirados'])

def remates(m):
    """Uma barreira de cimento de lado a lado, com baias de riscas e sinal de transito proibido (ou de obras), logo a seguir ao alcatrao que fica."""
    import ruas
    from ruas import Ref, caixa
    CIM, VM, BR = (.62, .61, .58), (.72, .08, .07), (.92, .92, .90); n = 0
    for p, d, w, tipo in PONTAS:
        t = np.array([-d[1], d[0]]); s = 1. if tipo == 'fim' else 0.      # na borda fica logo a seguir ao fim da faixa; nos nos avanca ate sair do alcatrao que ficou
        if tipo == 'no':
            for s in np.arange(1., 60, 1.):
                if LineString([p + d * s - t * w / 2, p + d * s + t * w / 2]).distance(m.RALL) > .7: break
            else: continue
        if tipo == 'obras':
            for s in np.arange(1., 80, 1.):
                k = [r for r in m.roads if not hasattr(r, 'fechada') and r.g.distance(LineString([p + d * s - t * w / 2, p + d * s + t * w / 2])) < r.w / 2 + .5]
                if not k: break
        c = p + d * s; meia = w / 2 + (.9 if tipo == 'fim' else .3); u = np.arange(-meia, meia - .2, 2.); D = None
        if not m.cabe(c, 3): continue
        for k in u:       # blocos de 2 m, cada um assente no chao que tem por baixo
            L = min(1.94, meia - k); a, b = c + t * k, c + t * (k + L); y = float(min(m.bil(m.H, *a), m.bil(m.H, *b))); B = m.chunks[m.cid(*((a + b) / 2))]; r = Ref(a, b, y); r = r if r.n @ -d > 0 else Ref(b, a, y)
            caixa(B['muro_reboco'], r, 0, L, -.35, .26, -.3, .3, CIM, 1, 'ftced'); caixa(B['muro_reboco'], r, 0, L, .26, .86, -.13, .13, CIM, 1, 'ftced')
        a, b = c - d * .45 - t * (w * .36), c - d * .45 + t * (w * .36); y = float(max(m.bil(m.H, *a), m.bil(m.H, *b))); D = m.chunks[m.cid(*c)]['mobil']; r = Ref(a, b, y); r = r if r.n @ -d > 0 else Ref(b, a, y); L = r.L; k = max(2, round(L / .45))
        for v in (.62, 1.02):
            for i in range(k): caixa(D, r, L * i / k, L * (i + 1) / k, v, v + .24, -.02, .02, VM if i % 2 == 0 else BR, .2, 'ftcb')
        for x in (.15, L - .25): caixa(D, r, x, x + .1, -.3, 1.3, -.06, -.02, (.45, .46, .47), .4, 'fted')
        ruas.poste_sinal(m, 'proibido', *(c - d * .6 + t * (w / 2 - .5)), math.atan2(-d[0], -d[1]), 1.6, .72); n += 1
    m.STATS['barreiras_no_fim_das_ruas'] = n
