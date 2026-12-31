"""Estrada sem nome da Rua de Cedofeita a Rua da Cruz, pela outra ponte da A32, e Rua da Cruz ate a Rua do Lobel: guardas azuis, passeios, taludes, setas da curva, postes, vedacoes. Chamado por bairros.py.
Visto no video do dono do projeto (um percurso de 72 s), so como referencia: nenhuma imagem do video entra no jogo. Casas em dados/medidas/vistas_cruz.json; muros em vistas.json.
Estimado: alturas e o sitio exato de cada poste, sinal, talude e vedacao. 's' conta-se em metros desde a Rua de Cedofeita; 'o' e para o lado direito desse sentido (negativo: esquerdo)."""
import math
import numpy as np, shapely, shapely.ops
from types import SimpleNamespace
from shapely.geometry import Point, Polygon, LineString
import postes
from referencias import dentro
from gassamar import rede
from rua_larvao import _p
from rua_fonte_fria import seta
from rua_lobel import taludes, guarda_azul
NOMES = (); PONTOS = ((-1255, -683), (-970.5, -945.8), (-953.9, -1037.4), (-1004, -1248.4), (-926.7, -1343.1))
TALUDES = ((74, 214, -1, 1.7), (36, 92, 1, 2.2)); SETAS = ((134, -5.7), (166, -5.7), (198, -5.7)); PASSEIOS = ((14, 1, 1.55), (14, -1, 1.1))      # (s inicial, lado, largura)
BETAO = ((44, 1), (80, 1), (128, 1), (164, 1), (198, 1), (232, 1), (266, 1), (412, 1), (446, 1)); VEDA = ((232, 282, -1), (252, 290, 1), (392, 452, -1), (392, 448, 1))

def feito(m): return dentro(m, LineString(PONTOS).buffer(20))
def percurso(m, roads, nome, pontos):
    """Varios trocos seguidos numa so linha, para se medir tudo a partir do mesmo sitio. Guarda o resultado em m."""
    if not hasattr(m, nome):
        P = []; w = []; setattr(m, nome, None)
        for a, b in zip(pontos, pontos[1:]):
            r = next((r for r in roads if len(r.xz) > 1 and min(math.dist(r.xz[0], a) + math.dist(r.xz[-1], b), math.dist(r.xz[0], b) + math.dist(r.xz[-1], a)) < 6), None)
            if r is None: m.log('percurso ' + nome + ': falta o troco', a, b); return None
            q = [tuple(map(float, p)) for p in r.xz]; q = q if math.dist(q[0], a) < math.dist(q[-1], a) else q[::-1]; P += q[1:] if P else q; w.append((LineString(P).length, r))
        setattr(m, nome, SimpleNamespace(g=LineString(P), trocos=w))
    return getattr(m, nome)
def _eixo(m, roads): return percurso(m, roads, 'CRUZ', PONTOS)
def estradas(m, roads):
    e = _eixo(m, roads) if feito(m) else None
    if e is not None: r = e.trocos[0][1]; r.passeio = .95; r.postes_a_mao = True      # a guarda e a azul, feita em exteriores
def pavimento(m): pass
def passeios(m):
    e = _eixo(m, m.roads) if feito(m) else None
    if e is None: return Polygon()
    r = e.trocos[0][1]; w = r.w / 2; o = []
    for s0, l, k in PASSEIOS: g = shapely.LineString([_p(e, s, l * (w + k / 2)) for s in np.arange(s0, e.trocos[0][0] - 9, 3.)]); o.append(g.buffer(k / 2, cap_style=2))
    return shapely.union_all(o)
def limpo(): return Polygon()
def edificios(m, bld): pass
def relevo(m):
    e = _eixo(m, m.roads) if feito(m) else None
    if e is not None: taludes(m, SimpleNamespace(g=e.g, trocos=[(f, SimpleNamespace(w=r.w + 2.6 * (i == 0))) for i, (f, r) in enumerate(e.trocos)]), TALUDES)      # o corte comeca por tras do passeio
def casa(m, g, qual): pass
def relvados(m): return []
def arvores(m): return []
def exteriores(m, CHAO=None):
    e = _eixo(m, m.roads) if feito(m) else None
    if e is None: return
    r = e.trocos[0][1]; w = r.w / 2; mau = shapely.union_all([m.BB, m.RALL.buffer(.5)]); shapely.prepare(mau); livre = lambda q: not mau.contains(Point(q)); g = shapely.ops.substring(e.g, 0, e.trocos[0][0])
    guarda_azul(m, r)
    for s, o in SETAS: seta(m, e, s, o, livre)
    for s0, s1, l in VEDA:       # rede em postes, por tras do passeio
        q = [_p(e, s, l * (w + 2.3)) for s in np.arange(s0, s1 + .1, 5.)]
        for a, b in zip(q, q[1:]):
            if livre(a) and livre(b): rede(m.chunks[m.cid(*a)]['detalhe'], a, b, float(m.bil(m.H, *a)), float(m.bil(m.H, *b)), 1.3, (.46, .44, .38), 1.4)
    m.props[:] = [a for a in m.props if not (a['t'] == 'candeeiro' and g.distance(Point(a['x'], a['z'])) < 7 and 6 < g.project(Point(a['x'], a['z'])) < g.length - 12)]
    for i in (0, 7): postes.linha(m, [_p(e, s, l * (w + 1.85)) for s, l in (BETAO[:7] if i == 0 else BETAO[7:])], 'betao', g)      # a ponte fica sem postes
