"""Postes de betao e de madeira com cabos, como nas ruas de aldeia de Vila Maior. Chamado por build_map.py.
Visto nos videos do dono do projeto (dez percursos de carro por Vila Maior): nas ruas de casas a luz vem num braco preso a um poste de betao com furos, com os cabos de poste em poste. Estimado: o sitio de cada poste, menos nas ruas feitas a mao.
As ruas largas ficam com o candeeiro de aco. No mapa, um 'candeeiro' com b = 1 e de betao; 'madeira' e o poste dos telefones."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point
LARGA = 8.6; VAO = 58; LUZ, FIO = 8.05, 7.7       # largura a partir da qual o candeeiro e de aco, vao maximo, altura dos cabos no poste de betao e no de madeira
ACO = ('Rua Doutor Ferreira Pinto',)       # mais estreitas do que LARGA, mas com candeeiros de aco no video
def betao(m, r):
    """Pormenores do candeeiro: betao nas ruas de casas do mapa principal, aco nas largas e nas faixas."""
    if not m.locais.ativo(m) or r.cls not in ('residential', 'tertiary') or r.w >= LARGA or r.name in ACO: return {}
    return dict(b=1, rua=id(r))
def vao(m, a, b, ha, hb, lados=(0,), casas=None):
    """Um vao de cabos entre dois postes (x, y, z), com a barriga do peso. Nao passa por dentro das casas."""
    A, B = np.array(a, float), np.array(b, float); d = B - A; L = math.hypot(d[0], d[2])
    if not 4 < L < VAO or (casas is not None and casas.intersects(LineString([(A[0], A[2]), (B[0], B[2])]))): return 0
    s = np.array([-d[2], 0, d[0]]) / L; n = max(4, int(L / 7)); f = np.linspace(0, 1, n)
    for o, h in lados:
        q = A + d * f[:, None] + s * o; q[:, 1] += ha + (hb - ha) * f + h - L * .016 * 4 * f * (1 - f)
        v = np.repeat(q, 2, 0); u = np.tile([[0, -1], [0, 1]], (n, 1)); t = np.tile(d / np.linalg.norm(d), (2 * n, 1)); k = np.arange(n - 1)[:, None] * 2
        m.chunks[m.cid(*q[n // 2][[0, 2]])]['cabos'].add(v, t, u, 0, (1, 1, 1, 1), (k + np.array([0, 1, 3, 0, 3, 2])).ravel())
    return len(lados)
def cabos(m):
    """Liga os candeeiros de betao seguidos de cada rua. A marca 'rua' so serve aqui: sai antes de o mapa ser gravado."""
    ant = {}; n = 0; shapely.prepare(m.BB)
    for a in m.props:
        r = a.pop('rua', None)
        if r is None: continue
        p = (a['x'], a['y'], a['z'])
        if r in ant: n += vao(m, ant[r], p, LUZ, LUZ, ((-.12, 0), (.12, -.35)), m.BB)
        ant[r] = p
    m.STATS['cabos_de_rua'] = n
def linha(m, pts, tipo, eixo):
    """Fila de postes posta a mao: tipo 'betao' (com luz) ou 'madeira'. Tira nada: quem chama limpa primeiro."""
    ant = None
    for p in pts:
        c = np.array(eixo.interpolate(eixo.project(Point(p))).coords[0]); d = np.asarray(p) - c; ang = math.atan2(d[0], d[1])
        if not (m.prop('candeeiro', *p, ang, b=1) if tipo == 'betao' else m.prop('madeira', *p, ang)): ant = None; continue
        q = m.props[-1]; q = (q['x'], q['y'], q['z']); h = LUZ if tipo == 'betao' else FIO
        if ant: vao(m, ant, q, h, h, ((-.12, 0), (.12, -.35)) if tipo == 'betao' else ((0, 0),), m.BU)
        ant = q
