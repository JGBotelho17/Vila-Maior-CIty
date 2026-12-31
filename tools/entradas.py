"""Ligacao entre a estrada, o passeio e a entrada dos sitios feitos a mao. Pedido pelo dono do projeto a 31/12/2026: o passeio acabava de repente numa ponta redonda e a entrada era alcatrao corrido, sem lancil. Chamado por build_map.py.
Na realidade o passeio nao para: continua a frente da entrada, rebaixado. Cada sitio pode ter rebaixos(m), poligonos por cima da faixa do passeio na largura da entrada; SITIOS tem as entradas iguais de outros modulos.
Ai o alcatrao da lugar a passeio com o lancil a BAIXO, com uma rampa curta de cada lado ate aos 13 cm, e a linha branca da berma para. Para o carro e piso de estrada, por isso nao da pancada."""
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
ALTO, BAIXO, RAMPA = .13, .045, .8
SITIOS = [(-2129.6, 1804.4, 12.6)]       # [x, z, comprimento]: meio da entrada na berma, no mapa de 7 x 7 km
def _dos_sitios(m, nome):
    b = m.locais.centro.bairros; return [q for s in (b.bar75, *b.OUTROS) if hasattr(s, nome) for q in getattr(s, nome)(m)]
def abre(m):
    """Tira ao alcatrao a faixa do passeio em frente das entradas. Corre a seguir a locais.pavimento."""
    from referencias import X
    g = _dos_sitios(m, 'rebaixos')
    for x, z, L in SITIOS:
        p = Point(X((x, z))[0])
        if not m.AREA.contains(p): continue
        r = min(m.roads, key=lambda r: r.g.distance(p) - r.w / 2); s = r.g.project(p); f = faixa(r, s - L / 2, s + L / 2, 1.55); g.append(min(f, key=p.distance))
    if not g: m.REB = Polygon(); return
    g = shapely.union_all(g); perto = shapely.union_all([r.g.buffer(r.w / 2 + .02) for r in m.roads if r.g.distance(g) < r.w]); m.REB = shapely.union_all([q for q in m.polys(g.difference(perto).buffer(0)) if q.area > .5])
    for k in m.RU: m.RU[k] = m.RU[k].difference(m.REB)
    m.STATS['entradas_rebaixadas'] = len(m.polys(m.REB))
def faixa(r, s0, s1, larg, fora=0.):
    """As duas faixas de passeio (uma de cada lado) de uma rua entre s0 e s1."""
    import shapely.ops
    l = shapely.ops.substring(r.g, max(s0, 0), min(s1, r.g.length)); return [l.buffer(e * (r.w / 2 + larg + fora), single_sided=True, join_style=2).difference(l.buffer(r.w / 2 + fora, cap_style=2, join_style=2)) for e in (1, -1)]
def altura(m, v):
    """Altura do topo do passeio acima do terreno em cada ponto."""
    if m.REB.is_empty: return np.full(len(v), ALTO)
    return BAIXO + (ALTO - BAIXO) * np.clip(shapely.distance(m.REB, shapely.points(np.asarray(v, float))) / RAMPA, 0, 1)
def assenta(m, SW, attr):
    if m.REB.is_empty: return m.drape(SW, 'passeio', ALTO, attr=attr)
    a = m.REB.buffer(RAMPA, quad_segs=3); h = lambda v: altura(m, v); return m.drape(SW.difference(a), 'passeio', ALTO, attr=attr) + m.drape(SW.intersection(a).difference(m.REB), 'passeio', h, attr=attr) + m.drape(SW.intersection(m.REB), 'passeio', BAIXO, attr=attr)
def pontos_do_lancil(m, anel):
    """Pontos ao longo da borda do passeio; mais juntos perto dos rebaixos, para o lancil descer com ele."""
    c = np.array(LineString(anel).segmentize(2.5).coords)
    if m.REB.is_empty or LineString(anel).distance(m.REB) > RAMPA: return c, np.full(len(c), ALTO)
    o = [c[0]]
    for a, b in zip(c[:-1], c[1:]):
        n = max(1, int(np.ceil(np.hypot(*(b - a)) / .4))) if LineString([a, b]).distance(m.REB) < RAMPA else 1; o += [a + (b - a) * k / n for k in range(1, n + 1)]
    c = np.array(o); return c, altura(m, c)
def guia(m, zona, larg=.17):
    """Topo do lancil em pedra clara, a volta dos passeios dentro da zona."""
    g = m.SW.intersection(zona.buffer(2)); g = g.difference(g.buffer(-larg, join_style=2)).intersection(zona); m.drape(g, 'lancil', lambda v: altura(m, v) + .006)
def sem_berma(m):
    return shapely.union_all([m.REB.buffer(1.1, join_style=2), *_dos_sitios(m, 'sem_berma')])
def berma(m, r, a, b, o, **k):
    """Linha branca da berma, cortada em frente das entradas."""
    if not hasattr(m, 'SEM_BERMA'): m.SEM_BERMA = sem_berma(m); shapely.prepare(m.SEM_BERMA)
    if m.SEM_BERMA.is_empty or not m.SEM_BERMA.intersects(r.g.buffer(r.w / 2 + 1)): m.strip(r, a, b, o, .12, **k); return
    s = np.unique(np.r_[np.arange(a, b, .5), b]); q = np.array([m.at(r, u) + np.array([-m.tang(r, u)[1], m.tang(r, u)[0]]) * o for u in (s[:-1] + s[1:]) / 2]); ok = ~shapely.contains_xy(m.SEM_BERMA, q[:, 0], q[:, 1]); i = 0
    while i < len(ok):
        j = i
        while j < len(ok) and ok[j]: j += 1
        if j > i: m.strip(r, s[i], s[j], o, .12, **k)
        i = max(j, i + 1)
def paragem(m, r, s, lado):
    """Um sinal de paragem que calhava no alcatrao de uma entrada anda ao longo da rua ate ao passeio mais perto."""
    def p(u, o=1.25): t = m.tang(r, u); return m.at(r, u) + np.array([-t[1], t[0]]) * lado * (r.w / 2 + o)
    q = p(s)
    if not (m.RALL.contains(Point(q)) or m.REB.contains(Point(q))): return s, q
    for d in np.arange(1, 26, 1.):
        for e in (1, -1):
            u = s + d * e
            if 1 < u < r.L - 1 and m.SW.contains(Point(p(u))) and m.REB.distance(Point(p(u))) > 1.: m.STATS['paragens_postas_no_passeio'] = m.STATS.get('paragens_postas_no_passeio', 0) + 1; return u, p(u)
    return s, q
def cabe(m, c, d):
    """Um carro estacionado em c, virado para d, deixa livre a faixa por onde passam o transito e o GPS?"""
    c, d = np.asarray(c, float), np.asarray(d, float); d = d / np.hypot(*d); g = LineString([c - d * 2.4, c + d * 2.4]).buffer(1.05, cap_style=2)
    return not any(r.g.distance(g) < (0 if r.oneway or r.w < 4 else r.w / 4) + 1.1 for r in m.roads if r.g.distance(g) < 4)
