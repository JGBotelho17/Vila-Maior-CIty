"""Rua do Larvao, da Travessa ate ao STOP: postes e cabos, muro em ruina, fachadas cegas, valas remendadas, mata de eucaliptos e palmeiras. Chamado por bairros.py.
Visto no video do dono do projeto (percurso pela Rua do Larvao ate a N222), so como referencia: nenhuma imagem do video entra no jogo. As cores das casas e os muros correntes estao em dados/medidas/vistas_larvao.json.
Estimado: alturas e o sitio exato de cada poste e arvore. As distancias 's' contam-se em metros desde o cruzamento com a Travessa; 'o' e para o lado direito de quem vai para o STOP (negativo: esquerdo)."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
import postes
from ruas import Ref, caixa, face, tubo
from referencias import dentro
INI, FIM = (-1309.7, 278.5), (-938., 330.9); NOMES = ()
BETAO = ((52, 1), (88, 1), (118, -1), (150, 1), (184, 1), (217, 1), (251, 1), (285, 1), (319, 1), (353, 1), (387, 1)); MADEIRA = ((14, 1), (47, 1), (84, -1), (112, -1), (139, -1), (178, -1), (207, -1), (246, -1), (281, -1), (319, -1), (350, -1), (389, -1))       # (s, lado)
VALAS = ((22, 86, 1), (150, 262, 1), (330, 352, -1))       # remendo escuro da vala, encostado a berma
EUCAL = ((262, 392, 7.5, 30, 1, 6.4), (100, 140, 13, 24, -1, 7.5)); VERDE = ((96, 131, 3.8, 9.5, -1), (300, 388, 3.8, 7.5, 1))       # (s0, s1, o0, o1, lado e, na mata, a distancia entre arvores)
PALMAS = ((370, -7.2, 5.4), (376, -7.6, 4.6), (381, -7., 5.), (194, -7.2, 0), (365, -6.6, 0), (373, -6.4, 0), (397, 7.5, 0), (401, 8.4, 0), (398, -8.2, 0))       # (s, o, altura do tronco; 0: iuca baixa)

def feito(m): return dentro(m, LineString([INI, FIM]).buffer(30))
def _rua(roads): return next((r for r in roads if r.name == 'Rua do Larvão' and math.dist(r.xz[0], INI) < 4 and math.dist(r.xz[-1], FIM) < 4), None)
def _p(r, s, o=0.):
    """Ponto a s metros do inicio e o para o lado direito."""
    a, b = (np.array(r.g.interpolate(k).coords[0]) for k in (max(s - .5, 0), min(s + .5, r.g.length))); t = (b - a) / math.dist(a, b); return (a + b) / 2 + np.array([-t[1], t[0]]) * o
def _faixa(r, s0, s1, o0, o1, lado):
    u = np.arange(s0, s1 + .1, 4); return Polygon([_p(r, s, o0 * lado) for s in u] + [_p(r, s, o1 * lado) for s in u[::-1]]).buffer(0)
def estradas(m, roads):
    if not feito(m): return
    for r in roads:
        if r.name == 'Rua do Larvão': r.marca = True      # eixo tracejado e bermas pintadas
    r = _rua(roads)
    if r is None: m.log('rua_larvao: nao encontrei a rua'); return
    r.postes_a_mao = True
def pavimento(m): pass
def passeios(m): return Polygon()
def limpo(): return Polygon()
def edificios(m, bld): pass
def relevo(m): pass
def casa(m, g, qual): pass
def relvados(m):
    r = _rua(m.roads) if feito(m) else None; return [_faixa(r, *q).difference(m.RALL.buffer(.25)).difference(m.BU.buffer(.5)) for q in VERDE] if r else []
def _painel(m, a, b, h0, h1, cor, acab, e=.16, passo=1.6, dente=0., sem=1):
    """Parede solta a frente de uma fachada: topo de h0 a h1 acima do chao, com 'dente' de irregularidade."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = math.dist(a, b); r = Ref(a, b, 0); n = max(1, round(L / passo)); u = np.linspace(0, L, n + 1); g = np.random.default_rng(sem)
    c = a + r.t * u[:, None]; y = m.bil(m.H, c[:, 0], c[:, 1]); t = y + np.linspace(h0, h1, n + 1) + g.uniform(-dente, dente, n + 1); B = m.chunks[m.cid(*((a + b) / 2))]['muro_reboco']; col = (*cor, acab)
    for i in range(n):
        for s in (1, -1): q = [(u[i], y[i] - .5), (u[i + 1], y[i + 1] - .5), (u[i + 1], t[i + 1]), (u[i], t[i])]; face(B, [r.p(k, v, s * e / 2) for k, v in q], r.d3(0, 0, s), col, [(k, v - y[i]) for k, v in q])
        face(B, [r.p(u[i], t[i], -e / 2), r.p(u[i + 1], t[i + 1], -e / 2), r.p(u[i + 1], t[i + 1], e / 2), r.p(u[i], t[i], e / 2)], (0, 1, 0), col, [(u[i], 0), (u[i + 1], 0), (u[i + 1], e), (u[i], e)])
    for k, s in ((0, -1), (n, 1)): face(B, [r.p(u[k], y[k] - .5, -e / 2), r.p(u[k], y[k] - .5, e / 2), r.p(u[k], t[k], e / 2), r.p(u[k], t[k], -e / 2)], r.d3(s, 0, 0), col, [(0, 0), (e, 0), (e, h1), (0, h1)])
def _fachada(m, r, s, o):
    """Lado da casa mais perto do ponto dado que da para a rua."""
    p = Point(_p(r, s, o)); g = min((b[0] for b in m.bld), key=p.distance); c = np.array(shapely.geometry.polygon.orient(g, -1).exterior.coords)[:-1]; L = [(c[i], c[(i + 1) % len(c)]) for i in range(len(c))]
    return min((q for q in L if math.dist(*q) > 2), key=lambda q: r.g.distance(Point((q[0] + q[1]) / 2)))
def exteriores(m, CHAO=None):
    r = _rua(m.roads) if feito(m) else None
    if r is None: return
    D = lambda p: m.chunks[m.cid(*p)]['detalhe']; y = lambda p: float(m.bil(m.H, p[0], p[1])); w = r.w / 2
    # postes seguidos, com os cabos; o par de cada lado da curva fica ligado
    m.props[:] = [a for a in m.props if not (a['t'] == 'candeeiro' and r.g.distance(Point(a['x'], a['z'])) < 7 and 12 < r.g.project(Point(a['x'], a['z'])) < 400)]; lado = lambda s, l: _p(r, s, l * (w + (.62 if not m.SW.buffer(.1).contains(Point(_p(r, s, l * (w + .7)))) else 1.25)))
    postes.linha(m, [lado(*q) for q in BETAO], 'betao', r.g); postes.linha(m, [lado(*q) for q in MADEIRA], 'madeira', r.g)
    # faixas brancas e vermelhas ao pe do poste antes da curva
    q = lado(*BETAO[2]); k = Ref(q - (.17, 0), q + (.17, 0), y(q)); [caixa(D(q), k, 0, .34, a, b, -.17, .17, c, .1, 'fted') for a, b, c in ((0, .45, (.62, .10, .12)), (.45, .9, (.86, .85, .82)))]
    for s0, s1, l in VALAS:
        g = np.random.default_rng(int(s0)); s = float(s0)
        while s < s1: e = min(s + g.uniform(9, 22), s1); m.strip(r, s, e, l * (w - .62), g.uniform(.75, 1.05), col=(.1, .1, .1, 1), dy=.040); s = e
    # muro em ruina e o anexo velho a direita; blocos e o anexo ocre a esquerda. Tapam portas e janelas que a casa sorteada trazia
    for s, o, h0, h1, c, ac, dn, fora in ((7, 7, 4.3, 5., (.52, .47, .38), .6, .22, .46), (19, 6, 3.5, 3.4, (.56, .53, .46), .6, .05, .42), (8, -6, 2.9, 2.9, (.66, .64, .58), .5, 0, .16), (22, -6, 3.0, 3.0, (.80, .68, .44), .1, 0, .16)):
        a, b = _fachada(m, r, s, o); n = _p(r, r.g.project(Point((a + b) / 2))) - (a + b) / 2; n /= np.hypot(*n); _painel(m, a + n * fora, b + n * fora, h0, h1, c, ac, dente=dn, sem=int(s))
    # anexo de tijolo a vista, por fora da curva
    g = min((b[0] for b in m.bld), key=Point(_p(r, 128, -21)).distance)
    if g.area < 60 and r.g.distance(g) < 26: c = np.array(shapely.geometry.polygon.orient(g.buffer(.07, join_style=2), -1).exterior.coords); [_painel(m, a, b, 2.15, 2.15, (.70, .34, .20), .5, .06, sem=5) for a, b in zip(c[:-1], c[1:]) if math.dist(a, b) > .4]
    # poste alto da linha, vermelho e branco, do outro lado do cruzamento
    q = _p(r, r.g.length - .2, 0); t = q - _p(r, r.g.length - 6, 0); t /= np.hypot(*t); u = next((p for p in (q + t * k for k in np.arange(6, 22, .5)) if not m.RALL.buffer(.6).contains(Point(p)) and not m.BB.contains(Point(p))), None)
    if u is not None:
        k = Ref(u - (.3, 0), u + (.3, 0), y(u)); H = 17.
        for a, b, c in ((-.3, 11., (.58, .56, .51)), (11., 12.4, (.62, .12, .12)), (12.4, 14.2, (.84, .83, .80)), (14.2, 15.4, (.62, .12, .12)), (15.4, 16.2, (.84, .83, .80)), (16.2, H, (.62, .12, .12))): f0, f1 = (.30 - .17 * max(v, 0) / H for v in (a, b)); f = (f0 + f1) / 2; caixa(D(u), k, .3 - f, .3 + f, a, b, -f, f, c, .1, 'fcted')
        [caixa(D(u), k, .3 - l, .3 + l, v, v + .1, -.05, .05, (.45, .46, .46), .4) for v, l in ((H - .5, 1.1), (H - 1.7, .8))]
    for s, o, h in PALMAS:
        q = _p(r, s, o)
        if m.BB.contains(Point(q)) or m.RALL.buffer(.5).contains(Point(q)): continue
        if h: tubo(D(q), *q, y(q) - .2, y(q) + h, .13, (.40, .35, .28), 0, 7); m.locais.cica(D(q), *q, y(q) + h - .4, 1.5)
        else: tubo(D(q), *q, y(q) - .1, y(q) + 1.1, .09, (.40, .34, .25), 0, 6); m.locais.cica(D(q), *q, y(q) + .8, .85)
def arvores(m):
    """(x, z, tipo, escala): a mata alta de eucaliptos, com alguns pinheiros, dos dois sitios onde encosta a rua."""
    r = _rua(m.roads) if feito(m) else None
    if r is None: return []
    g = np.random.default_rng(2075); o = []; mau = shapely.union_all([m.RALL.buffer(2.2), m.SW.buffer(.6), m.BU.buffer(4.5)]); shapely.prepare(mau)
    for s0, s1, o0, o1, l, e in EUCAL:
        for s in np.arange(s0, s1, e):
            for k in np.arange(o0, o1, e):
                p = _p(r, s, 0) + (_p(r, s, 1) - _p(r, s, 0)) * l * (k + g.uniform(-1.9, 1.9)) + g.uniform(-1.6, 1.6, 2)
                if mau.contains(Point(p)) or g.random() < .10: continue
                o.append((*map(float, p), 0 if g.random() < .8 else 1, float(g.uniform(.72, 1.12))))
    return o
