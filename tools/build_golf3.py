#!/usr/bin/env python3
"""Modela de raiz um Volkswagen Golf 3 GT TDI de 3 portas (carrocaria, jantes, luzes) e exporta-o no formato do jogo.
Uso: build_golf3.py saida.glb        (precisa de bpy, numpy, scipy, scikit-image e shapely)
O metodo e as pecas comuns estao em carroca.py. Medidas da ficha publica (4,020 x 1,695 x 1,425 m; 2,475 m entre eixos); as formas foram desenhadas a olho.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from carroca import *
import carroca; from carroca import _acha, _lado, _cima, _vira
EIXO, RP, PNEU, ZR = 1.2375, .323, .3005, .299
TOPO = curva([(-2.10, 1.20), (-1.80, 1.285), (-1.60, 1.338), (-1.40, 1.368), (-1.10, 1.392), (-.75, 1.404), (-.35, 1.405), (-.10, 1.394), (.08, 1.370), (.20, 1.335), (.33, 1.272), (.50, 1.176), (.68, 1.070), (.86, .966), (.95, .930), (1.15, .908), (1.40, .876), (1.60, .842), (1.76, .806), (1.86, .776), (1.92, .750), (1.98, .706), (2.08, .60)])
FRENTE = curva([(.05, 1.90), (.17, 1.985), (.20, 2.012), (.26, 2.032), (.34, 2.046), (.44, 2.054), (.50, 2.052), (.540, 2.036), (.562, 2.000), (.585, 1.972), (.64, 1.958), (.70, 1.940), (.74, 1.915), (.80, 1.82), (.90, 1.60), (1.5, .90)])
TRAS = curva([(.05, 1.80), (.20, 1.850), (.25, 1.884), (.30, 1.912), (.345, 1.930), (.42, 1.946), (.50, 1.956), (.555, 1.952), (.582, 1.930), (.600, 1.904), (.64, 1.897), (.72, 1.892), (.80, 1.884), (.90, 1.866), (.96, 1.842), (1.00, 1.812), (1.10, 1.738), (1.22, 1.648), (1.33, 1.560), (1.50, 1.42)])
LARGO = curva([(.05, .77), (.17, .820), (.24, .834), (.36, .843), (.50, .846), (.64, .845), (.74, .840), (.82, .830), (.88, .815), (.94, .790), (1.05, .746), (1.20, .682), (1.30, .630), (1.38, .580), (1.55, .48)])
FUNDO = .085      # o para-choques de tras acaba mais acima do que as embaladeiras, com o escape a vista por baixo
def forma(x, y, z):
    a = np.abs(x); u = a / .846; cava = 0
    for s in (-1, 1): r = np.hypot(y - s * EIXO, z - ZR) - RP; cava = cava + .012 * np.exp(-((r - .02) / .055) ** 2)
    cava = cava * (z < .92)
    vinco = .006 * np.exp(-((z - .775) / .016) ** 2)      # vinco ao longo dos lados, por baixo dos vidros
    aperto = .060 * np.clip((y - .85) / 1.2, 0, 1) ** 1.9 + (.024 + .030 * np.clip((z - .72) / .5, 0, 1)) * np.clip((-y - .85) / 1.1, 0, 1) ** 1.5
    lado = a - LARGO(z) - cava + aperto - vinco * (y < 1.7) * (y > -1.75)
    frente = y - FRENTE(z) + .050 * u ** 2 + .22 * u ** 7
    tras = -y - TRAS(z) + .035 * u ** 2 + .17 * u ** 8
    vidro = np.clip((y - .06) / .6, 0, 1) * .12 * (a / .7) ** 2
    capo = np.clip((y - .88) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .5)) + (.020 + .020 * capo) * (a / .65) ** 2.4
    topo = topo - .008 * capo * np.exp(-((a - .44 - .04 * np.clip(1.9 - y, 0, 1)) / .035) ** 2)
    topo = topo * np.where((y > .06) & (y < .96), .86, 1.0)
    return smax([smax([lado, topo], .060), smax([frente, tras, .165 + FUNDO * np.clip((-y - 1.50) / .10, 0, 1) - z], .03)], .045)
corpo(forma, EIXO, RP, ZR)
# ---- vista de lado: tres portas
for e in (EIXO, -EIXO): recorte('lado', circulo(e, ZR, RP), 'cava')
# porta comprida e vidro fixo atras, com o canto de baixo redondo
JF = cantos([(.735, .895), (.700, .950), (.52, 1.070), (.30, 1.215), (.16, 1.288), (.04, 1.318), (-.20, 1.330), (-.458, 1.332), (-.470, .915)], .025); JT = cantos([(-.487, 1.332), (-.80, 1.326), (-.96, 1.314), (-1.050, 1.284), (-1.205, .985), (-1.190, .925), (-.92, .919), (-.488, .916)], .06, 6)
recorte('lado', JF, 'borracha'); recorte('lado', JT, 'borracha')
recorte('lado', encolher(JF, .020), 'vidro', ('borracha',)); recorte('lado', encolher(JT, .013), 'vidro', ('borracha',))
linha('lado', suave([(-.464, 1.365), (-.474, 1.18), (-.482, .95), (-.484, .80), (-.482, .56), (-.474, .42), (-.445, .315), (-.40, .291)], 3, False), .006)
linha('lado', suave([(.800, .905), (.815, .80), (.822, .60), (.818, .44), (.805, .330), (.76, .296), (.56, .290), (.20, .290), (-.41, .291)], 3, False), .006)
recorte('lado', [(EIXO - RP - .004, .165), (EIXO - RP - .010, .268), (.45, .256), (-.45, .256), (-EIXO + RP + .010, .268), (-EIXO + RP + .004, .165)], 'plastico', ('pintura',)); recorte('lado', cantos([(.925, .660), (.925, .690), (.985, .690), (.985, .660)], .008), 'pisca', ('pintura',))
linha('lado', [(EIXO + RP - .012, .560), (1.72, .566), (1.94, .566)], .006); 
# ---- frente
FN = lambda c: c.y > 1.15; NOVA = ('pintura', 'junta')
recorte('lado', suave([(1.800, .568), (1.782, .62), (1.772, .67), (1.766, .71), (1.778, .742), (2.3, .742), (2.3, .568)], 1), 'canto', ('pintura',), lambda c: c.x > .36, .02)
FAROL = suave([(.418, .650), (.426, .602), (.462, .580), (.58, .574), (.72, .574), (.95, .578), (.95, .732), (.72, .730), (.58, .728), (.476, .720), (.430, .696)], 3)
recorte('frente', FAROL, 'aro_farol', ('canto',), None, .02); recorte('frente', encolher(FAROL, .006), 'farol_', ('aro_farol',), None, .02)
recorte('frente', cantos([(-.01, .590), (.410, .590), (.402, .650), (.412, .714), (.20, .720), (-.01, .722)], .010), 'grelha', NOVA, FN)
linha('frente', suave([(-.01, .737), (.20, .736), (.42, .733), (.60, .741), (.70, .745), (.712, .748)], 3, False), .005, so=('pintura', 'canto'), filtro=FN); linha('frente', [(-.01, .566), (.40, .566), (.60, .562), (.80, .564)], .006, filtro=FN)
linha('frente', [(-.01, .492), (.40, .492), (.86, .488)], .006, filtro=FN)      # vinco do para-choques
recorte('frente', cantos([(-.01, .272), (.560, .272), (.545, .360), (-.01, .360)], .014), 'grelha_baixa', NOVA, FN); recorte('frente', cantos([(.330, .392), (.330, .462), (.775, .458), (.775, .392)], .010), 'nev_', NOVA, FN)
recorte('frente', [(-.01, .10), (.95, .10), (.95, .192), (-.01, .192)], 'plastico', NOVA, FN)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .74
recorte('cima', [(-.01, .985), (.25, .972), (.48, .930), (.63, .866), (.715, .775), (.672, .72), (.580, .800), (.44, .862), (.25, .898), (-.01, .912)], 'plastico', ('pintura',), CP)
recorte('cima', [(-.01, .922), (.25, .908), (.44, .868), (.585, .808), (.682, .725), (.650, .54), (.608, .34), (.575, .180), (.42, .208), (.20, .232), (-.01, .240)], 'borracha', ('pintura', 'plastico'), CP); recorte('cima', [(-.01, .894), (.25, .880), (.43, .842), (.570, .782), (.654, .706), (.624, .54), (.584, .35), (.555, .206), (.42, .232), (.20, .256), (-.01, .264)], 'vidro', ('borracha',), CP)
linha('cima', suave([(.722, .82), (.745, 1.02), (.748, 1.22), (.738, 1.42), (.720, 1.62), (.700, 1.78), (.690, 1.86)], 4, False), .006, filtro=CP)
linha('cima', [(.530, -1.38), (.552, -.80), (.560, .0), (.556, .13)], .012, 'plastico', filtro=lambda c: c.z > 1.2)
# ---- traseira
TR = lambda c: c.y < -1.30
# medidas tiradas a olho de uma traseira de Golf 3: farolins de .70 a .955, tampa ate ao para-choques, vidro acima de 1.00
MALA = cantos([(-.01, .594), (.486, .594), (.487, .70), (.494, .76), (.507, .82), (.526, .87), (.552, .912), (.582, .943), (.618, .964), (.668, .971), (.650, 1.03), (.620, 1.12), (.568, 1.290), (.535, 1.325), (-.01, 1.336)], .012)
recorte('tras', MALA, 'mala', ('pintura',), TR); recorte('tras', cantos([(-.01, .985), (.600, .992), (.632, 1.014), (.592, 1.12), (.534, 1.275), (.502, 1.300), (-.01, 1.308)], .022), 'borracha', ('mala',), TR)
recorte('tras', cantos([(-.01, 1.000), (.592, 1.007), (.612, 1.024), (.575, 1.12), (.518, 1.262), (.490, 1.285), (-.01, 1.292)], .022), 'vidro', ('borracha',), TR)
# farolim: o lado de dentro sobe a direito e arredonda para fora no alto; na ilharga o alto recua
recorte('lado', suave([(-1.630, .698), (-1.636, .78), (-1.655, .87), (-1.690, .930), (-1.745, .960), (-2.4, .962), (-2.4, .698)], 1), 'canto_t', ('pintura',), TR, -.2)
XI = curva([(.69, .499), (.76, .506), (.82, .519), (.87, .538), (.910, .563), (.935, .588), (.950, .618), (.957, .650)]); xi = lambda z: float(XI(z))
recorte('tras', [(xi(z) - .007, z) for z in passos(.698, .955, 24)] + [(1.0, .962), (1.0, .698)], 'aro_t', ('canto_t',), TR, 0.0)
FT = lambda z0, z1: [(xi(z), z) for z in passos(z0, z1, 10)] + [(1.0, z1), (1.0, z0)]
recorte('tras', FT(.706, .792), 'luz_presenca', ('aro_t',), TR, 0.0); recorte('tras', FT(.792, .836), 'luz_travao', ('aro_t',), TR, 0.0); recorte('tras', FT(.840, .889), 'luz_marcha_atras', ('aro_t',), TR, 0.0); recorte('tras', FT(.895, .944), 'pisca', ('aro_t',), TR, 0.0)
linha('tras', MALA[2:-2], .0065, 'junta', ('pintura', 'mala', 'canto_t'), TR)
recorte('tras', cantos([(-.01, .706), (.318, .706), (.318, .866), (-.01, .866)], .014), 'nicho', ('mala',), TR)      # a matricula vai na mala
recorte('tras', [(-.01, .10), (.95, .10), (.95, .345), (-.01, .345)], 'plastico', ('pintura',), TR); recorte('lado', [(-1.50, .10), (-1.50, .345), (-2.1, .345), (-2.1, .10)], 'plastico', ('pintura',), TR)
montar()
K.COR.update(pintura=((.006, .006, .008), .4, .25), vidro=((.012, .014, .016), 0, .03), borracha=((.007, .007, .008), 0, .16), junta=((.004, .004, .004), 0, .9), plastico=((.022, .022, .023), 0, .60), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.19, .003, .005), 0, .08), luz_travao=((.21, .003, .005), 0, .08), luz_pisca_esq=((.33, .33, .345), .35, .12), luz_pisca_dir=((.33, .33, .345), .35, .12), luz_marcha_atras=((.46, .46, .48), .35, .10),
    jante=((.58, .59, .61), .7, .28), jante_escura=((.05, .05, .053), .5, .4), pneu=((.014, .014, .014), 0, .85), pneu_sulco=((.004, .004, .004), 0, .9), farol_fundo=((.20, .205, .21), .6, .3), emblema=((.012, .012, .014), .3, .25), fumado=((.02, .02, .022), .3, .15), vermelho_tdi=((.55, .008, .010), .1, .25), aluminio=((.52, .53, .55), .8, .38), jante_ouro=((.55, .38, .12), .9, .25))
lente('farol_vidro', .16); une('pintura', 'mala', 'canto', 'canto_t'); une('fumado', 'aro_farol', 'aro_t')
lisas('pintura', 'plastico', 'luz_marcha_atras', 'fumado', 'luz_presenca', 'luz_travao'); lisas('vidro', desvio=-.003); relevo('borracha', -.0015, 'borracha')
piscas('pisca'); relevo('junta', -.006, 'junta'); relevo('grelha', -.035, 'junta', 'plastico'); relevo('grelha_baixa', -.05, 'junta', 'plastico'); relevo('nev_', -.022, 'farol_fundo', 'plastico'); v, f, nn = zona('nev_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn); relevo('nicho', -.018, 'pintura')
relevo('farol_', -.045, 'luz_medios', 'fumado'); v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
for z in (.612, .636, .660, .684, .706): barra(passos(-.392, .392, 24), z, .0055, .03, 'plastico', -.008)
for z in (.286, .301, .316, .331, .346): barra(passos(-.40, .40, 16), z, .0035, .02, 'aluminio', -.030)      # intercooler a vista
for x in passos(-.39, .39, 26): y = _acha(x, .316, 1) - .040; K.caixa((x, y, .316), (.005, .010, .076), 'aluminio', 0)
barra(passos(-.80, .80, 40), .190, .024, .06, 'pintura', .022); barra(passos(-.78, .78, 40), .166, .008, .06, 'plastico', .026)      # labio fundo
def aro_cava(s, e):      # abas pretas das cavas, como nos GT e GTI
    sec = []
    for i in range(33):
        t = math.radians(-14 + i * 208 / 32); q = lambda r: (e + r * math.cos(t), max(.178 if e > 0 or t < 1.57 else .262, ZR + r * math.sin(t))); l = []
        for r, d in ((RP - .004, -.020), (RP - .004, .012), (RP + .012, .016), (RP + .040, .009), (RP + .046, -.004)): y, z = q(r); y1, z1 = q(max(r, RP + .004)); l.append((s * (_lado(y1, z1) + d), y, z))
        sec.append(l)
    K.loft(sec, 'plastico', 0); _vira(lambda n: n.x * s)
for s in (-1, 1):
    for x in passos(.455, .735, 14): y = _acha(x, .652, 1) - .026; K.caixa((s * x, y, .652), (.0035, .008, .128), 'farol_vidro', 0)      # vidro canelado
    optica(s, .640, .652, .058, fundo=.030, dentro=.024, lupa=False, aro='luz_medios')
    y = _acha(.440, .427, 1); K.caixa((s * .440, y - .014, .427), (.190, .012, .050), 'farol_fundo', .004, K.rot(0, 0, -s * 7)); K.torno((s * .440, y - .010, .427), [(-.004, .020), (.004, .014), (.006, .0005)], 'cromado', K.rot(0, 0, -s * 7), 20, frente=False)
    y = _acha(.655, .426, 1); K.caixa((s * .655, y - .013, .426), (.200, .012, .052), 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq', .004, K.rot(0, 0, -s * 21))      # nevoeiro e pisca brancos
    espelho(s, .600, .968, .182, .080, 'pintura')
    puxador(s, -.330, .800, 'plastico', .080)
    for ya, yb in ((-.464, .795), (-.830, -.504)): faixa(passos(ya, yb, 10), .530, .026, .013, 'plastico', s)
    K.texto('GT', (s * (_lado(-.775, .530) + .0145), -.775, .532), .020, 'vermelho_tdi', K.rot(0, 0, 90 * s), .003, .2)
    for e in (EIXO, -EIXO): aro_cava(s, e)
    K.torno((s * .20, 1.10, _cima(.20, 1.10)), [(-.004, .011), (.006, .009), (.010, .0005)], 'junta', K.rot(90), 12, frente=False)
escovas(((-.54, .835, .05, .900), (.03, .895, .55, .755))); antena(-1.40); [K.ponteira(x, -1.900, .222, .027, .28) for x in (-.520, -.452)]      # duas ponteiras finas
K.tubo([(x, _acha(x, z, -1) - .014, z) for x, z in ((-.115, .978), (-.03, 1.018), (.10, 1.036), (.28, 1.044), (.43, 1.046))], .007, 'junta', 6); K.torno((-.115, _acha(-.115, .972, -1) - .010, .972), [(-.022, .0005), (-.020, .018), (.012, .024)], 'plastico', None, 20)
def volta(z, t, q=0):      # ponto da chapa a altura z, a volta da traseira: t = 0 atras ao meio, 90 a direita; q = para fora
    c = np.array([0.0, -1.35]); d = np.array([math.sin(math.radians(t)), -math.cos(math.radians(t))]); a, e = 0.0, 1.2
    for _ in range(36):
        m = (a + e) / 2; o = c + d * m
        if carroca.F(np.array([abs(o[0])]), np.array([o[1]]), np.array([z]))[0] < 0: a = m
        else: e = m
    o = c + d * a; n = grad(np.array([[abs(o[0]), o[1], z]]))[0][:2]; n[0] *= -1 if o[0] < 0 else 1; o = o + n / np.linalg.norm(n) * q; return (o[0], o[1], z)
fora = lambda n: n.y * -.6 + abs(n.x)
T = passos(-73.5, 73.5, 72)      # friso grosso no alto do para-choques, de uma cava a outra
K.loft([[volta(z, t, q) for z, q in ((.508, -.012), (.509, .011), (.519, .018), (.572, .018), (.584, .014), (.594, .013), (.605, .004), (.607, -.03))] for t in T], 'plastico', 0); _vira(lambda n: -n.y)
def nervura(z, s, m):      # riscas deitadas do vidro do farolim
    P = []
    for i in range(17):
        x = xi(z) + .012 + (.70 - xi(z)) * i / 9
        if i < 10 and x < .70: P.append((s * x, _acha(x, z, -1), 0))
    y1 = float(np.interp(z, [.70, .87, .93, .955], [-1.640, -1.665, -1.700, -1.745])); yf = _acha(.70, z, -1)
    for y in passos(yf, y1, 8)[1:]: P.append((s * _lado(y, z), y, 1))
    K.loft([[((x + s * q * (.4 + .6 * k)), y - q * (1 - k), z + a) for a, q in ((-.0026, -.001), (0, .0016), (.0026, -.001))] for x, y, k in P], m, 0); _vira(lambda n: n.x * s - n.y)
for s in (-1, 1):
    for i in range(9): nervura(.712 + i * .0092, s, 'luz_presenca')
    for i in range(4): nervura(.798 + i * .0098, s, 'luz_travao')
    for i in range(4): nervura(.900 + i * .0110, s, 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq')
    for x in passos(.550, .775, 19): z = .8645; K.caixa((s * x, _acha(x, z, -1) - .0002, z), (.0050, .0030, .043), 'luz_marcha_atras', 0, K.rot(8, 0, s * (4 + 40 * max(0, x - .62))))
barra(passos(-.322, .322, 16), .874, .010, .03, 'pintura', .010, -1); y = _acha(0, .874, -1); K.caixa((0, y - .016, .874), (.060, .014, .018), 'plastico', .004)      # pega por cima da matricula
sec = []      # spoiler grosso no fim do tejadilho: cai por cima do vidro e fecha nas pontas
for x in passos(-.580, .580, 24):
    k = abs(x / .580); g = 1 - .75 * k ** 8; c = lambda y: _cima(x, y); yt = -1.688 + .060 * k ** 4; zt = min(1.334, c(-1.50) - .012) - .016 * k ** 4
    sec.append([(x, -1.34, c(-1.34) - .004), (x, -1.40, c(-1.40) + .003), (x, -1.50, c(-1.50) + .012 * g), (x, -1.60, zt + .013 * g), (x, yt + .012, zt + .002), (x, yt, zt - .010), (x, yt + .004, zt - .040 - .016 * k ** 4), (x, yt + .030, zt - .056 - .020 * k ** 4), (x, -1.56, zt - .060), (x, -1.42, c(-1.42) - .040)])
K.loft(sec, 'pintura', 1, True); K.caixa((0, -1.686, 1.306), (.26, .014, .014), 'luz_travao', .003, K.rot(-6))
K.tubo([(_lado(a, c) + .0012, a, c) for a, c in cantos([(-1.490, .715), (-1.478, .850), (-1.345, .850), (-1.338, .715)], .035)], .0022, 'junta', 6, True)
emblema_vw(.652, 1, .062); emblema_vw(.941, -1, .035); K.texto('GOLF', (-.400, _acha(.400, .915, -1) - .003, .915), .028, 'cromado', None, .005, .0, True, 1.12); K.texto('TDI', (.400, _acha(.400, .915, -1) - .003, .915), .028, 'vermelho_tdi', None, .005, .2)
K.NOME = 'TDI'; K.caixa((0, -1.630, .262), (1.30, .28, .012), 'junta', 0); K.caixa((0, -1.49, .217), (1.0, .012, .10), 'junta', 0); ext = fechar([[.505, 1, 0], [.780, -1, 0]], (1.32, 3.26, .14))
# ---- roda de 15 polegadas em tres pecas: aba polida e larga, raios cruzados e parafusos dourados
vazio('roda'); J = .2110; pneu(PNEU, J, .100)
K.torno((0, 0, 0), [(.106, J - .004), (.100, J - .013), (.060, J - .018), (.056, J - .030), (.057, J - .034)], 'aluminio', R_, 72, frente=False); q = K.NOVOS[-1]
if sum(p.normal.dot(Vector((-.3, p.center.y, p.center.z)).normalized()) * p.area for p in q.data.polygons) > 0: K.virar(q)
K.torno((0, 0, 0), [(.060, .050), (.072, .046), (.078, .036), (.078, .0005)], 'jante', R_, 32, frente=False); para_fora()
RX = J - .030; cruz = lambda a, r, x: Vector((x, r * math.cos(a), r * math.sin(a)))
for i in range(20):      # cada raio sai do centro e abre em dois, a cruzar com os vizinhos
    a = i * math.pi / 10
    for q in (-1, 1): K.loft([[cruz(a + q * k + u * .0042 / r, r, x + e) for u, e in ((-1, -.012), (-.5, 0), (.5, 0), (1, -.012))] for k, r, x in ((0, .042, .070), (.075, .085, .073), (.157, .130, .070), (.157 * 1.5, RX, .058))], 'jante', 0); para_fora()
for i in range(20): p = cruz((i + .5) * math.pi / 10, J - .0245, .057); K.torno(p, [(0, .0036), (.004, .0030), (.004, .0005)], 'jante_ouro', R_, 6, frente=False); para_fora()
K.torno((.0785, 0, 0), [(0, .026), (.004, .024), (.004, .0005)], 'emblema', R_, 24, frente=False); para_fora(); K.torno((.0785, 0, 0), [(0, .030), (.006, .028), (.004, .024)], 'cromado', R_, 24, frente=False); para_fora()
exportar('golf3', ext, .140)
