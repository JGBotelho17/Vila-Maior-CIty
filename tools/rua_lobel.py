"""Rua do Lobel, da Rua da Cruz ate a Rua de Cedofeita, e Rua de Cedofeita: ponte de guardas azuis, taludes, guardas metalicas, setas, mata de eucaliptos e abrigo da paragem. Chamado por bairros.py.
Visto nos videos do dono do projeto (quatro percursos por estas ruas), so como referencia: nenhuma imagem do video entra no jogo. Casas em dados/medidas/vistas_lobel.json; muros em vistas.json.
Estimado: alturas dos taludes e o sitio exato de cada guarda, sinal e arvore. 's' conta-se em metros desde a Rua da Cruz, ao longo das duas ruas; 'o' e para o lado direito desse sentido (negativo: esquerdo)."""
import math
import numpy as np, shapely
from types import SimpleNamespace
from shapely.geometry import Point, Polygon, LineString
from ruas import Ref, caixa, face, rail
from referencias import dentro
from rua_larvao import _p
from rua_fonte_fria import seta
NOMES = (); RUAS = ('Rua do Lobel', 'Rua de Cedofeita')
PONTOS = ((-927, -1343), (-998, -1373), (-1546, -1507), (-1698, -1513), (-1758, -1487), (-1748, -1384), (-1748, -1377), (-1804, -1222), (-1861, -1168), (-1902, -1097), (-1626, -730), (-1456, -605), (-1255, -683), (-1143, -621))       # os cruzamentos por onde passa o percurso
TALUDES = ((698, 800, 1, 3.4), (1418, 1456, -1, 2.3), (1398, 1450, 1, 1.5), (2146, 2246, 1, 2.6), (2322, 2366, 1, 2.2))       # (s0, s1, lado, altura)
GUARDAS = ((98, 140, 1), (250, 286, 1), (250, 292, -1), (332, 366, -1)); SETAS = ((114, 5.4, -1), (130, 5.6, -1)); CONTINUO = ((96, 146), (240, 300))
MATA = ((446, 684, 1, 12.), (452, 684, -1, 12.)); ABRIGO = (1932, -5.6)       # (s0, s1, lado, distancia entre arvores)

def feito(m): return dentro(m, LineString(PONTOS).buffer(20))
def _eixo(m, roads):
    """O percurso inteiro numa so linha, para se medir tudo a partir do mesmo sitio."""
    if not hasattr(m, 'LOBEL'):
        P = []; w = []
        for a, b in zip(PONTOS, PONTOS[1:]):
            r = next((r for r in roads if r.name in RUAS and len(r.xz) > 1 and min(math.dist(r.xz[0], a) + math.dist(r.xz[-1], b), math.dist(r.xz[0], b) + math.dist(r.xz[-1], a)) < 9), None)
            if r is None: m.log('rua_lobel: falta o troco', a, b); m.LOBEL = None; return None
            q = [tuple(map(float, p)) for p in r.xz]; q = q if math.dist(q[0], a) < math.dist(q[-1], a) else q[::-1]; P += q[1:] if P else q; w.append((LineString(P).length, r))
        m.LOBEL = SimpleNamespace(g=LineString(P), trocos=w)
    return m.LOBEL
def _r(e, s): return next((r for f, r in e.trocos if s < f), e.trocos[-1][1])
def estradas(m, roads):
    if not feito(m): return
    for r in roads:
        if r.name == 'Rua de Cedofeita': r.marca = 'eixo'
        elif r.name == 'Rua do Lobel': r.passeio = .95      # a guarda e a azul, feita em exteriores
def pavimento(m): pass
def passeios(m): return Polygon()
def limpo(): return Polygon()
def edificios(m, bld): pass
def relevo(m):
    """Cortes da estrada: a terra sobe logo a seguir a berma, fica alta e volta ao natural uns metros atras. Nao mexe junto a outras ruas; os trocos foram escolhidos longe das casas."""
    e = _eixo(m, m.roads) if feito(m) else None
    if e is not None: taludes(m, e, TALUDES)
def taludes(m, e, lista):
    for s0, s1, l, h in lista:
        w = _r(e, (s0 + s1) / 2).w / 2; k = shapely.LineString([_p(e, s, 0) for s in np.arange(s0, s1 + 1, 3)]); x0, z0, x1, z1 = k.buffer(24).bounds
        q = np.s_[int((z0 - m.Z0) // m.G):int((z1 - m.Z0) // m.G) + 2, int((x0 - m.X0) // m.G):int((x1 - m.X0) // m.G) + 2]; P = shapely.points(m.X[q], m.Z[q]); u = shapely.line_locate_point(e.g, P); d = shapely.distance(e.g, P)
        c = np.array([_p(e, float(v), l) - _p(e, float(v), 0) if s0 - 1 < v < s1 + 1 else (0, 0) for v in u.ravel()]).reshape(*u.shape, 2); b = shapely.get_coordinates(shapely.line_interpolate_point(e.g, u)).reshape(*u.shape, 2); dentro_ = ((m.X[q] - b[..., 0]) * c[..., 0] + (m.Z[q] - b[..., 1]) * c[..., 1]) > 0
        t = lambda v: (lambda v: v * v * (3 - 2 * v))(np.clip(v, 0, 1)); perfil = t((d - w - 1.) / 2.6) * t((19 - d) / 9) * t((u - s0) / 9) * t((s1 - u) / 9) * t((shapely.distance(m.RALL, P) - .9) / 2)
        m.H[q] += np.where(dentro_, h * perfil, 0)
def casa(m, g, qual): pass
def relvados(m): return []
def arvores(m):
    """(x, z, tipo, escala): uma fila de eucaliptos de cada lado, encostada a estrada, onde a mata do mapa ficava longe. Poucos de proposito: duas filas cerradas punham mais 30 % de triangulos na imagem."""
    e = _eixo(m, m.roads) if feito(m) else None
    if e is None: return []
    g = np.random.default_rng(2063); o = []; mau = shapely.union_all([m.RALL.buffer(2.2), m.SW.buffer(.6), m.BU.buffer(4.5)]); shapely.prepare(mau)
    for s0, s1, l, v in MATA:
        for s in np.arange(s0, s1, v):
            for k in (7.6,):
                p = _p(e, s + g.uniform(-2, 2), l * (k + g.uniform(-1.4, 1.8)))
                if not mau.contains(Point(p)) and g.random() > .12: o.append((*map(float, p), 0, float(g.uniform(.72, 1.05))))
    return o
def guarda_azul(m, r):
    """Ponte sobre a A32: guardas azuis de quatro barras, dos dois lados."""
    t = np.array
    AZ = (.07, .14, .36, .5)
    s = r.t[r.deck]; s = np.arange(s.min() - 1.5, s.max() + 1.6, 2.); x = np.c_[np.interp(s, r.t, r.xz[:, 0]), np.interp(s, r.t, r.xz[:, 1])]; y = np.interp(s, r.t, r.h) + .035; _, n = m.frame(x)
    for l in (1, -1):
        c = x + n * l * (r.w / 2 + .8)
        for i in range(len(c) - 1):
            B = m.chunks[m.cid(*c[i])]; q = lambda k, v: (c[k][0], y[k] + v, c[k][1])
            for a, b in ((0., .16), (.36, .46), (.60, .70), (.84, .94), (1.06, 1.20)): [face(B['rail'], (q(i, a), q(i + 1, a), q(i + 1, b), q(i, b)), t([n[i][0] * j, 0, n[i][1] * j]), AZ) for j in (1, -1)]
            caixa(B['detalhe'], Ref(c[i] - t([n[i][1], -n[i][0]]) * .05, c[i] + t([n[i][1], -n[i][0]]) * .05, y[i]), 0, .1, 0, 1.2, -.06, .06, AZ[:3], .5, 'fted')
def exteriores(m, CHAO=None):
    e = _eixo(m, m.roads) if feito(m) else None
    if e is None: return
    mau = shapely.union_all([m.BB, m.RALL.buffer(.5)]); shapely.prepare(mau); livre = lambda q: not mau.contains(Point(q)); t = np.array
    for r in {id(r): r for _, r in e.trocos}.values():
        if r.name == 'Rua do Lobel' and r.deck.any(): guarda_azul(m, r)
    for s0, s1, l in GUARDAS:
        s = np.arange(s0, s1 + 1, 2.); c = t([_p(e, v, l * (_r(e, v).w / 2 + .95)) for v in s]); n = t([(_p(e, v, 0) - _p(e, v, l)) for v in s])
        k = ~shapely.contains(m.RALL.buffer(.3), shapely.points(c)) & (shapely.distance(m.DECKS, shapely.points(c)) > .8)
        if k.sum() > 4: i = np.nonzero(k)[0]; j = max(np.split(i, np.nonzero(np.diff(i) > 1)[0] + 1), key=len); rail(m, c[j], n[j])
    for s, o, l in SETAS: seta(m, e, s, o, livre, l)
    ini = 0
    for f, r in e.trocos:       # linha continua nas curvas junto a ponte
        for a, b in CONTINUO:
            a, b = max(a, ini), min(b, f)
            if b - a < 2: continue
            a, b = sorted(r.g.project(Point(_p(e, v, 0))) * r.L / r.g.length for v in (a, b)); [m.strip(r, v, min(v + 5, b), 0, .12, col=(.8, 1, 1, 1)) for v in np.arange(a, b, 5)]
        ini = f
    # abrigo de chapa da paragem, no meio da mata
    s, o = ABRIGO; q = _p(e, s, o)
    if livre(q):
        d = _p(e, s + 1, o) - q; d /= np.hypot(*d); y = float(m.bil(m.H, *q)); k = Ref(q - d * 1.2, q + d * 1.2, y); D = m.chunks[m.cid(*q)]['detalhe']; c = (.56, .52, .42); f = 1 if k.n @ (_p(e, s, 0) - q) > 0 else -1
        caixa(D, k, 0, 2.4, -.2, 2.1, *sorted((-.6 * f, -.55 * f)), c, .2); [caixa(D, k, a, a + .05, -.2, 2.1, -.6, .6, c, .2) for a in (0, 2.35)]; caixa(D, k, -.1, 2.5, 2.1, 2.16, -.75, .75, (.48, .45, .40), .2); caixa(D, k, .2, 2.2, .42, .48, *sorted((-.52 * f, -.2 * f)), (.36, .27, .18), .1)
