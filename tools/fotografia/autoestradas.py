"""Vias, eixo e bermas da A32 e da A41 medidos nas Ortofotos 2021 da DGT -> dados/medidas/autoestradas.json.
Uso: MAPA=pasta/do/mapa/gerado/sem/estas/medidas TRAB=/pasta/de/trabalho python tools/fotografia/autoestradas.py   (foi usado o mapa da 0.40)
1. Endireita a fotografia ao longo de cada sentido (20 cm por ponto, 20 m para cada lado do eixo antigo).
2. Segue a linha branca de dentro, a do lado do separador, a partir do valor lido a olho em INI. As vias tem todas 3,75 m, contadas a partir dela.
3. VIAS diz quantas vias ha e onde existe a via a mais das entradas e saidas, tambem lido nas tiras endireitadas (TRAB/tira_ID.png, para conferir).
Cada ponto do resultado: x e z do eixo antigo, x e z do eixo novo, distancia do eixo novo a linha de dentro, via a mais (0 a 1), bico (1: so piso, sem pintura propria)."""
import json, math, os, time, urllib.request
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from pyproj import Transformer
from scipy import ndimage as nd
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MAPA, TRAB = os.environ['MAPA'], os.environ.get('TRAB', '/tmp/fotografia'); os.makedirs(TRAB + '/ae', exist_ok=True)
para = Transformer.from_crs(4326, 3763, always_xy=True); E0, N0 = para.transform(*json.load(open(RAIZ + '/mapas/vila_maior.json', encoding='utf-8'))['centro_lonlat'])
O = np.arange(-20, 20.01, .2)
# id: (metros do eixo antigo a linha de dentro no inicio, quanto somar porque a linha seguida foi a do outro sentido, ate onde ignorar o inicio)
INI = {'222e7f18': (-5.2, 0, 0), '51253794': (-8, 0, 0), 'cd0b5780': (-7.8, 0, 0), 'c2dec5d1': (-13.8, 0, 0), 'a3aeacca': (-7.3, 0, 0), '1508802d': (-10.3, 5.8, 18), '9cb7e1d7': (-5, 0, 0), 'd30993bd': (-6, 0, 0), '36f90325': (-4.5, 0, 0), '3a926bd5': (-4.7, 0, 0), 'c0f4877c': (-7.2, 5.8, 32)}
SALTO = {'c2dec5d1': (1285, 1350, 5.8), 'a3aeacca': (14, 30, 0)}      # troco tapado por um viaduto: de, ate, e quanto somar dai para a frente
A41 = ('36f90325', '3a926bd5', 'c0f4877c')
VIAS = {'222e7f18': (3, [(90, 1), (175, 0), (2445, 0), (2510, 1)]), '51253794': (3, [(150, 1), (250, 0)]), 'cd0b5780': (3, [(200, 1), (290, 0), (3060, 0), (3115, 1)]), 'c2dec5d1': (3, [(150, 1), (225, 0), (3270, 0), (3345, 1)]),
        'a3aeacca': (3, [(0, 1), (45, 0), (170, 0), (210, 1)]), '1508802d': (3, [(0, 1), (45, 0), (330, 0), (375, 1)]), '9cb7e1d7': (2, [(0, 1), (45, 0), (225, 0), (262, 1)]), 'd30993bd': (2, [(0, 1)]),
        '36f90325': (2, [(190, 1), (270, 0), (330, 0), (375, 1)]), '3a926bd5': (2, [(155, 1), (245, 0), (505, 0), (565, 1)]), 'c0f4877c': (2, [(140, 1), (205, 0), (820, 0), (885, 1)])}
BICO = {'a3aeacca': ((0, 45), (170, 999)), '1508802d': ((0, 45), (330, 999)), '9cb7e1d7': ((0, 45), (225, 999)), '36f90325': ((330, 999),)}

def eixos_antigos():
    """Os eixos do mapa gerado, com o identificador da fonte: a rua da fonte mais perto."""
    import shapely
    G = []
    for f in json.load(open(RAIZ + '/dados/overture_grande/segment.geojson', encoding='utf-8'))['features']:
        if f['properties']['id'][:8] in INI: x, y = para.transform(*np.array(f['geometry']['coordinates']).T); G.append((f['properties']['id'][:8], shapely.LineString(np.c_[x - E0, N0 - y])))
    o = {}
    for r in json.load(open(MAPA + '/estradas.json', encoding='utf-8')):
        if r['c'] != 'motorway' or r['w'] < 8: continue
        p = np.array(r['p'])[:, [0, 2]]; d, k = min((float(shapely.distance(l, shapely.points(p)).mean()), k) for k, l in G)
        if d > .5: continue
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = np.arange(0, s[-1], 1.); c = np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]; t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-9; o[k] = q, c, np.c_[-t[:, 1], t[:, 0]]
    return o
def quadrado(k):
    f = TRAB + '/ae/%d_%d.jpg' % k; x, z = k[0] * 256, k[1] * 256
    u = f'https://cartografia.dgterritorio.gov.pt/wms/ortos2021?service=WMS&version=1.1.1&request=GetMap&layers=Ortos2021-RGB&styles=&srs=EPSG:3763&bbox={E0 + x},{N0 - z - 256},{E0 + x + 256},{N0 - z}&width=1280&height=1280&format=image/jpeg'
    for t in range(5):
        if os.path.exists(f): return
        try:
            b = urllib.request.urlopen(u, timeout=60).read()
            if b[:2] == b'\xff\xd8': open(f, 'wb').write(b); return
        except OSError: pass
        time.sleep(2 ** t)
    raise RuntimeError('falhou o quadrado %s' % (k,))
_C = {}
def pontos(X):
    k = np.floor(X / 256).astype(int); o = np.zeros((*X.shape[:-1], 3), np.uint8)
    for a in map(tuple, np.unique(k.reshape(-1, 2), axis=0)):
        if a not in _C: _C[a] = np.asarray(Image.open(TRAB + '/ae/%d_%d.jpg' % a).convert('RGB'))
        m = (k == a).all(-1); u = ((X[m] - np.array(a) * 256) * 5).astype(int).clip(0, 1279); o[m] = _C[a][u[:, 1], u[:, 0]]
    return o
def segue(P, ini):
    """Caminho mais claro e continuo ao longo da tira, de 4 em 4 metros."""
    P = P.astype(float).mean(2); P -= nd.uniform_filter1d(P, 11, axis=1); n = len(P) // 4 * 4; B = np.clip(P[:n].reshape(-1, 4, len(O)).mean(1), -5, 40) / 10; C = B[0] - ((O - ini) / .6) ** 2; D = []
    for b in B[1:]: op = np.stack([np.roll(C, d) - .6 * abs(d) for d in (-2, -1, 0, 1, 2)]); D.append(op.argmax(0) - 2); C = op.max(0) + b
    j = int(C.argmax()); o = [j]
    for d in D[::-1]: j = (j - d[j]) % len(O); o.append(j)
    return np.arange(len(B)) * 4 + 1.5, nd.gaussian_filter1d(nd.median_filter(O[np.array(o[::-1])], 7), 2)

if __name__ == '__main__':
    R = eixos_antigos(); X = {k: c[:, None] + n[:, None] * O[None, :, None] for k, (q, c, n) in R.items()}; list(ThreadPoolExecutor(6).map(quadrado, {tuple(a) for x in X.values() for a in np.unique(np.floor(x.reshape(-1, 2) / 256).astype(int), axis=0).tolist()})); sai = {}
    for k, (q, c, n) in R.items():
        P = pontos(X[k]); ini, soma, salta = INI[k]; s, v = segue(P, ini); v = v + soma
        if salta: v[s < salta] = v[s >= salta][0]
        if k in SALTO: a, b, mais = SALTO[k]; v[s > (a + b) / 2] += mais; g = (s > a) & (s < b); v[g] = np.interp(s[g], s[~g], v[~g])
        A = np.interp(q, (0, 70), (6.6, 4.7)) if k == '9cb7e1d7' else np.full(len(q), 4.7 if k in A41 or k == 'd30993bd' else 6.6); N = c + n * (np.interp(q, s, v) + A)[:, None]; d = min(30, len(N) // 4)
        novo = nd.gaussian_filter1d(np.r_[2 * N[:1] - N[d:0:-1], N, 2 * N[-1:] - N[-2:-d - 2:-1]], 9, axis=0)[d:d + len(N)]; nf, mais = VIAS[k]; ms, mv = zip(*mais); L = np.unique(np.r_[np.arange(0, len(q), 10), len(q) - 1, np.clip(ms, 0, len(q) - 1).astype(int)])
        sai[k] = dict(faixas=nf, pontos=[[round(float(w), 2) for w in (*c[j], *novo[j], A[j], np.interp(q[j], ms, mv), any(u <= q[j] <= w for u, w in BICO.get(k, ())))] for j in L]); Image.fromarray(P.transpose(1, 0, 2)).save(TRAB + '/tira_%s.png' % k); print(k, 'vias', nf, 'ate %.1f m do sitio antigo' % np.hypot(*(novo - c).T).max())
    json.dump(sai, open(os.environ.get('SAI', RAIZ + '/dados/medidas/autoestradas.json'), 'w'), separators=(',', ':'))
