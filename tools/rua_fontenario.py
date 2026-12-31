"""Rua do Fontenario, Rua da Quinta e Rua do Marzido: linhas no eixo e taludes de terra a beira da estrada. Chamado por bairros.py.
Visto nos videos do dono do projeto (dois percursos), so como referencia: nenhuma imagem do video entra no jogo. Casas em dados/medidas/vistas_fontenario.json; muros em vistas.json.
Estimado: alturas e o sitio exato de cada talude. 's' conta-se em metros desde o inicio de cada percurso."""
from shapely.geometry import Polygon, LineString
from referencias import dentro
from rua_cruz import percurso
from rua_lobel import taludes
NOMES = (); SUBIDA = ((-1998, 244), (-1906, 2)); MATA = ((-1947, -326), (-1774, -718))      # Fontenario, da Rua da Quinta a N222; Marzido, desde a Rua do Bairro
TALUDES = (('FONTENARIO', SUBIDA, ((118, 178, 1, 2.6),)), ('MARZIDO', MATA, ((70, 108, -1, 1.5),)))      # (s0, s1, lado, altura)

def feito(m): return dentro(m, LineString(SUBIDA + MATA).buffer(20))
def estradas(m, roads):
    if not feito(m): return
    for r in roads:
        if r.name in ('Rua do Fontenário', 'Rua da Quintã') and r.g.distance(LineString(SUBIDA)) < 90: r.marca = 'eixo'; r.linha_estreita = True      # o Fontenario tem 5,2 m; o gerador so pinta linhas a partir de 5,4 m
def pavimento(m): pass
def passeios(m): return Polygon()
def limpo(): return Polygon()
def edificios(m, bld): pass
def relevo(m):
    for nome, pontos, lista in TALUDES if feito(m) else ():
        e = percurso(m, m.roads, nome, pontos)
        if e is not None: taludes(m, e, lista)
def casa(m, g, qual): pass
def relvados(m): return []
def arvores(m): return []
def exteriores(m, CHAO=None): pass
