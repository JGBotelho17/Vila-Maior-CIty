#!/usr/bin/env python3
"""Modela de raiz um Fiat Grande Punto 1.3 Multijet de 3 portas (carrocaria, jantes, luzes) e exporta-o no formato do jogo.
Uso: build_punto.py saida.glb        (precisa de bpy, numpy, scipy, scikit-image e shapely)
O metodo e as pecas comuns estao em carroca.py. Medidas da ficha publica (4,030 x 1,687 x 1,490 m; 2,510 m entre eixos); as formas foram desenhadas a olho.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from carroca import *
from carroca import _acha, _lado, _cima, _vira
EIXO, RP, PNEU, ZR = 1.255, .332, .3109, .306
TOPO = curva([(-2.10, 1.27), (-1.80, 1.365), (-1.55, 1.418), (-1.25, 1.450), (-.80, 1.476), (-.35, 1.488), (-.05, 1.478), (.15, 1.450), (.30, 1.405), (.50, 1.318), (.75, 1.190), (.98, 1.068), (1.08, 1.024), (1.28, .990), (1.48, .945), (1.66, .890), (1.80, .834), (1.90, .784), (2.00, .710), (2.10, .60)])
FRENTE = curva([(.05, 1.90), (.17, 1.995), (.22, 2.030), (.30, 2.062), (.40, 2.084), (.50, 2.092), (.58, 2.084), (.65, 2.060), (.72, 2.010), (.78, 1.940), (.86, 1.80), (.95, 1.52), (1.5, .80)])
TRAS = curva([(.05, 1.74), (.17, 1.845), (.22, 1.880), (.32, 1.914), (.45, 1.934), (.58, 1.936), (.66, 1.922), (.71, 1.896), (.78, 1.880), (.90, 1.858), (.98, 1.832), (1.08, 1.776), (1.20, 1.700), (1.32, 1.618), (1.42, 1.540), (1.60, 1.38)])
LARGO = curva([(.05, .77), (.17, .812), (.24, .826), (.36, .836), (.50, .841), (.64, .841), (.78, .835), (.88, .822), (.96, .800), (1.05, .764), (1.20, .700), (1.32, .642), (1.42, .585), (1.55, .50)])
def forma(x, y, z):
    a = np.abs(x); u = a / .843
    cava = sum(.022 * np.exp(-((np.hypot(y - s * EIXO, z - ZR) - RP - .020) / .060) ** 2) for s in (-1, 1)) * (z < .95)
    ombro = .012 * np.exp(-((z - (.80 + .055 * np.clip((.9 - y) / 2.4, 0, 1))) / .055) ** 2)      # ombro que sobe para tras
    aperto = .085 * np.clip((y - .80) / 1.25, 0, 1) ** 1.9 + (.030 + .035 * np.clip((z - .75) / .5, 0, 1)) * np.clip((-y - .8) / 1.1, 0, 1) ** 1.6
    lado = a - LARGO(z) - cava + aperto - ombro
    frente = y - FRENTE(z) + .085 * u ** 2 + .30 * u ** 6
    tras = -y - TRAS(z) + .050 * u ** 2 + .20 * u ** 7
    vidro = np.clip((y - .10) / .7, 0, 1) * .15 * (a / .7) ** 2
    capo = np.clip((y - 1.0) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .4)) + (.026 + .040 * capo) * (a / .65) ** 2.4
    topo = topo - .010 * capo * np.exp(-((a - .36 - .12 * np.clip(1.95 - y, 0, 1)) / .045) ** 2)      # vincos do capo, em V
    topo = topo * np.where((y > .12) & (y < 1.06), .87, 1.0)
    return smax([smax([lado, topo], .080), smax([frente, tras, .165 - z], .04)], .050)
corpo(forma, EIXO, RP, ZR, alto=1.62)
# ---- vista de lado: porta comprida, montante preto largo e vidro de tras pequeno e redondo
for e in (EIXO, -EIXO): recorte('lado', circulo(e, ZR, RP), 'cava')
JF = cantos([(.985, .975), (.90, 1.045), (.66, 1.185), (.42, 1.310), (.24, 1.375), (.04, 1.408), (-.25, 1.420), (-.530, 1.418), (-.470, .998), (.40, .978)], .03); JT = cantos([(-.490, 1.418), (-1.00, 1.408), (-1.170, 1.380), (-1.235, 1.150), (-1.140, 1.022), (-.90, 1.010), (-.450, 1.002)], .10, 7)
recorte('lado', JT, 'borracha'); recorte('lado', JF, 'borracha')
recorte('lado', cantos([(.780, .998), (.74, 1.115), (.655, 1.163), (.42, 1.286), (.235, 1.350), (.04, 1.382), (-.25, 1.394), (-.438, 1.393), (-.388, 1.020)], .025), 'vidro', ('borracha',)); recorte('lado', encolher(JT, .020), 'vidro', ('borracha',))
linha('lado', suave([(-.528, 1.442), (-.500, 1.22), (-.470, .99), (-.452, .80), (-.450, .56), (-.445, .42), (-.425, .345), (-.37, .318)], 3, False), .005)
linha('lado', suave([(.985, .955), (.900, .86), (.868, .74), (.858, .58), (.838, .43), (.80, .345), (.72, .318), (.30, .315), (-.38, .318)], 3, False), .005)
recorte('lado', cantos([(.955, .745), (.955, .772), (1.020, .772), (1.020, .745)], .008), 'pisca', ('pintura',)); linha('lado', [(-.74, .487), (-.665, .487)], .012, 'refletor')
recorte('lado', [(EIXO - RP - .004, .10), (EIXO - RP - .008, .205), (-EIXO + RP + .008, .205), (-EIXO + RP + .004, .10)], 'plastico', ('pintura',))
linha("lado", suave([(EIXO + RP - .016, .545), (1.66, .585), (1.72, .615)], 3, False), .005); linha('lado', suave([(-EIXO - RP + .020, .600), (-1.66, .668), (-1.78, .690), (-1.90, .696)], 3, False), .005)
# ---- frente: farois puxados para tras, emblema no capo e grelha grande em trapezio
FN = lambda c: c.y > 1.15; NOVA = ('pintura', 'junta')
FAROL = suave([(.415, .672), (.450, .618), (.56, .606), (.69, .642), (.80, .722), (.856, .822), (.818, .870), (.70, .862), (.58, .824), (.465, .752)], 3)
recorte('frente', FAROL, 'aro_farol', ('pintura',), lambda c: c.y > 1.35, -.02); recorte('frente', encolher(FAROL, .006), 'farol_', ('aro_farol',), None, -.02)
recorte('frente', cantos([(-.01, .598), (.305, .606), (.372, .690), (.345, .712), (-.01, .722)], .018), 'grelha', NOVA, FN)
linha('frente', suave([(-.01, .742), (.20, .738), (.33, .730), (.41, .738), (.478, .764)], 3, False), .005, filtro=FN)
recorte('frente', cantos([(-.01, .238), (.360, .238), (.430, .345), (.400, .372), (-.01, .378)], .022), 'grelha_baixa', NOVA, FN); recorte('frente', cantos([(.560, .262), (.720, .285), (.735, .368), (.590, .352)], .022), 'nev_', NOVA, FN)
recorte('frente', [(-.01, .10), (.95, .10), (.95, .190), (-.01, .190)], 'plastico', NOVA, FN)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .75
recorte('cima', [(-.01, 1.130), (.25, 1.115), (.48, 1.065), (.63, .990), (.735, .875), (.700, .80), (.585, .925), (.44, .985), (.25, 1.025), (-.01, 1.040)], 'plastico', ('pintura',), CP)
recorte('cima', [(-.01, 1.050), (.25, 1.034), (.44, .990), (.590, .922), (.712, .815), (.680, .60), (.635, .38), (.595, .190), (.42, .222), (.20, .248), (-.01, .256)], 'borracha', ('pintura', 'plastico'), CP); recorte('cima', [(-.01, 1.016), (.25, 1.000), (.43, .958), (.572, .892), (.684, .792), (.654, .60), (.611, .39), (.575, .216), (.42, .246), (.20, .272), (-.01, .280)], 'vidro', ('borracha',), CP)
linha('cima', suave([(.760, .97), (.770, 1.10), (.760, 1.25), (.742, 1.37)], 4, False), .005, filtro=CP)
# ---- traseira: oculo largo com moldura preta e farolins altos ao lado
TR = lambda c: c.y < -1.30
recorte('lado', suave([(-1.500, 1.408), (-1.530, 1.33), (-1.585, 1.20), (-1.630, 1.09), (-1.665, 1.015), (-1.740, .965), (-1.85, .925), (-2.4, .900), (-2.4, 1.408)], 1), 'canto_t', ('pintura',), TR, -.2)
MALA = cantos([(-.01, .690), (.600, .690), (.640, .735), (.655, .930), (.560, 1.300), (.515, 1.415), (-.01, 1.425)], .03)
recorte('tras', cantos([(-.01, .962), (.45, .962), (.620, .925), (.655, .935), (.560, 1.300), (.520, 1.398), (-.01, 1.408)], .02), 'borracha', ('pintura', 'canto_t'), TR)
recorte('tras', cantos([(-.01, .992), (.44, .994), (.548, 1.012), (.490, 1.270), (.455, 1.350), (-.01, 1.362)], .04), 'vidro', ('borracha',), TR)
recorte('tras', [(.628, .85), (.628, .932), (.655, .940), (.40, 1.42), (.40, 1.45), (1.0, 1.45), (1.0, .85)], 'aro_t', ('canto_t',), TR, -.2)
recorte('tras', [(.40, .85), (1.0, .85), (1.0, 1.085), (.40, 1.085)], 'luz_presenca', ('aro_t',), TR, -.2); recorte('tras', [(.40, 1.092), (1.0, 1.092), (1.0, 1.165), (.40, 1.165)], 'pisca', ('aro_t',), TR, -.2); recorte('tras', [(.40, 1.172), (1.0, 1.172), (1.0, 1.45), (.40, 1.45)], 'luz_travao', ('aro_t',), TR, -.2)
linha('tras', suave([(-.01, .690), (.30, .690), (.560, .694), (.625, .716), (.648, .76), (.656, .85), (.650, .925)], 3, False), .006, 'junta', ('pintura',), TR); linha('tras', [(.628, .714), (.72, .705), (.90, .700)], .005, 'junta', ('pintura',), TR)
recorte('tras', cantos([(-.01, .478), (.300, .478), (.320, .628), (-.01, .636)], .03), 'nicho', ('pintura',), TR); linha('tras', [(-.01, .330), (.35, .334), (.66, .350)], .005, 'junta', ('pintura',), TR)
recorte('tras', cantos([(.440, .262), (.690, .290), (.690, .325), (.470, .298)], .008), 'refletor', ('pintura',), TR)
recorte('tras', [(-.01, .10), (.95, .10), (.95, .190), (-.01, .190)], 'plastico', ('pintura',), TR)
montar()
K.COR.update(pintura=((.78, .78, .77), 0, .30), vidro=((.012, .014, .016), 0, .03), borracha=((.006, .006, .007), 0, .10), junta=((.004, .004, .004), 0, .9), plastico=((.020, .020, .021), 0, .55), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.19, .003, .005), 0, .07), luz_travao=((.22, .003, .005), 0, .07), luz_pisca_esq=((.24, .012, .008), 0, .08), luz_pisca_dir=((.24, .012, .008), 0, .08), luz_marcha_atras=((.55, .55, .57), .1, .10), refletor=((.35, .006, .006), 0, .2),
    jante=((.62, .63, .65), .7, .28), jante_escura=((.05, .05, .053), .5, .4), pneu=((.014, .014, .014), 0, .85), pneu_sulco=((.004, .004, .004), 0, .9), farol_fundo=((.62, .63, .65), .7, .22), emblema=((.24, .006, .010), .2, .25), fumado=((.02, .02, .022), .3, .15))
lente('farol_vidro', .16); une('pintura', 'canto_t'); une('fumado', 'aro_farol', 'aro_t')
lisas('pintura', 'plastico', 'fumado', 'luz_presenca', 'luz_travao', 'refletor'); lisas('vidro', desvio=-.002); relevo('borracha', -.001, 'borracha')
piscas('pisca'); relevo('junta', -.005, 'junta'); relevo('grelha', -.030, 'junta', 'plastico'); relevo('grelha_baixa', -.050, 'junta', 'plastico'); relevo('nev_', -.030, 'junta', 'plastico'); relevo('nicho', -.012, 'pintura')
relevo('farol_', -.085, 'farol_fundo', 'fumado'); v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
for z, x1 in ((.268, .372), (.300, .392), (.332, .412)): barra(passos(-x1, x1, 20), z, .0060, .03, 'plastico', -.012)
for z, x1 in ((.622, .305), (.643, .322), (.664, .338), (.685, .352), (.703, .345)): barra(passos(-x1, x1, 20), z, .0030, .02, 'plastico', -.010)
for x in passos(-.33, .33, 22): z0 = .606 + max(0, abs(x) - .30) * 1.2; y = _acha(x, .66, 1) - .014; K.tubo([(x, _acha(x, z0, 1) - .016, z0), (x, _acha(x, .712, 1) - .016, .712)], .0026, 'plastico', 5)      # rede da grelha
K.tubo([(x, _acha(x, z, 1) + .001, z) for x, z in suave([(-.372, .690), (-.345, .712), (-.18, .719), (0, .722), (.18, .719), (.345, .712), (.372, .690), (.305, .606), (.15, .600), (0, .598), (-.15, .600), (-.305, .606)], 3)], .0045, 'cromado', 6, True)
def deitado(s, x, z, k=.75):      # vira o farol para acompanhar a chapa, que ali e quase deitada
    p = lambda a, c: Vector((a, _acha(a, c, 1), c)); n = (p(x, z + .02) - p(x, z - .02)).cross(p(x + .02, z) - p(x - .02, z)); n = n if n.y > 0 else -n; n = (n.normalized() * k + Vector((0, 1 - k, 0))).normalized(); return Vector((0, 1, 0)).rotation_difference(Vector((s * n.x, n.y, n.z))).to_matrix().to_4x4()
barra(passos(-.72, .72, 36), .186, .012, .05, 'plastico', .010)
for s in (-1, 1):
    optica(s, .522, .692, .056, fundo=.050, dentro=.022, aro='farol_fundo', R=deitado(s, .522, .692)); optica(s, .652, .756, .062, aro='farol_fundo', fundo=.052, dentro=.034, R=deitado(s, .652, .756))
    y = _acha(.700, .800, 1) - .055; K.torno((s * .700, y, .800), [(-.010, .006), (0, .014), (.004, .010), (.006, .0005)], 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq', K.rot(-24, 0, -s * 40), 20, frente=False)
    optica(s, .645, .322, .036, fundo=.022, dentro=.010, R=K.rot(0, 0, -s * 22)); espelho(s, .800, 1.055, .165, .070, 'plastico'); puxador(s, -.300, .895, 'plastico', .080)
    K.torno((s * .20, 1.36, _cima(.20, 1.36)), [(-.004, .011), (.006, .009), (.010, .0005)], 'junta', K.rot(90), 12, frente=False)
escovas(((-.58, .965, .04, 1.040), (.05, 1.035, .55, .905))); K.ponteira(-.440, -1.880, .190, .026, .22)
h = _cima(0, -1.30); K.loft([[(q * w, y, z) for q, y, z in ((-1, y0, h - .006), (-.5, y0 - .01, h + t * .6), (0, y0 - .012, h + t), (.5, y0 - .01, h + t * .6), (1, y0, h - .006))] for y0, w, t in ((-1.24, .004, .002), (-1.30, .020, .022), (-1.37, .022, .046), (-1.42, .014, .060), (-1.425, .003, .058))], 'plastico', 1, True)      # antena em barbatana
K.tubo([(-.03, _acha(0, 1.000, -1) - .014, 1.000), (.16, _acha(.16, 1.020, -1) - .014, 1.020), (.40, _acha(.40, 1.028, -1) - .012, 1.028)], .008, 'junta', 6); K.torno((-.03, _acha(0, .992, -1) - .008, .995), [(-.022, .0005), (-.020, .024), (.012, .030)], 'plastico', None, 20)
aba(-1.44, -1.640, .530, cai=-.004); tampa_deposito(-1.380, .835, .070)
def emblema_fiat(z, s, r):      # disco vermelho com aro cromado
    y = _acha(0, z, s) + s * .004; T = K.rot(38) @ K.rot(0, 0, 180) if s > 0 else K.rot(-10)
    K.torno((0, y, z), [(.010, r), (-.004, r), (-.007, r * .93), (-.004, r * .80)], 'cromado', T, 40, frente=True); K.torno((0, y, z), [(-.0035, r * .82), (-.0050, .0005)], 'emblema', T, 32, frente=True); K.texto('FIAT', tuple(Vector((0, y, z)) + T.to_3x3() @ Vector((0, -.0055, 0))), r * .56, 'cromado', T, .002, .0, True, 1.2)
emblema_fiat(.664, 1, .044); emblema_fiat(.880, -1, .044); K.texto('Punto', (.440, _acha(.440, .800, -1) - .003, .800), .042, 'cromado', None, .004, .35)
K.NOME = 'PUNTO'; ext = fechar([[.480, 1, 0], [.553, -1, 0]], (1.30, 3.40))
# ---- roda 185/65 R15 com cinco raios duplos claros
vazio('roda'); J = .2090; pneu(PNEU, J, .092); K.torno((0, 0, 0), [(.044, .066), (.062, .064), (.070, .056), (.072, .040), (.070, .0005)], 'jante', R_, 40, frente=False); para_fora()
for i in range(5):
    a = i * 2 * math.pi / 5
    for q in (-1, 1): raio(a, ((.040, .014, .068, q * .016), (.085, .012, .075, q * .019), (.135, .013, .080, q * .026), (J - .010, .017, .086, q * .036)))
for i in range(4): a = (i + .5) * math.pi / 2; K.torno((.070, .049 * math.cos(a), .049 * math.sin(a)), [(.0, .008), (.006, .007), (.006, .0005)], 'jante_escura', R_, 6, frente=False)
K.torno((.0705, 0, 0), [(0, .027), (.003, .026), (.003, .0005)], 'emblema', R_, 24, frente=False); para_fora()
exportar('gpunto', ext, .135)
