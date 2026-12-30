#!/usr/bin/env python3
"""O que se ve no mapa do jogo a volta da zona onde se conduz: relevo, matas, campos e rios verdadeiros, em vez de preto. So desenho: nada disto existe no mundo.
Usado no fim de build_map.py. Tambem corre sozinho sobre um mapa ja feito: python tools/volta.py mapas/vila_maior.json
Escreve mapa_volta.png (24 x 24 km, leve) e volta.json (as ruas que saem do mapa e se vao apagando), e esbate a borda de mapa_grande.png."""
import json, os, sys
import numpy as np, shapely, rasterio
from rasterio.features import rasterize
from rasterio.merge import merge
from scipy import ndimage
from shapely.geometry import box
from pyproj import Transformer
from PIL import Image

RAIO, PX = 12000, 3072          # metros do centro a borda, pontos da imagem
BORDA = 260.                    # metros em que o desenho do mapa se desfaz no de fora
RUAS = 1000.                    # metros ate as ruas de fora desaparecerem
CASAS = 1500.
BASE, MATA, CAMPO, AGUA, CASA = (np.array(c, np.float32) for c in ((46, 54, 58), (31, 58, 52), (62, 66, 54), (34, 60, 86), (106, 114, 122)))      # as cores de mapa_grande.png
macio = lambda t: (lambda u: u * u * (3 - 2 * u))(np.clip(t, 0, 1))
def ruido(n, sig, sd): q = ndimage.gaussian_filter(np.random.default_rng(sd).standard_normal(n), sig, mode='wrap'); return q / q.std()

def faz(cfg, pasta, saida):
    P = lambda p: os.path.join(pasta, p); F = Transformer.from_crs(4326, 3763, always_xy=True); I = Transformer.from_crs(3763, 4326, always_xy=True); E0, N0 = F.transform(*cfg['centro_lonlat']); H = cfg['tamanho_m'] // 2
    R = [(-H, -H, H, H), *map(tuple, cfg.get('faixas', []))]; AREA = shapely.union_all([box(*r) for r in R]); r = 2 * RAIO / PX; tr = rasterio.transform.from_origin(-RAIO, -RAIO, r, -r); TODO = box(-RAIO, -RAIO, RAIO, RAIO)
    def load(t):
        p = f"{P(cfg['dados'])}/{t}.geojson"; fs = [f for f in json.load(open(p, encoding='utf-8'))['features'] if f['geometry']] if os.path.exists(p) else []
        def loc(c): e, n = F.transform(c[:, 0], c[:, 1]); return np.c_[e - E0, N0 - n]
        g = shapely.make_valid(shapely.transform(shapely.force_2d(shapely.from_geojson([json.dumps(f['geometry']) for f in fs])), loc)) if fs else []; return [(a, f['properties']) for a, f in zip(g, fs) if a.intersects(TODO)]
    def mascara(gs, sig=0.):
        gs = [g for g in gs if g.area > 0]; m = rasterize([(g, 1) for g in gs], (PX * 2, PX * 2), transform=rasterio.transform.from_origin(-RAIO, -RAIO, r / 2, -r / 2), dtype=np.uint8) if gs else np.zeros((PX * 2, PX * 2), np.uint8)
        m = m.reshape(PX, 2, PX, 2).mean((1, 3), dtype=np.float32); return ndimage.gaussian_filter(m, sig) if sig else m
    # relevo: as mesmas contas de build_map.py (copas, suavizar) e a mesma luz de mapa_grande.png
    e = (np.arange(PX) + .5) * r - RAIO; X, Z = np.meshgrid(e, e); lon, lat = I.transform(X + E0, N0 - Z); fs = [P(f) for f in cfg['relevo']]
    d, t = merge(fs, bounds=(lon.min() - .002, lat.min() - .002, lon.max() + .002, lat.max() + .002), nodata=np.nan, dtype='float32'); c, l = ~t * (lon, lat); h = ndimage.map_coordinates(np.nan_to_num(d[0]), [l - .5, c - .5], order=1, mode='nearest')
    land, luse, lcov, agua, casas = (load(k) for k in ('land', 'land_use', 'land_cover', 'water', 'building'))
    mata = mascara([g for g, p in land if p.get('subtype') == 'forest']); mata2 = mascara([g for g, p in lcov if p.get('subtype') == 'forest']); campo = mascara([g for g, p in luse if p.get('subtype') == 'agriculture'] + [g for g, p in lcov if p.get('subtype') == 'crop'])
    rio = mascara([g for g, p in agua if g.area > 400 and p.get('class') not in ('wastewater', 'swimming_pool', 'fountain')], .8)
    # o Douro abaixo da barragem nao vem nos contornos: e o que no relevo esta ao nivel do mar e fica logo a seguir
    baixo = ndimage.gaussian_filter(h, 1.2) < 3.5; n, _ = ndimage.label(baixo); toca = np.unique(n[(ndimage.distance_transform_edt(rio < .5) * r < 700) & baixo]); toca = toca[toca > 0]; k = np.bincount(n.ravel()); toca = [i for i in toca if k[i] > 2000]; baixo &= np.isin(n, toca); rio = np.maximum(rio, ndimage.gaussian_filter(baixo.astype(np.float32), 1.1))
    h = h - ndimage.gaussian_filter(mata, 28 / r) * cfg.get('correcao_copas_m', 5); h = ndimage.gaussian_filter(h, cfg.get('suavizar_m', 24) / r); h = np.where(rio > .5, ndimage.gaussian_filter(h, 6), h)
    gy, gx = np.gradient(h, r); luz = np.clip((1 + (gx * .55 + gy * .55) * 2.2) / np.sqrt(1 + gx ** 2 + gy ** 2), .55, 1.45)[..., None]
    # cor: mata do OpenStreetMap; onde ela nao esta desenhada, a cobertura do solo
    f = ndimage.gaussian_filter(np.maximum(mata, mata2 * .85), .6)[..., None]; cor = BASE + f * (MATA - BASE); q = ndimage.gaussian_filter(campo * (1 - np.maximum(mata, mata2)), .6)[..., None]; cor = cor + q * (CAMPO - cor)
    dist = ndimage.distance_transform_edt(rasterize([(AREA, 1)], (PX, PX), transform=tr, dtype=np.uint8) == 0).astype(np.float32) * r
    # longe do mapa a terra sem mata puxa para o verde
    v = macio((dist - 200) / 1800)[..., None] * .6; cor = cor + v * (MATA * 1.06 - cor); cor = cor * luz
    lc = np.array([g.bounds for g, _ in casas]); a0, b0, a1, b1 = (*np.percentile(lc[:, :2], .5, 0), *np.percentile(lc[:, 2:], 99.5, 0)); ate = np.minimum.reduce([X - a0, a1 - X, Z - b0, b1 - Z])      # os dados das casas acabam aqui: esbatem-se antes
    cs = mascara([g for g, _ in casas])[..., None] * ((1 - macio(dist / CASAS)) * macio(ate / 400))[..., None]; cor = cor + cs * .8 * (CASA - cor); a = np.clip(rio, 0, 1)[..., None]; cor = cor + a * (AGUA - cor)
    # nas pontas da imagem tudo acaba na cor lisa que o jogo poe por tras
    liso = cor[dist > 1000].mean(0); b = macio((RAIO - np.maximum(abs(X), abs(Z))) / 1500)[..., None]; cor = liso + b * (cor - liso)
    Image.fromarray(np.clip(cor + .5, 0, 255).astype(np.uint8)).save(saida + '/mapa_volta.png')

    # ruas: so as que continuam uma rua do jogo que chega ao limite
    dados = [(g, p) for g, p in load('segment') if p.get('subtype', 'road') == 'road' and p.get('class') not in ('motorway', 'trunk', 'footway', 'path', 'steps', 'cycleway', 'pedestrian', 'track', 'bridleway', 'sidewalk', 'crosswalk')]
    lim = AREA.boundary; ej = [np.array([(v[0], v[2]) for v in e_['p']]) for e_ in json.load(open(saida + '/estradas.json', encoding='utf-8'))]; perto = lambda q: q[shapely.distance(lim, shapely.points(q)) < 25]
    pontas = perto(np.concatenate(ej)); fins = perto(np.array([v[k_] for v in ej for k_ in (0, -1)])); jogo = shapely.STRtree(shapely.points(pontas))
    fora = []
    for g, p in dados:
        if g.distance(AREA) > RUAS: continue
        o = g.difference(AREA); fora += [(q, p.get('class')) for q in (o.geoms if hasattr(o, 'geoms') else [o]) if q.geom_type == 'LineString' and q.length > 2]
    # as ruas do jogo acabam uns metros antes do limite: a de fora comeca na ponta delas, para nao ficar um intervalo
    def cola(g):
        c_ = [tuple(q[:2]) for q in g.coords]
        for k_ in (0, -1):
            if lim.distance(shapely.Point(c_[k_])) < 1 and len(fins):
                d_ = np.hypot(*(fins - c_[k_]).T); i = int(d_.argmin())
                if .5 < d_[i] < 25: c_.insert(0 if k_ == 0 else len(c_), tuple(float(v) for v in fins[i]))
        return shapely.LineString(c_)
    fora = [(cola(g), c_) for g, c_ in fora]
    no = lambda c: (round(c[0]), round(c[1])); vert = {}
    for i, (g, _) in enumerate(fora):
        for c_ in g.coords: vert.setdefault(no(c_), []).append(i)
    # caminho mais curto desde o limite, por ruas ligadas entre si
    import heapq
    quando = {}; fila = []
    for i, (g, _) in enumerate(fora):
        for c_ in g.coords:
            pt = shapely.Point(c_)
            if lim.distance(pt) < 25 and len(jogo.query(pt, 'dwithin', 30)): heapq.heappush(fila, (0., no(c_)))
    while fila:
        s, u = heapq.heappop(fila)
        if s >= quando.get(u, 1e9) or s > RUAS: continue
        quando[u] = s
        for i in vert.get(u, []):
            cs_ = list(fora[i][0].coords); ks = [j for j, c_ in enumerate(cs_) if no(c_) == u]
            for j in ks:
                for w in (j - 1, j + 1):
                    if 0 <= w < len(cs_): heapq.heappush(fila, (s + float(np.hypot(cs_[w][0] - cs_[j][0], cs_[w][1] - cs_[j][1])), no(cs_[w])))
    sai = []
    for g, c_ in fora:
        pts = list(g.segmentize(60).coords); sab = [quando.get(no(q)) for q in g.coords]
        if not any(x is not None for x in sab): continue
        ln = [g.project(shapely.Point(q)) for q in g.coords]; val = [RUAS if x is None else x for x in sab]
        m = [round(float(np.interp(g.project(shapely.Point(q)), ln, val))) for q in pts]      # metros desde o limite do mapa: o jogo esbate a rua com isto
        if min(m) < RUAS * .95: sai.append(dict(c=c_ or '', p=[[round(x, 1), round(z, 1), a_] for (x, z), a_ in zip(pts, m)]))
    json.dump(dict(raio=RAIO, some=RUAS, fundo=[round(float(x) / 255, 4) for x in liso], ruas=sai), open(saida + '/volta.json', 'w', encoding='utf-8'), separators=(',', ':'))

    # borda de mapa_grande.png: desfaz-se aos poucos, com um recorte irregular
    im = Image.open(saida + '/mapa_grande.png').convert('RGB'); x0, z0 = min(q[0] for q in R), min(q[1] for q in R); lx = max(q[2] for q in R) - x0; w, a_ = im.size; m = lx / w; k = 4; n = (a_ // k + 1, w // k + 1); mm = m * k
    dentro = rasterize([(AREA, 1)], n, transform=rasterio.transform.from_origin(x0, z0, mm, -mm), dtype=np.uint8); d = ndimage.distance_transform_edt(np.pad(dentro, 1))[1:-1, 1:-1] * mm
    al = macio((d - 12 - 45 * np.clip(ruido(n, 90 / mm, 5) + 1, 0, 2.2)) / (BORDA - 110)); al = Image.fromarray((al * 255).astype(np.uint8)).resize((n[1] * k, n[0] * k), Image.BILINEAR).crop((0, 0, w, a_)); im.putalpha(al); im.save(saida + '/mapa_grande.png')
    return len(sai)

if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1], encoding='utf-8')); pasta = os.path.dirname(os.path.abspath(sys.argv[1])); print('ruas que saem do mapa:', faz(cfg, pasta, os.path.join(pasta, cfg['saida'])))
