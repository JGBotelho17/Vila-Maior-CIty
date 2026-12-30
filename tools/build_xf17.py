"""Famel XF-17 Super do jogo, feita aqui de raiz a partir das fotografias do dono do projeto: escreve jogo/carros/xf17/xf17.glb.
  MH=<makehuman/data> python tools/build_xf17.py jogo/carros/xf17/xf17.glb       (menos de 2 minutos)
Sem modelos nem imagens de outros. O piloto e o de tools/piloto_motocross.py (corpo do MakeHuman, CC0), com roupa de rua; o cabecalho desse ficheiro diz onde estao os dados.
Medidas: distancia entre eixos 1,235 m, pneus 2.75-17, banco a 77 cm (ficha da Zundapp KS 50, de que a XF-17 usa o motor); o resto foi tirado das fotografias.
Pecas que mexem: direcao (forquilha), garfo, braco de tras, rodas e amortecedor. 'descanso' so se ve com a mota estacionada. x para a direita, y para cima, frente em -z."""
import json, os, struct, sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import piloto_motocross as pil
from piloto_motocross import V, nz, rot, tubo, bloco, loft, suave, grelha, normais, volume, add
OUT = sys.argv[1]; AQUI = os.path.dirname(os.path.abspath(__file__)); SEM_PILOTO = '--sem-piloto' in sys.argv
RAIO = .288; EF = V(0, RAIO, -.6175); ET = V(0, RAIO, .6175); PIVO = V(0, .335, .165)
CAST = np.radians(27); D = V(0, np.cos(CAST), np.sin(CAST)); ATRAS = V(0, -np.sin(CAST), np.cos(CAST))      # eixo da direcao e a perpendicular para tras
COL = EF + D*.50 + ATRAS*.045; perna = lambda t, x=0.: EF + D*t + V(x, 0, 0)

# ------------------------------------------------------------------ materiais: cor (sRGB), rugosidade, metal, textura
MATS = {
 'xf_tanque': ((1,1,1), .28, 0, 'tanque'), 'xf_autocolante': ((1,1,1), .4, 0, 'atlas'), 'xf_vermelho': ((.72,.035,.04), .28, 0), 'xf_preto': ((.028,.028,.03), .38, 0),
 'xf_quadro': ((.03,.03,.032), .32, .1), 'xf_plastico': ((.04,.04,.042), .62, 0), 'xf_borracha': ((.03,.03,.031), .85, 0), 'xf_pneu': ((.042,.041,.04), .9, 0), 'xf_banco': ((.035,.034,.034), .52, 0),
 'xf_cromado': ((.86,.87,.89), .10, 1), 'xf_aluminio': ((.66,.66,.65), .36, .85), 'xf_carter': ((.60,.60,.585), .48, .7), 'xf_aco': ((.50,.50,.50), .34, .9), 'xf_raio': ((.62,.61,.60), .4, .9),
 'xf_ponteiro': ((.85,.12,.05), .5, 0), 'xf_creme': ((.80,.74,.57), .5, 0), 'xf_motor': ((.055,.055,.058), .5, .35), 'xf_corrente': ((.20,.17,.14), .5, .8), 'xf_vidro': ((.75,.80,.82), .06, .1), 'xf_espelho': ((.80,.84,.88), .03, 1),
 'luz_medios': ((.86,.90,.92), .08, .25), 'luz_presenca': ((.50,.02,.02), .2, 0), 'xf_ferro': ((.13,.125,.12), .6, .6)}

# ------------------------------------------------------------------ utilidades
TX = {}      # superficies com textura: (parte, material) -> lista de (v, n, uv, f)
def duro(parte, mat, v, f, ang=38):      # normais partidas nas arestas vivas
    v, f = np.asarray(v, float), np.asarray(f); c = v.mean(0)
    if volume(v-c, f) < 0: f = f[:, ::-1]
    n, vv, ff = partir(v, f, ang); add(parte, mat, vv, n, ff)
def partir(v, f, ang=38):
    fn = np.cross(v[f[:,1]]-v[f[:,0]], v[f[:,2]]-v[f[:,0]]); area = np.linalg.norm(fn, axis=1); f = f[area > 1e-12]; fn = fn[area > 1e-12]; un = nz(fn); lim = np.cos(np.radians(ang))
    _, w = np.unique(np.round(v, 5), axis=0, return_inverse=True); w = w.ravel()[f].ravel(); o = np.argsort(w, kind='stable'); cn = np.zeros((len(w), 3)); ini = np.flatnonzero(np.r_[True, np.diff(w[o]) > 0]); fim = np.r_[ini[1:], len(o)]
    for a, b in zip(ini, fim):
        k = o[a:b]//3; m = (un[k]@un[k].T > lim); cn[o[a:b]] = m@fn[k]
    return nz(cn), v[f].reshape(-1, 3), np.arange(len(f)*3).reshape(-1, 3)
def girar(parte, mat, perfil, c=V(0,0,0), n=48, fechado=False, ang=38, eixo=None):      # solido de revolucao em torno de x: perfil de (x, raio)
    p = np.array(perfil, float); a = np.linspace(0, 2*np.pi, n, endpoint=False); v = np.stack([np.repeat(p[:,0], n), np.outer(p[:,1], np.cos(a)).ravel(), np.outer(p[:,1], np.sin(a)).ravel()], 1); f = grelha(len(p), n, fecha_u=fechado, fecha_v=True)
    if eixo is not None: v = v @ pil.rot_entre(V(1,0,0), eixo).T
    duro(parte, mat, v+c, f, ang)
def prisma(parte, mat, pts, x0, x1, ch=.0, ang=30, k='zy'):      # contorno no plano zy (ou outro) com espessura e arestas chanfradas
    p = np.array(pts, float); m = len(p); c = p.mean(0); s = np.sign(x1-x0)
    dentro = lambda d: c + (p-c)*(1-d/np.maximum(np.linalg.norm(p-c, axis=1, keepdims=True), 1e-6)) if d else p
    an = [(x0, ch), (x0+s*ch, 0), (x1-s*ch, 0), (x1, ch)] if ch else [(x0, 0), (x1, 0)]; vs = []
    for x, d in an: q = dentro(d); vs.append(np.c_[np.full(m, x), q[:,1], q[:,0]])
    v = np.vstack(vs); f = list(grelha(len(an), m, fecha_v=True)); poli = np.c_[dentro(ch)].astype(np.float32)
    for t in orelhas(poli): f.append(tuple(t)); f.append(tuple(np.array(t)[::-1]+(len(an)-1)*m))
    if k == 'zy': duro(parte, mat, v, orienta(v, np.array(f), m, len(an)), ang)
def orienta(v, f, m, na):      # as tampas podem vir ao contrario das paredes
    lado = f[:len(f)-2*(m-2)]; ta, tb = f[-2*(m-2)::2], f[-2*(m-2)+1::2]; x = np.sign(v[-1,0]-v[0,0]); fn = lambda q: np.cross(v[q[:,1]]-v[q[:,0]], v[q[:,2]]-v[q[:,0]])[:,0].sum()
    if fn(ta)*x > 0: ta = ta[:, ::-1]
    if fn(tb)*x < 0: tb = tb[:, ::-1]
    if volume(v-v.mean(0), lado) < 0: lado = lado[:, ::-1]
    return np.vstack([lado, ta, tb])
def orelhas(p):
    ix = list(range(len(p))); a = lambda i, j, k: (p[j][0]-p[i][0])*(p[k][1]-p[i][1])-(p[k][0]-p[i][0])*(p[j][1]-p[i][1]); s = np.sign(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in ix)); r = []
    while len(ix) > 3:
        for q in range(len(ix)):
            i, j, k = ix[q-1], ix[q], ix[(q+1)%len(ix)]
            if a(i,j,k)*s <= 1e-12: continue
            if any(a(i,j,o)*s > 0 and a(j,k,o)*s > 0 and a(k,i,o)*s > 0 for o in ix if o not in (i,j,k)): continue
            r.append((i,j,k)); ix.pop(q); break
        else: ix.pop(0)
    r.append(tuple(ix)); return r
def arred(pts, r=.01, n=4):      # cantos redondos num contorno
    p = np.array(pts, float); o = []
    for i in range(len(p)):
        a, b, c = p[i-1], p[i], p[(i+1)%len(p)]; ra = min(r, np.linalg.norm(a-b)*.45, np.linalg.norm(c-b)*.45); A, C = b+nz(a-b)*ra, b+nz(c-b)*ra
        for t in np.linspace(0, 1, n): o.append((1-t)**2*A+2*t*(1-t)*b+t*t*C)
    return np.array(o)
def parafuso(parte, c, r=.006, e=.005, x=1, mat='xf_aco'): girar(parte, mat, [(0,0),(0,r),(e*x,r),(e*x,0)], V(*c), 6)
def tapa_(parte, lista, tex, v, n, uv, f): TX.setdefault((parte, tex), []).append((v, n, uv, f))
def quadro(parte, c, u, w, r):      # autocolante: centro, meia largura, meia altura (vetores) e retangulo no atlas
    c, u, w = map(lambda a: np.array(a, float), (c, u, w)); n = nz(np.cross(u, w)); x0, y0, x1, y1 = np.array(r)/ATL; tapa_(parte, None, 'xf_autocolante', np.array([c-u-w, c+u-w, c+u+w, c-u+w]), np.tile(n, (4,1)), np.array([[x0,y1],[x1,y1],[x1,y0],[x0,y0]]), np.array([[0,1,2],[0,2,3]]))

# ------------------------------------------------------------------ atlas de autocolantes: letras desenhadas aqui
ATL = 1024; F_ = lambda t, i=False: ImageFont.truetype(os.path.join(AQUI, 'letras', 'LiberationSans-BoldItalic.ttf' if i else 'LiberationSans-Bold.ttf'), t)
atlas = Image.new('RGB', (ATL, ATL), (12,12,13)); dr = ImageDraw.Draw(atlas)
def letra(r, t, f, cor, fundo, larg=1.0, esp=0):
    x0, y0, x1, y1 = r; dr.rectangle(r, fill=fundo); b = f.getbbox(t); w = Image.new('L', (b[2]-b[0]+esp*len(t)+8, b[3]-b[1]+8)); q = ImageDraw.Draw(w); x = 4-b[0]
    for ch in t: q.text((x, 4-b[1]), ch, 255, font=f); x += f.getlength(ch)+esp
    k = min((x1-x0)*.94/w.width, (y1-y0)*.90/w.height); w = w.resize((int(w.width*k*larg), int(w.height*k)), Image.LANCZOS); atlas.paste(Image.new('RGB', w.size, cor), ((x0+x1-w.width)//2, (y0+y1-w.height)//2), w)
R_ZUN, R_BRA, R_VEL, R_EMB = (0,0,512,96), (0,100,768,164), (0,512,512,1024), (520,512,1020,812)
letra(R_ZUN, 'ZÜNDAPP', F_(80), (214,206,196), (150,14,16), 1.0, 14); dr.rectangle((3,3,508,92), outline=(196,40,36), width=3)
letra(R_BRA, 'FAMEL-XF17', F_(56), (214,214,210), (16,16,17)); dr.line((12,132,150,132), fill=(200,200,196), width=5); dr.line((618,132,756,132), fill=(200,200,196), width=5)
c = 256; o = 512+256; dr.ellipse((6,518,506,1018), fill=(14,15,17), outline=(150,150,150), width=10)
for i in range(0, 121, 5):
    a = np.radians(135+270*i/120); r0 = 196 if i % 20 == 0 else 208 if i % 10 == 0 else 216; dr.line((c+r0*np.cos(a), o+r0*np.sin(a), c+230*np.cos(a), o+230*np.sin(a)), fill=(232,232,224), width=7 if i % 20 == 0 else 4)
    if i % 20 == 0: t = str(i); f = F_(46); b = f.getbbox(t); dr.text((c+158*np.cos(a)-(b[0]+b[2])/2, o+158*np.sin(a)-(b[1]+b[3])/2), t, (232,232,224), font=f)
dr.text((c-34, o+52), 'km/h', (200,200,190), font=F_(30)); dr.rectangle((c-62, o+100, c+62, o+138), fill=(236,234,226)); dr.text((c-55, o+101), '17 482', (20,20,20), font=F_(33))
# emblema do deposito: oval com um F e duas asas, desenhado a mao
W_ = Image.new('RGBA', (1000,600)); q = ImageDraw.Draw(W_)
for s in (-1,1):
    for i, (y, l) in enumerate([(236,470),(276,430),(316,380),(356,320)]): q.polygon([(500+s*120,y),(500+s*l,y-14+i*4),(500+s*(l-34),y+26),(500+s*120,y+32)], fill=(196,196,190,255), outline=(70,70,70,255))
q.ellipse((330,140,670,460), fill=(206,206,200,255)); q.ellipse((350,160,650,440), fill=(178,142,52,255), outline=(70,56,20,255), width=5); f = F_(230, True); b = f.getbbox('F'); q.text((500-(b[0]+b[2])/2, 300-(b[1]+b[3])/2), 'F', (164,20,18,255), font=f)
EMB = np.asarray(W_.resize((1000,600))).astype(float)/255

def jpg(a, q=92): return cv2.imencode('.jpg', np.clip(a[...,::-1]*255+.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, q])[1].tobytes()
def texto(t, f, esp=0):
    b = f.getbbox(t); w = Image.new('L', (int(f.getlength(t))+esp*len(t)+20, b[3]-b[1]+10)); q = ImageDraw.Draw(w); x = 6
    for ch in t: q.text((x, 5-b[1]), ch, 255, font=f); x += f.getlength(ch)+esp
    return np.asarray(w).astype(float)/255

# ------------------------------------------------------------------ rodas
def roda(parte, lado_travao, larg):
    R0 = .226; g = larg/2; T = [(-g*.62,R0-.006),(-g*.86,R0+.006),(-g*1.0,R0+.026),(-g*.98,R0+.040),(-g*.80,RAIO-.010),(-g*.52,RAIO-.0025)]
    rasgos = [(-g*.40,RAIO-.001),(-g*.36,RAIO-.0055),(-g*.28,RAIO-.0055),(-g*.24,RAIO-.0003),(-g*.06,RAIO),(-g*.03,RAIO-.005)]; T = T+rasgos; T = T+[(-x,r) for x, r in T[::-1]]; girar(parte, 'xf_pneu', T, n=72, fechado=True, ang=50)
    J = [(-g*.60,R0+.004),(-g*.66,R0+.001),(-g*.62,R0-.006),(-g*.36,R0-.010),(-g*.28,R0-.021),(0,R0-.024)]; J = J+[(-x,r) for x, r in J[-2::-1]]; girar(parte, 'xf_cromado', J, n=72, ang=60)
    # cubo com o tambor do travao: abas, corpo e prato
    s = lado_travao; girar(parte, 'xf_aluminio', [(-s*.052,.0),(-s*.052,.030),(-s*.046,.034),(-s*.044,.052),(-s*.040,.052),(-s*.036,.036),(-s*.004,.040),(s*.004,.066),(s*.010,.070),(s*.014,.070),(s*.016,.067),(s*.020,.070),(s*.024,.070),(s*.026,.067),(s*.030,.070),(s*.036,.070)], n=48)
    for k in range(18):
        for lado_, rc, xc in ((-s,.050,.042),(s,.068,.033)):
            a = 2*np.pi*(k+(0 if lado_ < 0 else .5))/18; b = a + (.62 if k % 2 else -.62)*(1 if lado_ < 0 else .72); p0 = V(lado_*xc, rc*np.cos(a), rc*np.sin(a)); p1 = V(lado_*.004, (R0-.022)*np.cos(b), (R0-.022)*np.sin(b)); tubo(parte, 'xf_raio', [p0, p1], .0016, 5); tubo(parte, 'xf_raio', [p0+(p1-p0)*.92, p1], .0027, 5)
    for h in (.7, -.7): tubo(parte, 'xf_borracha', [V(0,(R0-.022)*np.cos(h),(R0-.022)*np.sin(h)), V(0,(R0-.052)*np.cos(h),(R0-.052)*np.sin(h))], .004, 6)
    return s
roda('roda_f', -1, .068); roda('roda_t', -1, .074)
girar('roda_t', 'xf_corrente', [(.046,.040),(.046,.090),(.052,.090),(.052,.040)], n=40)      # roda dentada
for i in range(40): a = 2*np.pi*i/40; bloco('roda_t', 'xf_corrente', V(.049,.092*np.cos(a),.092*np.sin(a)), (.005,.008,.007), .5, rot((1,0,0), a), (4,6))

# ------------------------------------------------------------------ forquilha: bainhas, tubos, guarda-lamas da frente
for x in (-.088,.088):
    s = np.sign(x); P = lambda t, dz=0.: perna(t, x)+ATRAS*dz
    loft('garfo', 'xf_aluminio', [pil.anel(P(t), D, r, r, k=20) for t, r in ((-.045,.010),(-.040,.017),(-.02,.021),(.03,.0225),(.10,.0205),(.255,.0205),(.268,.0235),(.292,.0235),(.296,.020))])
    loft('garfo', 'xf_borracha', [pil.anel(P(t), D, r, r, k=18) for t, r in ((.292,.0225),(.298,.0255),(.306,.0225),(.314,.0245),(.322,.021),(.330,.0215),(.336,.0165))]); tubo('frente', 'xf_cromado', [P(.22), P(.665)], .0150, 18)
    parafuso('garfo', EF+V(x+s*.021,0,0), .012, .008, s); bloco('garfo', 'xf_aluminio', P(.0)+V(0,-.004,0), (.034,.050,.040), .55, n=(8,14))
tubo('garfo', 'xf_aco', [EF-V(.112,0,0), EF+V(.112,0,0)], .0075, 12)
girar('garfo', 'xf_aluminio', [(-.066,.0),(-.066,.022),(-.061,.026),(-.058,.048),(-.053,.052),(-.052,.063),(-.046,.068),(-.037,.069),(-.037,0)], EF, 40); tubo('garfo', 'xf_aco', [EF+V(-.064,.030,.030), EF+V(-.071,.045,.052), EF+V(-.071,.030,.090)], .0045, 8); tubo('garfo', 'xf_aco', [EF+V(-.060,-.02,.05), P(.12)*V(-1,1,1)+V(.0,0,0)], .005, 8)
def guarda_lamas(parte, c, r, a0, a1, larg, mat='xf_cromado', fundo=.020, n=46):      # angulos a partir do topo, positivos para tras
    A = np.radians(np.linspace(a0, a1, n)); X = np.linspace(-1, 1, 15); ex, inr = [], []
    for i, a in enumerate(A):
        u = V(0,np.cos(a),np.sin(a)); k = min(i, n-1-i)/6; w = larg/2*(1 - .55*max(0, 1-k)**2.2); arco = 1-np.abs(X)**2.6
        ex.append([c+V(x*w,0,0)+u*(r+fundo*q+.004*np.exp(-(x/.16)**2)) for x, q in zip(X, arco)]); inr.append([c+V(x*w*.97,0,0)+u*(r-.0025+fundo*q) for x, q in zip(X, arco)])
    G = np.array([list(e)+list(i_)[::-1] for e, i_ in zip(ex, inr)]); loft(parte, mat, G, tapa=True)
guarda_lamas('garfo', EF, RAIO+.016, -34, 118, .098)
for a, b in ((-24,.0),(100,.0)):      # escoras do guarda-lamas
    u = V(0,np.cos(np.radians(a)),np.sin(np.radians(a)))
    if a > 0: tubo('garfo', 'xf_cromado', suave([EF+V(-.100,0,.008), EF+u*.20+V(-.092,0,0), EF+u*(RAIO+.012)+V(-.060,0,0), EF+u*(RAIO+.040)+V(0,0,0), EF+u*(RAIO+.012)+V(.060,0,0), EF+u*.20+V(.092,0,0), EF+V(.100,0,.008)], 5), .0048, 8)
    else: tubo('garfo', 'xf_cromado', suave([perna(.235,-.088)+V(0,0,-.018), perna(.30,-.082)-ATRAS*.075, EF+u*(RAIO+.044)+V(-.045,0,0), EF+u*(RAIO+.052), EF+u*(RAIO+.044)+V(.045,0,0), perna(.30,.082)-ATRAS*.075, perna(.235,.088)+V(0,0,-.018)], 6), .0062, 10)
# mesas, coluna, farol, conta-quilometros, guiador
for t, e in ((.500,.022),(.645,.020)):
    q = np.array([(-.115,.010),(-.112,.026),(-.088,.030),(-.050,.026),(0,.076),(.050,.026),(.088,.030),(.112,.026),(.115,.010),(.112,-.018),(.088,-.028),(.04,-.018),(-.04,-.018),(-.088,-.028),(-.112,-.018)]); q = arred(q, .012, 3)
    lo = [[EF+D*(t+h)+V(a*k,0,0)+ATRAS*(b*k) for a, b in q] for h, k in ((-e/2,.97),(-e/2+.003,1),(e/2-.003,1),(e/2,.97))]; v = np.array(lo).reshape(-1,3); f = list(grelha(4, len(q), fecha_v=True)); m = len(q); w = orelhas(q.astype(np.float32)); ta = np.array(w); lados = np.array(f)
    if volume(v-v.mean(0), lados) < 0: lados = lados[:, ::-1]
    nn = np.cross(v[ta[0][1]]-v[ta[0][0]], v[ta[0][2]]-v[ta[0][0]])@D; ta = ta if nn < 0 else ta[:, ::-1]; n_, vv, ff = partir(v, np.vstack([lados, ta, ta[:, ::-1]+3*m]), 30); add('frente', 'xf_aluminio', vv, n_, ff)
for x in (-.088,.088): loft('frente', 'xf_cromado', [pil.anel(perna(t,x), D, r, r, k=14) for t, r in ((.655,.0165),(.672,.0165),(.676,.010),(.6765,.002))])
TOPO = EF+D*.655; loft('frente', 'xf_cromado', [pil.anel(TOPO+ATRAS*.045+D*h, D, r, r, k=20) for h, r in ((.0,.024),(.008,.024),(.011,.017),(.022,.017))])
G0 = EF+D*.690+ATRAS*.036
for x in (-.040,.040): loft('frente', 'xf_aluminio', [pil.anel(G0+V(x,0,0)+D*h, D, .015, .020, V(1,0,0), 16, .6) for h in (-.045,-.004,.016,.020)])
gui = [G0, G0+V(.080,0,0), G0+V(.125,.018,.012), G0+V(.205,.092,.042), G0+V(.245,.112,.062)]; FIM = G0+V(.355,.102,.150)
for s in (-1,1):
    e_ = V(s,1,1); tubo('frente', 'xf_cromado', suave([p*e_ for p in gui]+[FIM*e_], 7), .0110, 14); a, b = gui[-1]*e_, FIM*e_; u = nz(b-a); L = np.linalg.norm(b-a)
    for k in range(4): bloco('frente', 'xf_plastico', a+u*(.012+k*.006), (.020,.034,.046), .5, pil.rot_entre(V(1,0,0), u), (8,12)) if k == 0 else None
    loft('frente', 'xf_borracha', [pil.anel(b-u*h, u, r, r, k=18) for h, r in ((-.002,.008),(-.001,.0185),(.004,.0195),(.010,.0165),(.105,.0160),(.110,.0195),(.116,.0195),(.118,.010))])
    for k in range(9):      # losangos do punho
        for sg in (-1,1): pts = []; ei = pil.anel(b-u*.0, u, 1, 1, k=16)-b; pts = [b-u*(.012+.092*j/10)+ei[(2*k+sg*j) % 16]*.0163 for j in range(11)]; tubo('frente', 'xf_borracha', pts, .0013, 4)
    fr = nz(np.cross(V(0,1,0), u)*-s); m = a+u*.030; tubo('frente', 'xf_plastico' if s < 0 else 'xf_aluminio', suave([m+fr*.018, m+fr*.046+u*.012, m+fr*.060+u*.055-V(0,.006,0), m+fr*.054+u*.125-V(0,.012,0)], 5), [.0075,.0065,.0055,.0065], 8)      # manetes
    tubo('frente', 'xf_borracha', suave([m+fr*.03, m+fr*.07-V(0,.01,0)-u*.03, EF+D*.60+V(s*.075,0,0)-ATRAS*.06, EF+D*.50+V(s*.05,0,0)+ATRAS*.02, EF+D*.40+V(s*.04,0,0)+ATRAS*.05], 7), .0034, 6)
for s in (-1,1): tubo('frente', 'xf_aluminio', [perna(.555,s*.088), perna(.555,s*.106)], .008, 8)
FO = EF+D*.590-ATRAS*.135; FE = nz(V(0,-.05,-1)); fa = lambda q: (lambda h, r: pil.anel(FO+FE*h, FE, r, r, V(1,0,0), 40))(*q)
loft('frente', 'xf_preto', [fa(q) for q in ((-.098,.002),(-.096,.022),(-.088,.042),(-.070,.060),(-.042,.074),(-.008,.081),(.018,.082),(.020,.080))]); loft('frente', 'xf_cromado', [fa(q) for q in ((.014,.083),(.017,.0865),(.028,.0865),(.036,.082),(.036,.076),(.030,.075))], tapa=False); loft('frente', 'luz_medios', [fa(q) for q in ((.028,.077),(.034,.074),(.042,.058),(.047,.034),(.0485,.002))])
loft('frente', 'xf_cromado', [fa(q) for q in ((-.012,.0835),(.014,.084))], tapa=False)
for s in (-1,1): tubo('frente', 'xf_aluminio', [perna(.565,s*.088), FO+V(s*.088,0,.0)], [.011,.008], 10); parafuso('frente', FO+V(s*.086,0,0), .010, .008, s)
VO = G0+V(0,.052,-.055); VE = nz(V(0,.80,.60)); ve = lambda q: pil.anel(VO+VE*q[0], VE, q[1], q[1], V(1,0,0), 32)
loft('frente', 'xf_plastico', [ve(q) for q in ((-.060,.010),(-.058,.034),(-.050,.041),(.010,.043),(.014,.043),(.016,.040),(.011,.038))]); tubo('ponteiro', 'xf_ponteiro', [V(.707,0,-.707)*.007, V(-.707,0,.707)*.030], [.0016,.0011], 6); girar('ponteiro', 'xf_preto', [(0,0),(0,.0045),(.003,.004),(.003,0)], V(0,-.001,0), 14, eixo=V(0,1,0)); quadro('frente', VO+VE*.0125, V(.0385,0,0), np.cross(VE, V(1,0,0))*.0385, R_VEL)
tubo('frente', 'xf_aluminio', [VO-VE*.055, TOPO+ATRAS*.0], .009, 8)
# espelho do lado esquerdo, como na fotografia
m = gui[-1]*V(-1,1,1)+V(-.006,.016,-.002); EM = m+V(-.020,.105,-.030); tubo('frente', 'xf_plastico', suave([m, m+V(.006,.045,-.026), EM+V(0,-.01,-.012)], 5), .0048, 8); eN = nz(V(.10,.10,1)); loft('frente', 'xf_plastico', [pil.anel(EM+eN*h, eN, r, r, V(1,0,0), 26) for h, r in ((-.016,.006),(-.014,.030),(-.006,.044),(.004,.046),(.005,.043))]); loft('frente', 'xf_espelho', [pil.anel(EM+eN*h, eN, r, r, V(1,0,0), 26) for h, r in ((.004,.043),(.0055,.040),(.0058,.001))])

CB_ = V(-.052,.492,.060)
# ------------------------------------------------------------------ deposito: seccoes ao longo de z, com a pintura desenhada ponto a ponto
Z_ = [-.325,-.318,-.300,-.262,-.200,-.120,-.040,.040,.110,.160,.188,.200]; TOPO_ = [.838,.853,.866,.878,.886,.886,.876,.856,.828,.803,.784,.765]; BAIXO = [.798,.780,.763,.742,.718,.692,.669,.650,.638,.636,.646,.684]; LARG = [.020,.040,.056,.076,.100,.121,.131,.130,.120,.106,.088,.052]
nz_, na = 60, 72; s_ = np.linspace(0, 1, nz_); ZZ = np.interp(s_, np.linspace(0,1,len(Z_)), Z_); mac = lambda q: np.interp(ZZ, Z_, q); sua = lambda a: np.convolve(np.pad(a, 3, 'edge'), np.ones(7)/7, 'valid'); TT, BB, LL = sua(mac(TOPO_)), sua(mac(BAIXO)), sua(mac(LARG))
def anel_t(i, k=1.0):      # angulo 0 em cima, a crescer para a direita; mais largo em baixo do que em cima
    a = np.linspace(0, 2*np.pi, na+1); y = np.cos(a); x = np.sin(a); e = .74; sx = np.sign(x)*np.abs(x)**e; sy = np.sign(y)*np.abs(y)**np.where(y < 0, .66, .82); h = (TT[i]-BB[i])/2; w = LL[i]*(1-.13*sy-.08*np.maximum(sy, 0)**2)
    return np.c_[sx*w, (TT[i]+BB[i])/2+sy*h, np.full(na+1, ZZ[i])]
G = np.array([anel_t(i) for i in range(nz_)]); v = G.reshape(-1,3); f = grelha(nz_, na+1)
if volume(v-v.mean(0), f) < 0: f = f[:, ::-1]
_, w = np.unique(np.round(v, 5), axis=0, return_inverse=True); w = w.ravel(); u_ = np.zeros((w.max()+1,3)); u_[w] = v; n = normais(u_, w[f])[w]; uv = np.stack([np.repeat(s_, na+1), np.tile(np.linspace(0,1,na+1), nz_)], 1); tapa_('exterior', None, 'xf_tanque', v, n, uv, f)
for i in (0, nz_-1): solido_ = np.vstack([G[i,:-1], G[i,:-1].mean(0)]); add('exterior', 'xf_vermelho', solido_, np.tile(V(0,0,-1 if i == 0 else 1), (na+1,1)), np.array([(j, (j+1) % na, na) if i else ((j+1) % na, j, na) for j in range(na)]))
PAINEL = np.array([(-.175,.846),(-.150,.850),(.030,.808),(.135,.735),(.140,.705),(.115,.684),(-.030,.722),(-.105,.752),(-.150,.785)])      # persiana preta, em (z, y)
def dist_poli(q, P):      # distancia com sinal: negativa por dentro
    d = np.full(q.shape[0], 9.); dentro = np.zeros(q.shape[0], bool)
    for i in range(len(P)):
        a, b = P[i], P[(i+1) % len(P)]; e = b-a; t = np.clip(((q-a)@e)/(e@e), 0, 1); d = np.minimum(d, np.linalg.norm(q-a-np.outer(t,e), axis=1)); c = ((a[1] > q[:,1]) != (b[1] > q[:,1])) & (q[:,0] < (b[0]-a[0])*(q[:,1]-a[1])/(b[1]-a[1]+1e-12)+a[0]); dentro ^= c
    return np.where(dentro, -d, d)
def tex_tanque(W=2048, H=1536):
    g = cv2.resize(G.astype(np.float32), None, fx=1, fy=1); mx, my = np.meshgrid((np.arange(W)+.5)/W*(nz_-1), (np.arange(H)+.5)/H*na); P = np.stack([cv2.remap(g[...,k].T, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR) for k in range(3)], -1).reshape(-1,3).astype(float)
    x, y, z = P.T; ax = np.abs(x); i = (P[:,2]-ZZ[0])/(ZZ[-1]-ZZ[0]); meio = np.interp(z, ZZ, (TT+BB)/2); cima = y > meio; VM = V(.735,.035,.045); PR = V(.030,.030,.033); c = np.tile(VM, (len(P),1)); m_ = lambda d, e=.0006: np.clip(.5-d/e, 0, 1)[:,None]
    def poe(m, cor): nonlocal c; c = c*(1-m)+cor*m
    lt = .052+.012*np.clip((z+.2)/.4, 0, 1); poe(m_(ax-lt)*cima[:,None], PR); poe(m_(np.abs(ax-lt-.011)-.0032)*cima[:,None], PR)
    zy = np.c_[z, y]; dp = dist_poli(zy, PAINEL); lado = (ax > .03)[:,None]; poe(m_(dp-.006)*lado, PR*.75); poe(m_(np.abs(dp-.0045)-.0012)*lado, V(.13,.13,.135))
    # faixa preta em baixo com o nome: linha inclinada paralela ao fundo do deposito
    A, B = V(-.300,.800), V(-.048,.716); d_ = nz(B-A); nn = V(-d_[1], d_[0]); u = (zy-A)@d_; h = (zy-A)@nn; Lf = np.linalg.norm(B-A); poe(m_(np.maximum(np.abs(h)-.0105, np.maximum(-u, u-Lf)))*lado*(dp > .008)[:,None], PR)
    T = texto('FAMEL XF-17 SUPER', F_(120), 6); a_, b_ = .040, Lf-.030; al = (b_-a_)*T.shape[0]/T.shape[1]; al = min(al, .0140)
    for s in (-1,1):      # letras: da frente para tras a esquerda, de tras para a frente a direita
        uu = (u-a_)/(b_-a_) if s < 0 else (b_-u)/(b_-a_); vv = .5-h/al; k = cv2.remap(T.astype(np.float32), (uu*T.shape[1]).astype(np.float32).reshape(H,W), (vv*T.shape[0]).astype(np.float32).reshape(H,W), cv2.INTER_AREA if 0 else cv2.INTER_LINEAR, borderValue=0).reshape(-1); poe((k*(x*s > .02))[:,None], V(.93,.93,.91))
        uu = ((zy-V(-.236,.822))@d_); hh = ((zy-V(-.236,.822))@nn); uu = uu if s < 0 else -uu; e = np.stack([cv2.remap(EMB[...,q].astype(np.float32), ((uu/.088+.5)*1000).astype(np.float32).reshape(H,W), ((.5-hh/.053)*600).astype(np.float32).reshape(H,W), cv2.INTER_LINEAR, borderValue=0).reshape(-1) for q in range(4)], 1); k = e[:,3]*(x*s > .02); poe(k[:,None], e[:,:3])
    for a0, b0 in ((A+d_*.004, A+d_*.034), (A+d_*(Lf-.026), A+d_*(Lf-.002))): poe(m_(np.maximum(np.abs(h)-.0009, np.maximum((A-a0)@d_*-1-u, u-(b0-A)@d_)))*lado, V(.93,.93,.91))
    return jpg(c.reshape(H,W,3), 90)
# laminas da persiana, em relevo
def na_pele(z, y, s, alt=0.):      # ponto da pele do deposito com este z e y
    i = np.interp(z, ZZ, np.arange(nz_)); i0 = int(min(i, nz_-2)); q = G[i0]*(1-(i-i0))+G[i0+1]*(i-i0); m = q[:,0] >= 0; q = q[m][:37]; o = np.argsort(q[:,1]); return V(s*(np.interp(y, q[o,1], q[o,0])+alt), y, z)
for s in (-1,1):
    for k in range(9):
        t = (k+.6)/9.3; a = V(-.168+.050*t, .842-.108*t); b = V(.012+.125*min(t*1.9, 1)-.03*max(t-.55,0), .812-.115*t); pts = []
        for r in np.linspace(0, 1, 16):
            q = a+(b-a)*r
            if dist_poli(q[None], PAINEL)[0] < -.004: pts.append(na_pele(q[0], q[1], s, .0015))
        if len(pts) > 3: tubo('exterior', 'xf_plastico', pts, .0032, 6)
girar('exterior', 'xf_plastico', [(-.012,0),(-.012,.030),(.004,.032),(.012,.032),(.016,.027),(.017,0)], V(0,.890,-.105), 24, eixo=nz(V(0,1,.06)))      # tampao com seis abas
for k in range(6): a = np.pi*k/3; bloco('exterior', 'xf_plastico', V(.034*np.cos(a),.896,-.105+.034*np.sin(a)), (.018,.014,.022), .5, rot((0,1,0), -a), (8,10))
tubo('exterior', 'xf_borracha', suave([V(-.03,.650,.07), V(-.052,.60,.105), V(-.058,.53,.085), CB_], 5), .0035, 6)

# ------------------------------------------------------------------ banco: comprido, com as costuras, friso cromado e cinta
zb = [.128,.140,.165,.210,.290,.380,.470,.550,.620,.680,.705,.714]; tb = [.832,.846,.843,.812,.778,.770,.776,.790,.812,.822,.808,.770]; bb = [.800,.760,.728,.702,.690,.688,.690,.694,.702,.722,.742,.762]; lb = [.030,.062,.086,.104,.118,.123,.123,.121,.115,.102,.080,.050]
Zb = np.linspace(.128,.714,64); q3 = lambda a: np.convolve(np.pad(np.interp(Zb, zb, a), 2, 'edge'), np.ones(5)/5, 'valid'); tb_, bb_, lb_ = q3(tb), q3(bb), q3(lb); an = []
for i, z in enumerate(Zb):
    a = np.linspace(0, 2*np.pi, 48, endpoint=False); y, x = np.cos(a), np.sin(a); h = (tb_[i]-bb_[i])/2; sy = np.sign(y)*np.abs(y)**.62; sx = np.sign(x)*np.abs(x)**.62; X_ = sx*lb_[i]*(1-.10*np.maximum(sy,0)); pq = .0035*np.cos(z*2*np.pi/.040)**8*(sy > .55)*(np.abs(sx) < .80)*(.23 < z < .62); vinco = .005*np.exp(-((np.abs(X_)-lb_[i]*.76)/.004)**2)*(sy > .5)
    an.append(np.c_[X_, (tb_[i]+bb_[i])/2+sy*h-pq-vinco, np.full(48, z)])
loft('exterior', 'xf_banco', an)
for s in (-1,1): tubo('exterior', 'xf_cromado', [V(s*(np.interp(z, Zb, lb_)+.001), np.interp(z, Zb, bb_)+.018, z) for z in np.linspace(.180,.690,26)], .0048, 8)
cz_ = .400; i = np.argmin(abs(Zb-cz_)); loft('exterior', 'xf_preto', [np.array(an[i])*V(1,1,0)+V(0,0,cz_+dz)+nz((np.array(an[i])-V(0,.73,Zb[i]))*V(1,1,0))*e for dz, e in ((-.015,0),(-.014,.004),(.014,.004),(.015,0))], tapa=False)
bloco('exterior', 'xf_plastico', V(0,.690,.44), (.19,.022,.50), .4, n=(8,16))

# ------------------------------------------------------------------ quadro
q = COL; T_ = lambda pts, r, mat='xf_quadro', k=8, l=12: tubo('exterior', mat, suave(pts, k) if len(pts) > 2 else pts, r, l)
loft('exterior', 'xf_quadro', [pil.anel(COL+D*h, D, r, r, k=20) for h, r in ((.024,.024),(.026,.027),(.034,.027),(.036,.0245),(.094,.0245),(.096,.027),(.112,.027),(.114,.024))])
T_([COL+D*.09+V(0,0,.02), V(0,.735,-.16), V(0,.700,.05), V(0,.660,.20), V(0,.640,.34)], .0190); T_([COL+D*.035+V(0,0,.012), V(0,.60,-.262), V(0,.42,-.190), V(0,.265,-.120)], .0165)
for s in (-1,1):
    T_([V(0,.640,.28), V(s*.05,.662,.33), V(s*.088,.672,.40), V(s*.096,.676,.55), V(s*.090,.690,.70)], .0110); T_([V(s*.072,.672,.36), V(s*.070,.55,.250), V(s*.066,.40,.185), V(s*.058,.28,.150)], .0130); T_([V(0,.265,-.120), V(s*.05,.232,-.085), V(s*.062,.226,.03), V(s*.060,.245,.13), V(s*.058,.300,.155)], .0120)
    T_([V(s*.082,.560,.262), V(s*.096,.610,.36), V(s*.106,.668,.440)], .0100)      # apoio do amortecedor
# guarda da frente: chapa creme com aberturas e painel preto por tras
a0, a1 = V(0,.640,-.292), V(0,.318,-.168); dz_ = nz(a1-a0); nf = nz(np.cross(dz_, V(1,0,0))); nf = nf if nf[2] < 0 else -nf; L = np.linalg.norm(a1-a0)
bloco('exterior', 'xf_creme', (a0+a1)/2+nf*.006, (.150,L,.010), .30, np.c_[V(1,0,0), -dz_, np.cross(V(1,0,0), -dz_)], (12,28))
for k in range(12): c_ = a0+dz_*(L*(k+.7)/12.6)+nf*.013; bloco('exterior', 'xf_creme', c_, (.146,.008,.022), .55, np.c_[V(1,0,0), -dz_, np.cross(V(1,0,0), -dz_)] @ rot((1,0,0), .45), (6,14))
for s in (-1,1): prisma('exterior', 'xf_plastico', arred([(-.250,.640),(-.215,.655),(-.150,.560),(-.115,.420),(-.120,.330),(-.155,.330)], .012), s*.070, s*.062, .002)

# ------------------------------------------------------------------ motor: carter prateado com a placa vermelha, cilindro preto de alhetas inclinado para a frente
CI = np.radians(24); CD = V(0,np.cos(CI),-np.sin(CI)); CF = V(0,np.sin(CI),np.cos(CI)); BC = V(0,.400,-.055); Mc = np.c_[V(1,0,0), CD, np.cross(V(1,0,0), CD)]
car = arred([(-.150,.300),(-.140,.372),(-.100,.408),(.020,.420),(.120,.410),(.165,.372),(.172,.300),(.140,.250),(.020,.236),(-.110,.246)], .030, 5); prisma('exterior', 'xf_carter', car, -.072, .072, .006)
tampa = arred([(-.158,.302),(-.150,.366),(-.108,.396),(.010,.400),(.128,.392),(.160,.360),(.158,.290),(.110,.262),(-.070,.250),(-.138,.264)], .028, 5); prisma('exterior', 'xf_carter', tampa, -.070, -.104, .007); prisma('exterior', 'xf_carter', arred([(-.140,.298),(-.120,.365),(-.02,.385),(.07,.372),(.10,.31),(.06,.262),(-.08,.255)], .035, 5), .070, .108, .010)
quadro('exterior', V(-.1052,.316,-.035), V(0,-.004,.086), V(0,.0165,.0008), R_ZUN); quadro('exterior', V(.1090,.318,-.022), V(0,0,-.056), V(0,.0125,0), R_ZUN)
for z, y in ((-.115,.372),(.115,.370),(-.110,.276),(.112,.284),(.02,.386)): parafuso('exterior', V(-.104,y,z), .0055, .004, -1)
for k in range(11):      # alhetas: chapas de cantos redondos, mais largas a meio
    h = .034+k*.0160; w_ = .160+(.014 if k > 5 else 0); bloco('exterior', 'xf_motor', BC+CD*h, (w_,.0056,.152+(.014 if k > 5 else 0)), .30, Mc, (4,28))
bloco('exterior', 'xf_motor', BC+CD*.100, (.110,.21,.104), .5, Mc, (8,20)); bloco('exterior', 'xf_motor', BC+CD*.212, (.156,.022,.148), .4, Mc, (6,24))
for s in (-1,1):
    for t in (-1,1): p_ = BC+CD*.219+V(s*.044,0,0)+CF*(t*.038); tubo('exterior', 'xf_aco', [p_, p_+CD*.014], .0065, 6)
for k in range(-3,4): bloco('exterior', 'xf_motor', BC+CD*.226+V(k*.021,0,0), (.004,.020,.134), .4, Mc, (4,14))
VL = BC+CD*.224; tubo('exterior', 'xf_aco', [VL, VL+CD*.022], .009, 6); tubo('exterior', 'xf_borracha', suave([VL+CD*.018, VL+CD*.034, VL+CD*.036+V(.02,.0,.05), V(.03,.655,.02)], 6), .0065, 8)
# carburador e filtro redondo, do lado esquerdo
CB = V(-.042,.492,.052); tubo('exterior', 'xf_carter', [BC+CD*.085+CF*.045+V(-.02,0,0), CB], .017, 14); tubo('exterior', 'xf_carter', [CB+V(0,-.036,0), CB+V(0,.040,0)], [.020,.020,.017], 16); tubo('exterior', 'xf_carter', [CB+V(0,.040,0), CB+V(0,.052,0)], .012, 8); tubo('exterior', 'xf_carter', [CB, CB+V(-.022,.0,.050)], .018, 14)
FD = nz(V(-.35,.02,1)); girar('exterior', 'xf_plastico', [(-.004,0),(-.004,.040),(.004,.046),(.038,.046),(.046,.040),(.047,.026),(.043,.022),(.043,0)], CB+FD*.046, 30, eixo=FD)
for k in range(8): a = 2*np.pi*k/8; E1 = nz(np.cross(FD, V(0,1,0))); E2 = np.cross(E1, FD); tubo('exterior', 'xf_borracha', [CB+FD*.094+(E1*np.cos(a)+E2*np.sin(a))*.028, CB+FD*.094+(E1*np.cos(a)+E2*np.sin(a))*.038], .003, 6)
# escape: sai a frente do cilindro, passa por baixo do lado direito e acaba no silenciador
EC_ = BC+CD*.060-CF*.040; T_([EC_, EC_-CF*.045+V(.012,.006,0), V(.050,.400,-.205), V(.088,.300,-.170), V(.112,.236,-.090), V(.122,.222,.03), V(.126,.228,.16)], .0155, 'xf_cromado', 9, 16); T_([EC_-CF*.004, EC_-CF*.022], .023, 'xf_motor')
eS = nz(V(.10,.12,1)); S0 = V(.126,.228,.15); loft('exterior', 'xf_cromado', [pil.anel(S0+eS*h, eS, r, r, k=24) for h, r in ((0,.0155),(.01,.018),(.09,.036),(.12,.0385),(.50,.0385),(.515,.036),(.57,.014),(.62,.0125),(.62,.009),(.58,.009))]); loft('exterior', 'xf_motor', [pil.anel(S0+eS*h, eS, .0405, .0405, k=24) for h in (.30,.318)], tapa=False); ESC = S0+eS*.63
# pedais, poisa-pes, descanso, corrente
T_([V(-.104,.318,.128), V(-.128,.330,.124), V(-.136,.400,.105), V(-.140,.470,.085)], [.010,.008,.0075,.0085], 'xf_aluminio', 5); T_([V(-.128,.468,.086), V(-.178,.480,.088)], .0115, 'xf_borracha')      # pedal de arranque
T_([V(-.106,.262,.060), V(-.128,.255,.045), V(-.132,.246,-.050), V(-.134,.262,-.095)], .0062, 'xf_aco', 5); T_([V(-.122,.264,-.097), V(-.166,.264,-.097)], .0095, 'xf_borracha')      # mudancas
T_([V(.100,.250,.070), V(.150,.248,.040), V(.156,.250,-.050)], .0068, 'xf_aco', 5); bloco('exterior', 'xf_borracha', V(.156,.256,-.068), (.040,.012,.050), .4)      # travao de tras
T_([V(-.170,.232,.075), V(.170,.232,.075)], .0085, 'xf_ferro')
for s in (-1,1):
    b = V(s*.205,.234,.075); tubo('exterior', 'xf_borracha', [b-V(s*.045,0,0), b+V(s*.045,0,0)], .0150, 12)
    for k in range(7): girar('exterior', 'xf_borracha', [(-.002,.012),(-.002,.0172),(.002,.0172),(.002,.012)], b+V(s*(-.036+k*.012),0,0), 12)
bloco('exterior', 'xf_carter', V(.062,.335,.140), (.040,.130,.120), .5)
for y0, y1 in ((.378,.376),(.286,.204)): T_([V(.049,y0-.012,.150), V(.049,y1,ET[2])], .0050, 'xf_corrente', 1, 6)
# descanso central, so com a mota parada
for s in (-1,1): tubo('descanso', 'xf_ferro', suave([V(s*.045,.235,.130), V(s*.075,.130,.150), V(s*.115,.018,.168)], 5), [.012,.011,.012], 10); bloco('descanso', 'xf_ferro', V(s*.120,.008,.180), (.050,.014,.060), .5)
tubo('descanso', 'xf_ferro', [V(-.082,.105,.153), V(.082,.105,.153)], .009, 8); tubo('descanso', 'xf_ferro', suave([V(-.090,.085,.155), V(-.120,.080,.19), V(-.150,.090,.215)], 4), .007, 8)

# ------------------------------------------------------------------ tampas laterais vermelhas, guarda-lamas de tras, farolim, piscas
LAT = arred([(.185,.655),(.385,.640),(.330,.560),(.262,.470),(.205,.425),(.182,.430)], .016, 4)
def tampa_lateral(s):
    p = LAT; m = len(p); c_ = p.mean(0); an_ = []
    for x, k in ((.070,1.),(.086,1.),(.091,.97),(.093,.90),(.094,.55)): q = c_+(p-c_)*k; an_.append(np.c_[np.full(m, s*x), q[:,1], q[:,0]])
    v = np.vstack(an_+[V(s*.094,c_[1],c_[0])[None]]); f = list(grelha(5, m, fecha_v=True))+[(4*m+j, 4*m+(j+1) % m, 5*m) for j in range(m)]; f = np.array(f)
    if (np.cross(v[f[-1][1]]-v[f[-1][0]], v[f[-1][2]]-v[f[-1][0]])[0])*s < 0: f = f[:, ::-1]
    n, vv, ff = partir(v, f, 35); add('exterior', 'xf_vermelho', vv, n, ff)
    for y0, y1, z0, z1 in ((.628,.565,.196,.352),(.545,.532,.196,.312),(.512,.502,.196,.292)): corta = lambda y: np.interp(y, [.47,.56,.64], [.262,.330,.385])-.014; prisma('exterior', 'xf_preto', [(z0,y0),(corta(y0),y0),(corta(y1),y1),(z0,y1)], s*.0935, s*.0952)
    girar('exterior', 'xf_plastico', [(0,0),(0,.013),(s*.008,.012),(s*.009,0)], V(s*.0945,.592,.295), 14)
for s in (-1,1): tampa_lateral(s)
bloco('exterior', 'xf_plastico', V(0,.54,.270), (.130,.200,.130), .4)
guarda_lamas('exterior', ET+V(0,.055,-.005), RAIO+.018, -74, 74, .118, 'xf_cromado', .024)
u = V(0,np.cos(np.radians(62)),np.sin(np.radians(62))); FT = ET+V(0,.055,0)+u*(RAIO+.075); bloco('exterior', 'xf_plastico', FT-V(0,-.004,.020), (.100,.075,.050), .5); bloco('exterior', 'luz_travao' if 0 else 'luz_presenca', FT+V(0,.004,.014), (.092,.066,.040), .45)
T_([V(-.100,.686,.560), V(-.112,.712,.700), V(-.09,.735,.775), V(0,.738,.790), V(.09,.735,.775), V(.112,.712,.700), V(.100,.686,.560)], .0075, 'xf_cromado', 6)      # pega de tras

# ------------------------------------------------------------------ braco de tras em chapa prateada, amortecedores de mola a vista
dB = nz(ET-PIVO); nB = np.cross(V(1,0,0), dB); LB = np.linalg.norm(ET-PIVO); Mb = np.c_[V(1,0,0), -nB, dB]
for s in (-1,1):
    pts = arred([(-.030,.024),(.060,.036),(LB-.040,.028),(LB+.045,.022),(LB+.045,-.022),(LB-.040,-.028),(.060,-.036),(-.030,-.024)], .012, 3); v = [PIVO+dB*a-nB*b for a, b in pts]; prisma('braco', 'xf_aluminio', [(p[2],p[1]) for p in v], s*.074, s*.098, .003)
    quadro('braco', PIVO+dB*.190+V(s*.0984,0,0)-nB*.004, dB*(.098 if s < 0 else -.098), -nB*.0085, R_BRA); parafuso('braco', PIVO+V(s*.098,0,0), .014, .009, s); parafuso('braco', ET+V(s*.098,0,0), .013, .012, s)
    tubo('braco', 'xf_ferro', [PIVO+dB*.30+V(s*.10,-.030,0), PIVO+dB*.30+V(s*.155,-.034,0)], .007, 8); tubo('braco', 'xf_borracha', [PIVO+dB*.30+V(s*.110,-.034,0), PIVO+dB*.30+V(s*.190,-.036,0)], .0125, 10)
tubo('braco', 'xf_aco', [ET-V(.10,0,0), ET+V(.10,0,0)], .008, 10); tubo('braco', 'xf_aluminio', [PIVO-V(.074,0,0), PIVO+V(.074,0,0)], .016, 14)
girar('braco', 'xf_aluminio', [(-.066,0),(-.066,.024),(-.060,.050),(-.052,.063),(-.037,.069),(-.037,0)], ET, 36); prisma('braco', 'xf_cromado', arred([(.200,.392),(.560,.388),(.640,.350),(.650,.332),(.560,.366),(.200,.370)], .008), .040, .058, .002)
AC, AB = V(0,.668,.440), V(0,.352,.560); dA = nz(AB-AC); LA = np.linalg.norm(AB-AC)      # apoio de cima, apoio de baixo
for s in (-1,1):
    X_ = V(s*.118,0,0); loft('braco', 'xf_vermelho', [pil.anel(AB+X_-dA*h, dA, r, r, k=18) for h, r in ((-.012,.010),(-.008,.016),(.004,.018),(.030,.0205),(.095,.0215),(.100,.018))]); girar('braco', 'xf_aco', [(-.022,0),(-.022,.010),(.010,.010),(.010,0)], AB+X_, 12); tubo('amortecedor', 'xf_cromado', [AC+X_, AC+X_+dA*(LA-.06)], .0085, 12)
    loft('amortecedor', 'xf_plastico', [pil.anel(AC+X_+dA*h, dA, r, r, k=18) for h, r in ((-.014,.012),(-.010,.018),(.022,.020),(.040,.0245),(.046,.0245))]); N_ = 8*14; hs = np.linspace(.046, LA-.098, N_+1); u0 = nz(np.cross(dA, V(1,0,0))); tubo('amortecedor', 'xf_cromado', [AC+X_+dA*h+(V(1,0,0)*np.cos(2*np.pi*k/14)+u0*np.sin(2*np.pi*k/14))*.0225 for k, h in enumerate(hs)], .0043, 7)

corpo = pil.recolhe()
S = [dict(parte=p, mat=m, v=v, n=n, f=f, uv=None) for p, m, v, n, _, f in corpo]
for (p, m), l in TX.items():
    k = 0; F = []
    for q in l: F.append(q[3]+k); k += len(q[0])
    S.append(dict(parte=p, mat=m, v=np.vstack([q[0] for q in l]), n=np.vstack([q[1] for q in l]), uv=np.vstack([q[2] for q in l]), f=np.vstack(F)))
IMG = {'tanque': tex_tanque(), 'atlas': jpg(np.asarray(atlas).astype(float)/255, 92)}; mats = dict(MATS)

# ------------------------------------------------------------------ piloto: calcas de ganga, blusao escuro, capacete branco liso e sem pala
base, poses, cap, cabeca = [], {}, [], {'base': V(0,1.40,.13), 'tronco_d': V(.16,1.38,.13)}
if not SEM_PILOTO:
    GANGA, BLUSAO, LUVA = V(.115,.165,.27), V(.085,.062,.050), V(.05,.045,.04)
    def pinta(p, n, z):
        c = np.tile(BLUSAO, (len(p),1)); y = p[:,1]; ax = np.abs(p[:,0]); ca = (z == 'perna') | (z == 'pe') | ((z == 'tronco') & (y <= pil.BAINHA)); c[ca] = GANGA; c[z == 'mao'] = LUVA
        gasto = np.clip(.5+.5*pil.ruido(p, 14, 2), 0, 1)*pil.sm(-.02, -.09, p[:,2])*ca*np.exp(-((y-.62)/.20)**2); c = c*(1-gasto[:,None]*.55)+V(.36,.44,.56)*gasto[:,None]*.55; lat = ca & (np.abs(p[:,2]+.02) < .0022) & (ax > .13); c[lat] = c[lat]*.6
        t = (z == 'tronco') & (y > pil.BAINHA); c[t & (ax < .004) & (p[:,2] < 0)] = V(.55,.53,.48); c[t & (np.abs(y-pil.BAINHA-.028) < .003)] *= .5; c[t & (np.abs(y-1.36) < .0025)] *= .5; c[ca & (np.abs(y-.985) < .016)] = V(.10,.065,.04)
        sombra = np.clip(1+pil.pregas(p, z)*34, .68, 1.14); return np.clip(c*(sombra*(1+.05*pil.ruido(p, 420, 1)+.04*pil.ruido(p, 60, 2)))[:,None], 0, 1)
    pil.pinta = pinta; pil.PALA = False; pil.ANCA = V(0,.888,.235)
    preto = (.045,.042,.040); pil.MATS.update({'botas': (preto,.45,0), 'bota_cor': ((.055,.050,.047),.45,0), 'bota_preta': ((.035,.033,.032),.5,0), 'fivela': ((.20,.20,.20),.45,.6), 'punho': (tuple(BLUSAO*.7),.85,0), 'gola': (tuple(BLUSAO*.8),.9,0), 'fita': ((.05,.05,.05),.8,0), 'lente': ((.05,.055,.06),.08,.4)})
    pil.PE = {'sentado': lambda x: (V(x*.205, .234+.098, .115), V(x*.42, .3, -1), 0.0), 'chao': (V(-.36,.095,.06), V(-.5,.2,-1), 0.0)}
    def tex_capacete():
        H, W = 512, 1024; lo, la = np.meshgrid((np.arange(W)+.5)/W*2*np.pi-np.pi, np.pi/2-(np.arange(H)+.5)/H*np.pi); c = np.tile(V(.84,.83,.79), (H,W,1)); x = np.cos(la)*np.sin(lo); t = la > -.25
        c[t & (np.abs(x) < .17)] = V(.70,.04,.045); c[t & (np.abs(x) > .20) & (np.abs(x) < .235)] = V(.05,.05,.055); return jpg(c)
    pil.tex_capacete = tex_capacete; cen = {s: FIM*V(s,1,1)-nz((FIM-gui[-1])*V(s,1,1))*.062 for s in (-1,1)}; eix = {s: nz((FIM-gui[-1])*V(s,1,1)) for s in (-1,1)}
    base, poses, cap, cabeca, tx = pil.fazer(cen, eix, COL, D); IMG.update(fato=tx['fato'], capacete=tx['capacete'])
    for k, (cor, r_, m_) in pil.MATS.items(): mats[k if k == 'capacete' else 'pil_'+k] = (cor, r_, m_, *([k] if k in ('fato','capacete') else []))
do_piloto = lambda x: dict(parte=x[0], mat=x[1] if x[1] == 'capacete' else 'pil_'+x[1], v=x[2], n=nz(x[3]), uv=x[4], f=x[5])

# ------------------------------------------------------------------ escrever o .glb
blob = bytearray(); J = dict(asset=dict(version='2.0', generator='build_xf17.py', copyright='Feita para o jogo. Piloto sobre a malha do MakeHuman (CC0)'), accessors=[], bufferViews=[], meshes=[], materials=[], nodes=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987)]); IX = {}
def vista(by, alvo=None):
    blob.extend(b'\0'*(-len(blob) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(by), **({'target': alvo} if alvo else {}))); blob.extend(by); return len(J['bufferViews'])-1
def acc(a, tipo, ct=5126, alvo=34962, lim=False):
    a = np.ascontiguousarray(a, '<f4' if ct == 5126 else '<u4'); e = dict(bufferView=vista(a.tobytes(), alvo), componentType=ct, count=len(a), type=tipo)
    if lim: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    J['accessors'].append(e); return len(J['accessors'])-1
for i, (k, b) in enumerate(IMG.items()): J['images'].append(dict(bufferView=vista(b), mimeType='image/jpeg', name=k)); J['textures'].append(dict(source=i, sampler=0)); IX[k] = i
lin = lambda c: [float(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c]; MI = {}
def material(m):
    if m not in MI:
        cor, r_, me, *t = mats[m]; pb = dict(baseColorFactor=lin(cor)+[1.0], roughnessFactor=float(r_), metallicFactor=float(me))
        if t: pb['baseColorTexture'] = dict(index=IX[t[0]])
        MI[m] = len(J['materials']); J['materials'].append(dict(name=m, pbrMetallicRoughness=pb))
    return MI[m]
def malha(nome, sup, o=np.zeros(3), alvos=None):
    pr = []; tri = 0
    for i, s in enumerate(sup):
        if alvos is None:      # juntar vertices iguais
            T = np.c_[s['v'], s['n'], s['uv'] if s['uv'] is not None else np.zeros((len(s['v']),2))]; _, u, inv = np.unique(np.round(T, 5), axis=0, return_index=True, return_inverse=True); fx = inv.ravel()[s['f']]
        else: u, inv = np.unique(s['f'], return_inverse=True); fx = inv
        at = dict(POSITION=acc(s['v'][u]-o, 'VEC3', lim=True), NORMAL=acc(nz(s['n'][u]), 'VEC3')); at['TEXCOORD_0'] = acc(np.asarray(s['uv'])[u] if s['uv'] is not None else np.zeros((len(u),2)), 'VEC2')
        e = dict(attributes=at, indices=acc(np.asarray(fx).reshape(-1), 'SCALAR', 5125, 34963), material=material(s['mat'])); tri += len(s['f'])
        if alvos: e['targets'] = [dict(POSITION=acc((a[i][0]-s['v'])[u], 'VEC3', lim=True), NORMAL=acc((nz(a[i][1])-s['n'])[u], 'VEC3')) for a in alvos.values()]
        pr.append(e)
    g = dict(name=nome, primitives=pr)
    if alvos: g.update(weights=[0.0]*len(alvos), extras=dict(targetNames=list(alvos)))
    J['meshes'].append(g); print('  %-12s %6d triangulos' % (nome, tri)); return len(J['meshes'])-1
def no(nome, pos=None, mesh=None, filhos=(), base=None):
    e = dict(name=nome)
    if base is not None: M = np.eye(4); M[:3,:3] = base; M[:3,3] = pos; pos = None; e['matrix'] = M.T.ravel().tolist()
    if pos is not None: e['translation'] = [float(x) for x in pos]
    if mesh is not None: e['mesh'] = mesh
    if filhos: e['children'] = list(filhos)
    J['nodes'].append(e); return len(J['nodes'])-1
P_ = lambda k: [s for s in S if s['parte'] == k]
rf = no('roda_f', EF-COL, malha('roda_f', P_('roda_f'))); gf = no('garfo', None, malha('garfo', P_('garfo'), COL), [rf]); po = no('mostrador', VO+VE*.0150-COL, None, [no('ponteiro', None, malha('ponteiro', P_('ponteiro')))], np.c_[V(1,0,0), VE, np.cross(V(1,0,0), VE)]); fr = no('frente', None, malha('frente', P_('frente'), COL), [po]); di = no('direcao', COL, None, [fr, gf])
rt = no('roda_t', ET-PIVO, malha('roda_t', P_('roda_t'))); br = no('braco', PIVO, malha('braco', P_('braco'), PIVO), [rt]); am = no('amortecedor', AC, malha('amortecedor', P_('amortecedor'), AC)); de = no('descanso', None, malha('descanso', P_('descanso')))
filhos = [no('exterior', None, malha('exterior', P_('exterior'))), di, br, am, de]
if base:
    for k in ('piloto', 'membros'): ix = [i for i, x in enumerate(base) if x[0] == k]; filhos.append(no(k, None, malha(k, [do_piloto(base[i]) for i in ix], alvos={n_: [a[i] for i in ix] for n_, a in poses.items()})))
    filhos.append(no('capacete', cabeca['base'], malha('capacete', [do_piloto(x) for x in cap])))
raiz = no('mota', None, None, filhos + [no(k) for k in ('interior', 'volante', 'roda', 'travao')])
J.update(scenes=[dict(nodes=[raiz])], scene=0); blob.extend(b'\0'*(-len(blob) % 4)); J['buffers'] = [dict(byteLength=len(blob))]
h = json.dumps(J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
open(OUT, 'wb').write(struct.pack('<III', 0x46546C67, 2, 20+len(h)+8+len(blob)) + struct.pack('<II', len(h), 0x4E4F534A) + h + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))
r = lambda a: [round(float(x), 4) for x in a]
print('para dados.json:', json.dumps(dict(raio=RAIO, eixo_f=r(EF), eixo_t=r(ET), coluna=r(COL), eixo_dir=r(D), amortecedor=[r(AC), r(AB)], cabeca=r(cabeca['base']), cabeca_mexe={k: v for k, v in cabeca.get('mexe', {}).items() if k[:4] != 'guia'}, farol=r(FO), farolim=r(FT), escape=r(ESC), quadrante=r(VO)))); print('%.1f MB' % (os.path.getsize(OUT)/1e6))
