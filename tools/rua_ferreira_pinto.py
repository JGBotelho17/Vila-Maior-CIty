"""Avenida do Padrao e Rua Doutor Ferreira Pinto, entre a Rua de Cedofeita e a rotunda da Fonte Fria: eixo tracejado e postes de madeira. Chamado por bairros.py.
Visto no video do dono do projeto (percurso da Rua de Cedofeita a segunda rotunda), so como referencia: nenhuma imagem do video entra no jogo. Casas em dados/medidas/vistas_padrao.json; passeios e muros em vistas.json; os candeeiros de aco desta rua escolhem-se em postes.py.
Estimado: o sitio exato de cada poste."""
import numpy as np
from shapely.geometry import Polygon, LineString
import postes
from referencias import dentro
from rua_larvao import _p
NOMES = (); ZONA = LineString([(-1411, -438), (-1550, -193), (-1459, -130), (-1532, 204)])

def feito(m): return dentro(m, ZONA.buffer(30))
def estradas(m, roads):
    if not feito(m): return
    for r in roads:
        if r.name == 'Avenida do Padrão' and r.g.length > 250: r.marca = 'eixo'
def pavimento(m): pass
def passeios(m): return Polygon()
def limpo(): return Polygon()
def edificios(m, bld): pass
def relevo(m): pass
def casa(m, g, qual): pass
def relvados(m): return []
def arvores(m): return []
def exteriores(m, CHAO=None):
    if not feito(m): return
    for r in m.roads:       # a linha dos telefones, do lado nascente; os candeeiros ficam do outro
        if r.name != 'Rua Doutor Ferreira Pinto' or r.g.length < 150: continue
        postes.linha(m, [_p(r, s, np.sign(_p(r, s, 1)[0] - _p(r, s, 0)[0]) * (r.w / 2 + .62)) for s in np.arange(14, r.g.length - 10, 33)], 'madeira', r.g)
