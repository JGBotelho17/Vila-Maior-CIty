"""Motores a partir das gravacoes que o dono do projeto escolheu no Freesound (autores e licencas em docs/LICENCAS.md).
uso: python tools/som_gravacoes.py PASTA_DAS_GRAVACOES [PASTA_SAIDA] [nomes...]        (numpy e ffmpeg; os ficheiros comecam pelo numero do Freesound)
1) segue a rotacao em toda a gravacao (lendo as riscas do espectro); 2) para cada camada junta os trocos com a rotacao mais perto, a subir (com gas) ou a descer
(sem gas), passados para rotacao constante e colados em ciclos inteiros; 3) se for preciso mudar o tom, as ressonancias do carro ficam onde estavam;
4) quanto mais longe a camada fica do que se gravou, mais entra o motor de build_sounds.py, com o equilibrio de frequencias da gravacao.
Uma gravacao so com ralenti (Golf 3, Famel) da a cor do som; a acelerar quem manda e o modelo."""
import glob, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
# id: numero no Freesound; cil: cilindros do motor gravado; graves: corte dos graves (Hz); ralenti: a gravacao so tem ralenti; solto: quanto se pode afastar do equilibrio do modelo; tempos 2: um cilindro a dois tempos
# guia: explosoes por segundo, lidas no espectrograma: 'segundo:Hz ...', uma linha por troco em que so se ouve o motor. O programa acerta o valor exato a volta delas
CARROS = dict(
    vale=dict(id=425845, cil=4, graves=45, guia=['0:26 2.6:26 2.85:40 3.2:57 3.5:83 3.8:91 4.1:90 4.4:78 4.8:60 5.3:45 5.8:32 6.3:27 11.7:26 12:52 12.3:80 12.5:90 12.7:87 13:68 13.5:47 14:32 14.6:27 15.4:26 15.7:55 15.95:80 16.2:90 16.75:90 17.2:70 18:45 18.7:31 19.3:26 20.5:26 20.7:45 21:80 21.3:90 22:92 22.4:75 23:52 23.5:40 24:30 24.6:26 29.9:26',
        '40:26 70:26 70.3:42 70.6:53 71:45 71.5:31 72.3:26 74.3:26 74.5:45 74.8:72 75.1:84 75.5:68 76.3:40 76.7:31 77.3:26 81.4:26 81.65:42 81.95:53 82.3:45 82.9:31 83.5:26 85.5:26']),
    punto=dict(id=17592, cil=4, graves=48, guia=['2.5:28 3.5:27 7.5:27 7.7:37 7.9:50 8.17:65 8.5:56 8.8:45 9:37 9.2:29 9.5:27 19.6:27']),
    serie1=dict(id=425394, cil=4, graves=48, guia=['8:28 26.8:28 27.1:42 27.4:53 27.7:57 28:46 28.4:34 29:28 32.75:28 33.05:50 33.4:82 33.7:86 33.95:75 34.4:56 34.9:43 35.6:28 37.25:28 37.55:50 37.85:82 38:87 38.3:87 38.6:72 39.3:47 39.9:31 40.5:28 42.7:28 42.95:50 43.2:83 43.3:87 43.75:87 44.1:70 44.8:46 45.4:30 46:28 50.35:28 50.6:50 50.85:83 51:87 51.3:86 51.7:70 52.4:44 53:30 53.6:28 55.1:28 55.35:50 55.6:83 55.75:87 56.2:87 56.6:70 57.3:45 58:30 58.6:28 60.8:28 61.05:52 61.3:79 62:53 62.25:82 62.8:61 63.07:85 64:47 64.6:31 65.3:28 76.5:28']),
    golf3=dict(id=425862, cil=4, ralenti=True, graves=42, guia=['4:28 39.4:28']),
    d4=dict(id=425397, cil=4, graves=45, guia=['0:28 4.9:28', '5.3:38 6:45 8:46 8.8:55 9.5:70 10.3:86 10.8:68 11.1:53 11.45:45 12.5:55 14:80 15.9:105 16.3:95 16.8:66 18:70 20:83 22:97 25:119 27.7:136 28.1:131', '30.3:96 35:85 40:78 47.5:72 52:81 60:88 64:82']),
    corsaa=dict(id=433584, cil=4, graves=55, guia=['2.7:49 10.2:49', '11.6:65 12.2:57 12.9:75 13.4:67 13.9:97 14.2:92 14.5:98 14.7:90 14.95:98 15.45:77 16:112 16.6:90 17.3:97 17.8:78 18.5:58 19.5:49']),
    canidio=dict(id=487553, cil=4, solto=.6, graves=60, guia=['2.8:53 4:51 9.5:52 9.7:60 10:83 10.2:80 10.45:63 11:60 11.6:60 11.85:73 12.1:87 12.6:93 12.75:103 12.9:124 13.1:115 13.4:90 13.7:65 14:58 15.4:55']),
    s2000=dict(id=692112, cil=4, graves=70, livre=[(1.5, 19.3, 5400, 9300), (27, 111, 5400, 9300)]),
    i4s=dict(id=425384, cil=4, graves=42, guia=['0:26.7 4.7:26.5 5:31 5.5:33 7.4:37 8:45 9.4:62', '10.3:47 13:60 16:77.5 19.4:94 20:92 21:83.5 22.2:70 23.5:59 25:49 26:40 27:32 28:25.5']),
    m2=dict(id=415275, cil=6, graves=48, guia=['.3:58 .5:62 .7:56 1.5:78 2:103 2.5:155 3:208 3.5:250 3.75:215 4:167 5:210 6.9:285', '7.4:198 8.5:217 11:237 14:243 17.4:216', '17.9:315 19:300 21.1:338 21.4:325 22.6:375', '22.95:262 24.1:303', '24.5:300 26:265 28:185', '98.5:95 98.9:98 99.5:180 100.2:332 100.4:336', '100.6:285 101.3:258 101.6:280 102.5:338', '102.85:238 105.5:327 108:315 109.5:288 110.8:247',
        '111.5:330 112.3:297 114.5:300 116.3:385', '116.75:268 117.8:302', '118.1:297 119.5:275 121:235 121.7:205', '167:40 184:40', '187.3:150 188.5:340', '189.3:255 191.2:380', '191.65:265 194:340 196.5:325 198.3:255', '200.1:295 202.2:345 202.5:330 203.7:383', '204.1:265 205.5:312', '205.9:303 208:235 210.9:125', '232.7:258 234:350', '234.4:240 236.8:326', '237.2:325 239:265', '242.3:295 243.5:355', '244:252 246:320', '246.3:243 247.9:275', '248.2:270 249.5:245 251:185 252.8:120']),
    lancia=dict(id=273334, cil=4, graves=42, guia=['0:24.5 6.8:24.5', '10.3:100 10.8:78 11.2:62', '16.4:150 16.8:130 17.6:90', '22.65:118 22.85:127 23.5:113 23.75:121 24:112 24.35:126 24.65:113 25.08:153 25.4:132 26:101 26.9:73 27.4:52 28:39 29.5:30']),
    xf17=dict(id=78651, cil=1, tempos=2, ralenti=True, graves=70, livre=[(4, 39, 2000, 2600)]))
def carregar(pasta, sai):
    global b, e, SR; sys.argv = ['build_sounds.py', sai, '.', '.', '.']; sys.path.insert(0, AQUI); import build_sounds as b, extrair_motor as e; SR = b.SR
OIT = np.geomspace(40, 14000, 52)      # bandas de um sexto de oitava, mais ou menos
def cor(x):
    """equilibrio de frequencias, em dB, alisado para nao seguir as riscas da rotacao"""
    n = 8192; y = np.r_[x, x[:n]] if len(x) > n else np.resize(x, 2 * n); P = np.mean([np.abs(np.fft.rfft(y[i:i + n] * np.hanning(n))) ** 2 for i in range(0, len(y) - n + 1, 2048)], 0); f = np.fft.rfftfreq(n, 1 / SR)
    lf = np.log2(np.maximum(f, 5)); d = np.array([10 * np.log10((P * (w := np.exp(-.5 * ((lf - np.log2(c)) / .28) ** 2) * (1 / np.maximum(f, 5)))).sum() / w.sum() + 1e-14) for c in OIT]); return d - 10 * np.log10((x ** 2).mean() + 1e-14)
def pintar(x, g): return b.filtro(x, lambda f: 10 ** (np.interp(np.log(np.maximum(f, 20)), np.log(OIT), g) / 20))
def seguir_guia(y, cil, tg, rg, passo=.02, folga=.10):
    """rotacao exata a volta da guia: em cada instante, a que melhor acerta nas riscas das explosoes, sem saltos"""
    n = 6144; h = int(passo * SR); q = np.linspace(-folga, folga, 61); tt = (np.arange(0, len(y) - n, h) + n / 2) / SR; g = np.exp(np.interp(tt, tg, np.log(rg))); T, lev = [], []
    for i, r in enumerate(g):
        z = y[i * h:i * h + n]; lev.append(z[n // 2 - 1500:n // 2 + 1500].std()); S = np.log(np.abs(np.fft.rfft(z * np.hanning(n), 8 * n)) + 1e-5); k = SR / (8 * n); f = r * np.exp(q) * cil / 120; L = lambda o: np.interp(f * o / k, np.arange(3000), S[:3000]); T.append(sum(w * L(o) for o, w in ((1, 1.2), (2, 1.), (3, .7), (4, .4), (.5, .3), (1.5, .4))) - (q / folga) ** 2 * .5)
    T = np.array(T); C = 61; D = T[0].copy(); B = []; pen = .12 * (np.arange(C)[:, None] - np.arange(C)[None]) ** 2
    for t in range(1, len(T)): M = D[:, None] - pen; B.append(M.argmax(0)); D = M.max(0) + T[t]
    p = [int(D.argmax())]
    for x in B[::-1]: p.append(int(x[p[-1]]))
    return tt, g * np.exp(q[np.array(p[::-1])]), np.array(lev)
def analisar(c, pasta):
    x = b.ler(glob.glob(os.path.join(pasta, f"{c['id']}_*"))[0]); x = b.filtro(x, b.pa(c['graves'], 2)); T = []; cil = 2 if c.get('tempos') == 2 else c['cil']; tro = []
    for g in c.get('guia', []): g = np.array([[float(u) for u in v.split(':')] for v in g.split()]); tro.append((g[0, 0], g[-1, 0], g))
    for a, z, *o in tro + c.get('livre', []):
        i0 = max(0, int(a * SR) - 3072); y = x[i0:int(z * SR) + 3072]; ini = i0 / SR
        if len(o) == 1: t, r, lev = seguir_guia(y, cil, o[0][:, 0] - ini, o[0][:, 1] * 120 / cil)
        else: t, r, lev, _ = e.seguir(y, cil, o[1], o[0])
        dt = t[1] - t[0]; k = 7; lr = np.convolve(np.pad(np.log(r), k // 2, 'edge'), np.ones(k) / k, 'valid'); T.append(dict(x=y, t=t, r=np.exp(lr), lev=lev, dr=np.gradient(lr, dt), dt=dt, cil=cil, ini=ini))
    return T
def fase(T, i, j, alvo):
    """troco i:j da analise em rotacao constante, a comecar numa explosao; devolve tambem as amostras por ciclo"""
    fa = np.maximum.accumulate(e.acertar(T['x'], int(T['t'][i] * SR), int(T['t'][j] * SR), T['t'], T['r'], T['cil'])); v = SR * 60 / alvo; a = np.ceil(fa[0] / 2) * 2; n = int((fa[-1] - a) // 2)
    if n < 2: return None
    g = a + np.arange(int(n * 2 * v)) / v; p = np.interp(g, fa, np.arange(int(T['t'][i] * SR), int(T['t'][i] * SR) + len(fa))); return np.interp(p, np.arange(len(T['x'])), T['x'])
def juntar(P, alvo, cil, ciclos):
    """cola trocos em ciclos inteiros ate dar um laco com esse numero de ciclos; roda cada um para o cilindro que melhor continua o anterior"""
    ciclo = 2 * SR * 60 / alvo; cruz = max(1, int(np.ceil(.06 * SR / ciclo))); K = round(cruz * ciclo); tr = np.linspace(0, np.pi / 2, K); P = [y for y in P if len(y) >= K + 2.6 * ciclo] or [np.resize(P[0], int(K + 3 * ciclo))]; s = P[0].copy(); quer = int((ciclos + 1) * ciclo) + K; k = 1; passo = ciclo / cil
    while len(s) < quer and k < 60:
        y = P[k % len(P)]; k += 1; m = len(s) - K; m = int(round(int(m / ciclo) * ciclo)); fim = s[m:m + K]
        if m < 0: m = 0; fim = s[:K]
        q = [int(round(h * passo)) for h in range(cil)]; h = max(q, key=lambda h: np.dot(fim, y[h:h + K])); y = y[h:]; L = np.zeros(m + len(y)); L[:m] = s[:m]; L[m:] = y; ro = np.clip(np.dot(fim, y[:K]) / np.sqrt((fim ** 2).sum() * (y[:K] ** 2).sum() + 1e-12), 0, 1); u = np.linspace(0, 1, K); A, B = (1 - u) * ro + np.cos(tr) * (1 - ro), u * ro + np.sin(tr) * (1 - ro); L[m:m + K] = fim * A + y[:K] * B; s = L
    n = max(1, min(int((len(s) - K) / ciclo), ciclos)); N = round(n * ciclo); o = s[:N].copy(); r = s[N:N + K][:N]; o[:len(r)] = s[:len(r)] * np.sin(tr[:len(r)]) + r * np.cos(tr[:len(r)])
    w = 6144; env = np.sqrt(np.convolve(np.pad(o ** 2, w, 'wrap'), np.hanning(2 * w + 1) / w, 'same'))[w:-w] if N > w else np.full(N, o.std()); return o * (np.median(env) / np.maximum(env, 1e-6)) ** .85
def escolher(TT, alvo, gas):
    """trocos de cerca de meio segundo, do melhor para o pior, sem se sobreporem"""
    C = []; topo = np.percentile(np.concatenate([T['lev'] for T in TT]), 85)
    for a, T in enumerate(TT):
        for dur in (1.2, .7, .4):
            w = int(dur / T['dt'])
            for i in range(2, len(T['t']) - w - 2, 2):
                r = T['r'][i:i + w]; d = np.diff(np.log(r)); L = T['lev'][i:i + w]; s = T['dr'][i:i + w].mean(); m = np.median(r)
                if r.max() / r.min() > 1.6 or abs(d).max() > .08 or dur * m < 120 * 4.2: continue
                bal = np.log(m / alvo); lv = np.clip(np.log(L.mean() / topo), -2.5, .5); p = -4.5 * abs(bal) + .35 * min(dur, 1) - 1.2 * L.std() / L.mean()
                if alvo > 1000: p += (min(s, .3) * 2.5 + lv * .5) if gas else (-max(s, -.4) * 2.5 - lv * .5)
                else: p -= abs(s) * 6
                C.append((p, a, i, i + w, m))
    C.sort(reverse=True); S = []
    for q in C:
        if S and q[0] < S[0][0] - .55: break
        if all(q[1] != o[1] or q[3] <= o[2] or q[2] >= o[3] for o in S): S.append(q)
        if len(S) == 8: break
    return S
def fazer(nome, pasta, conta=print):
    c = CARROS[nome]; m = b.MOTORES[nome]; TT = analisar(c, pasta); cam = [r for r in b.CAMADAS if r < m.get('max', 8000)]; sint = {(q, g): b.motor(m, q, g) for q in cam for g in (1, 0)}; csint = {k: cor(z) for k, z in sint.items()}; tudo = {}
    lim = [(np.percentile(T['r'], 1), np.percentile(T['r'], 99)) for T in TT]; r0, r1 = min(l[0] for l in lim), max(l[1] for l in lim)
    for g in (1, 0):
        for q in cam:
            S = escolher(TT, np.clip(q, r0, r1), g); med = np.median([s[4] for s in S]); P = []
            for s in S:
                y = fase(TT[s[1]], s[2], s[3], q)
                if y is None: continue
                f = q / s[4]
                if abs(np.log(f)) > .04:      # as ressonancias voltam ao sitio: so o motor muda de tom
                    co = cor(y); fora = np.interp(np.log(OIT * f), np.log(OIT), co) ; y = pintar(y, np.clip(fora - co, -18, 18))
                P.append(y / (y.std() + 1e-9))
            y = juntar(P, q, 2 if c.get('tempos') == 2 else c['cil'], round(len(sint[q, g]) * q / 120 / SR)); alvo = cor(y); perto = min(cam, key=lambda k: abs(np.log(k / med))); longe = abs(np.log2(q / med)); alvo = alvo + np.clip(csint[q, g] - csint[perto, g], -9, 9) * min(longe / .5, 1)
            z = sint[q, g]; folga = np.interp(np.log(OIT), np.log([50, 90, 1200, 3000, 14000]), [7, 10, 10, 6, 4]) * c.get('solto', 1); dif = alvo - csint[q, g]; dif -= np.median(dif[(OIT > 90) & (OIT < 2500)]); alvo = csint[q, g] + folga * np.tanh(dif / folga)      # um microfone colado ao escape, ou longe dele, nao pode deixar o carro so com graves ou so com agudos
            if m.get('vtec') and r1 < m['vtec'][0] and q > 3000: alvo = alvo + (4.5 if q > m['vtec'][0] else -2) * np.exp(-.5 * (np.log2(OIT / 1000) / 1.1) ** 2)      # a gravacao nao chega ao VTEC: a mudanca de voz do modelo fica, e mais marcada
            for _ in range(3): z = pintar(z, np.clip(alvo - cor(z), -20, 14)); z /= z.std()
            for _ in range(2): y = pintar(y, np.clip(alvo - cor(y), -24, 24)); y /= y.std()
            k = np.clip((longe - .35) / 1.1, 0, 1) * .85; k = max(k, .5) if c.get('ralenti') and g and q > 1.05 * med else k
            if k > 0:      # os dois na mesma fase de explosao
                cy = 120 / q * SR; z = np.interp(np.arange(len(y)), np.arange(len(z) + 1) * len(y) / len(z), np.r_[z, z[0]]) if abs(len(y) - len(z)) < cy / 2 else np.resize(z, len(y))
                ci = 2 if c.get('tempos') == 2 else c['cil']; h = max(range(0, int(cy / ci), 8), key=lambda h: np.dot(np.roll(z, h), y)); y = y * np.sqrt(1 - k) + np.roll(z, h) * np.sqrt(k)
            tudo[q, g] = y; conta(f"{nome:8s}{q:5d} {'ac ' if g else 'sol'} {len(P)} trocos perto das {med:.0f} rpm ({', '.join('%.1f' % (TT[s[1]]['ini'] + TT[s[1]]['t'][s[2]]) for s in S[:4])} s), modelo {k * 100:.0f}%, laco {len(y) / SR:.2f} s")
    for (q, g), y in tudo.items(): e.guardar(str(b.SAI), nome, q, 'ac' if g else 'sol', y)
    return TT
if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    arg = sys.argv[1:]; sai = arg[1] if len(arg) > 1 and arg[1] not in CARROS else os.path.join(AQUI, '..', 'jogo', 'sons'); nomes = [a for a in arg[1:] if a in CARROS] or list(CARROS); os.makedirs(sai, exist_ok=True); carregar(arg[0], sai)
    for n in nomes: fazer(n, arg[0])
