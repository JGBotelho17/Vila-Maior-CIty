"""Faixas estreitas coladas ao quadrado do mapa, para sitios que ficam logo a seguir ao limite. Pedido e aprovado pelo dono do projeto. Usado por build_map.py e, no jogo, por mundo.gd.
O quadrado nao cresce nem muda de sitio: as coordenadas, os blocos e o aspeto das casas de sempre ficam iguais. Cada faixa e um retangulo [x0, z0, x1, z1] na lista 'faixas' do JSON do mapa, em multiplos de 256 m, encostado ao quadrado ou a outra faixa.
As grelhas (alturas, piso, cobertura) sao um so retangulo que apanha tudo: assim nao ha emenda nenhuma entre a faixa e o mapa. So ha blocos, casas, arvores e ruas no quadrado e nas faixas; o resto do retangulo fica vazio e o jogador nao la chega.
Os blocos a poente e a norte do quadrado tem numeros negativos (blocos/-1_15.bin)."""
import math
import numpy as np, shapely
from shapely.geometry import box

def estica(R, por=240.):
    """Cada retangulo avanca por dentro dos vizinhos onde o lado inteiro esta encostado: a emenda deixa de contar como limite. A mesma conta esta em mundo.gd (_zonas)."""
    dentro = lambda x, z: any(a <= x <= c and b <= z <= d for a, b, c, d in R); o = []
    for a, b, c, d in R:
        zs, xs = np.arange(b + 1, d, 16.), np.arange(a + 1, c, 16.)
        o.append((a - por * all(dentro(a - 1, z) for z in zs), b - por * all(dentro(x, b - 1) for x in xs), c + por * all(dentro(c + 1, z) for z in zs), d + por * all(dentro(x, d + 1) for x in xs)))
    return o
def prepara(m, cfg):
    H = m.HALF; m.FAIXAS = [tuple(int(v) for v in f) for f in cfg.get('faixas', [])]
    for f in m.FAIXAS:
        if any((v + H) % m.CH for v in f) or f[0] >= f[2] or f[1] >= f[3]: raise ValueError('faixas: %s nao esta em multiplos de %d m' % (f, m.CH))
    R = [(-H, -H, H, H), *m.FAIXAS]; A = np.array(R); m.X0, m.Z0 = (int(v) for v in A[:, :2].min(0)); m.LX, m.LZ = (int(v) for v in A[:, 2:].max(0) - A[:, :2].min(0)); m.NX, m.NZ = m.LX // m.G + 1, m.LZ // m.G + 1
    m.QUADRADO = box(*R[0]); m.FORA = shapely.union_all([box(*f) for f in m.FAIXAS]).difference(m.QUADRADO); m.AREA = shapely.union_all([m.QUADRADO, m.FORA]) if m.FAIXAS else m.QUADRADO
    Z = np.array(estica(R), float)
    def cabem(p, folga):
        """Para cada ponto: esta dentro do mapa, a mais de 'folga' metros do limite?"""
        p = np.asarray(p, float).reshape(-1, 2)[:, None]; return ((p > Z[:, :2] + folga) & (p < Z[:, 2:] - folga)).all(2).any(1)
    m.cabem = cabem; m.cabe = lambda p, folga: bool(cabem(p, folga).all())
    m.faixas.MEIO, m.faixas.LADO = H, m.CH; m.BLOCOS = {(i, j) for a, b, c, d in R for i in range((a + H) // m.CH, (c + H) // m.CH) for j in range((b + H) // m.CH, (d + H) // m.CH)}
    lim = H * 2 // m.CH - 1
    def cid(x, z): c = bloco(x, z); return c if c in m.BLOCOS else (int(np.clip(c[0], 0, lim)), int(np.clip(c[1], 0, lim)))
    m.cid = cid
def bloco(x, z): return math.floor((x + MEIO) / LADO), math.floor((z + MEIO) / LADO)
def janela(m, r):
    """Onde fica o quadrado de sempre numa grelha do retangulo inteiro com r metros por ponto."""
    i, j, n = (-m.HALF - m.Z0) // r, (-m.HALF - m.X0) // r, m.SIZE // r; return np.s_[i:i + n, j:j + n]
def alarga(m, A, r, resto):
    """Poe uma grelha do quadrado no retangulo inteiro; resto(forma) faz o que fica de fora. Assim os sorteios de sempre nao mudam."""
    if not m.FAIXAS: return A
    o = np.array(resto((m.LZ // r, m.LX // r)), A.dtype); o[janela(m, r)] = A; return o
def edificios(m, fonte, bld):
    """As casas das faixas entram no fim da lista: o aspeto de todas as outras depende do lugar que ocupam."""
    if not m.FAIXAS: return
    s = {k: m.STATS.get(k) for k in ('moradas_oficiais', 'casas_estimadas_em_moradas_reais')}; ja = shapely.STRtree([b[0] for b in bld]); q = [b for b in fonte(m.FORA) if not len(ja.query(b[0].buffer(-.3), predicate='intersects'))]
    area = m.AREA; m.AREA = m.FORA
    try: n = m.fidelidade.casas(m, bld + q, m.roads, m.cortes.TIRADAS, m.cortes.sombra)
    finally: m.AREA = area
    for g, p in q + n: p['faixa'] = True
    bld += q + n; m.STATS['faixas_edificios'] = len(q); m.STATS['faixas_casas_em_moradas'] = len(n); m.STATS.update(s)
def recorta(m, im, f):
    """No desenho do mapa, o que nao existe fica transparente."""
    if not m.FAIXAS: return im
    from PIL import Image, ImageDraw
    a = Image.new('L', im.size, 0); d = ImageDraw.Draw(a)
    for x0, z0, x1, z1 in [(-m.HALF, -m.HALF, m.HALF, m.HALF), *m.FAIXAS]: d.rectangle(((x0 - m.X0) * f, (z0 - m.Z0) * f, (x1 - m.X0) * f - 1, (z1 - m.Z0) * f - 1), fill=255)
    im = im.convert('RGBA'); im.putalpha(a); return im
