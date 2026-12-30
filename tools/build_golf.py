#!/usr/bin/env python3
"""Modela de raiz um Volkswagen Golf IV TDI PD150 de 3 portas (carrocaria, jantes, luzes) e exporta-o no formato do jogo.
Uso: build_golf.py saida.glb        (precisa de bpy, numpy, scipy, scikit-image e shapely)
O metodo e as pecas comuns estao em carroca.py. Medidas da ficha publica (4,149 x 1,735 x 1,439 m; 2,511 m entre eixos) e proporcoes tiradas a olho de fotografias.
Eixos: frente = +Y, direita = +X, chao em z = 0, metros."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from carroca import *; import carroca as C
EIXO, RP, PNEU, ZR = 1.2555, .338, .3172, .307
TOPO = curva([(-2.20, 1.27), (-1.80, 1.345), (-1.55, 1.380), (-1.224, 1.408), (-.863, 1.424), (-.539, 1.430), (-.286, 1.426), (-.033, 1.411), (.147, 1.383), (.273, 1.348), (.40, 1.287), (.58, 1.193), (.76, 1.083), (.923, .972), (1.013, .938), (1.229, .911), (1.482, .868), (1.62, .838), (1.734, .806), (1.82, .775), (1.886, .744), (1.95, .705), (2.05, .635), (2.15, .56)])
FRENTE = curva([(.05, 1.92), (.17, 2.020), (.20, 2.046), (.26, 2.066), (.34, 2.080), (.42, 2.088), (.478, 2.086), (.515, 2.066), (.545, 2.036), (.60, 2.002), (.66, 1.965), (.72, 1.915), (.80, 1.82), (.90, 1.62), (1.5, .90)])
TRAS = curva([(.05, 1.82), (.17, 1.93), (.21, 1.975), (.27, 2.008), (.35, 2.038), (.43, 2.056), (.52, 2.061), (.59, 2.050), (.632, 2.018), (.66, 1.978), (.70, 1.955), (.83, 1.946), (.92, 1.930), (.97, 1.898), (1.02, 1.858), (1.107, 1.785), (1.23, 1.688), (1.345, 1.592), (1.50, 1.45)])
LARGO = curva([(.05, .78), (.17, .838), (.24, .853), (.36, .864), (.50, .868), (.64, .867), (.76, .860), (.86, .846), (.94, .823), (1.05, .780), (1.20, .716), (1.32, .655), (1.42, .595), (1.55, .52)])
def forma(x, y, z):
    a = np.abs(x); u = a / .867
    cava = sum(.017 * np.exp(-((np.hypot(y - s * EIXO, z - ZR) - RP - .025) / .055) ** 2) for s in (-1, 1)) * (z < .95)
    aperto = .055 * np.clip((y - .85) / 1.2, 0, 1) ** 1.8 + (.022 + .030 * np.clip((z - .75) / .5, 0, 1)) * np.clip((-y - .9) / 1.1, 0, 1) ** 1.5
    lado = a - LARGO(z) - cava + aperto
    frente = y - FRENTE(z) + .055 * u ** 2 + .30 * u ** 6
    tras = -y - TRAS(z) + .035 * u ** 2 + .20 * u ** 7
    vidro = np.clip((y - .10) / .6, 0, 1) * .13 * (a / .7) ** 2
    capo = np.clip((y - .92) / .3, 0, 1); topo = z - TOPO(y + vidro * (1 - capo * .5)) + (.022 + .022 * capo) * (a / .65) ** 2.4
    topo = topo - .004 * capo * np.exp(-((a - .40 - .05 * np.clip(1.95 - y, 0, 1)) / .035) ** 2)      # vincos do capo
    topo = topo * np.where((y > .10) & (y < 1.0), .86, 1.0)
    return smax([smax([lado, topo], .075), smax([frente, tras, .165 - z], .03)], .045)
corpo(forma, EIXO, RP, ZR)
S = lambda px, py: ((610.5 - px) / 280, .9 + (361 - py) / 280)      # pontos lidos na vista de perfil (vidros)
# ---- vista de lado: quatro portas
for e in (EIXO, -EIXO): recorte('lado', circulo(e, ZR, RP), 'cava')
# porta comprida e vidro fixo atras, com o canto de baixo redondo
JF = cantos([(.722, .885), (.745, .935), (.655, 1.025), (.47, 1.150), (.252, 1.264), (.080, 1.318), (-.105, 1.340), (-.300, 1.350), (-.478, 1.354), (-.486, .925), (.15, .912)], .03); JT = cantos([(-.505, 1.354), (-.80, 1.348), (-1.00, 1.340), (-1.150, 1.322), (-1.345, .985), (-1.335, .938), (-1.00, .934), (-.506, .928)], .055, 6)
recorte('lado', JF, 'preto_brilhante'); recorte('lado', JT, 'preto_brilhante')
recorte('lado', encolher(JF, .020), 'vidro', ('preto_brilhante',)); recorte('lado', encolher(JT, .017), 'vidro', ('preto_brilhante',))
linha('lado', suave([(-.484, 1.385), (-.492, 1.20), (-.500, .97), (-.503, .80), (-.500, .56), (-.490, .42), (-.455, .315), (-.41, .297)], 3, False), .0045)
linha('lado', suave([(.850, .925), (.862, .80), (.865, .60), (.858, .44), (.845, .335), (.80, .300), (.60, .295), (.20, .295), (-.42, .297)], 3, False), .0045)
recorte('lado', [(EIXO - RP - .006, .165), (EIXO - RP - .012, .275), (.45, .262), (-.45, .262), (-EIXO + RP + .012, .275), (-EIXO + RP + .006, .165)], 'saia', ('pintura',)); recorte('lado', circulo(.935, .775, .036, 20, .017), 'pisca')
linha('lado', [(EIXO + RP - .01, .555), (1.72, .560), (1.84, .556)], .0045); linha('lado', [(-EIXO - RP + .02, .600), (-1.62, .640), (-1.80, .660), (-1.97, .664)], .0045)
# ---- frente
FN = lambda c: c.y > 1.15; NOVA = ('pintura', 'junta')
FAROL = suave([(.402, .640), (.412, .588), (.452, .561), (.58, .554), (.72, .556), (.95, .562), (.95, .742), (.72, .736), (.60, .733), (.486, .722), (.422, .696)], 3); recorte('lado', cantos([(1.846, .542), (1.800, .660), (1.812, .747), (2.3, .747), (2.3, .542)], .035), 'canto', ('pintura',), lambda c: c.x > .36, .02)
recorte('frente', FAROL, 'aro_farol', ('canto',), None, .02); recorte('frente', encolher(FAROL, .007), 'farol_', ('aro_farol',), None, .02)
recorte('frente', cantos([(-.01, .596), (.392, .596), (.384, .640), (.400, .703), (.20, .711), (-.01, .713)], .008), 'grelha', NOVA, FN)
linha('frente', suave([(-.01, .722), (.20, .720), (.42, .717), (.50, .731), (.60, .743), (.680, .753), (.716, .762)], 3, False), .0045, so=('pintura', 'canto'), filtro=FN); linha('frente', [(-.01, .582), (.385, .582), (.42, .552), (.47, .544), (.60, .540), (.78, .546)], .004, filtro=FN)
linha('frente', [(-.01, .490), (.40, .488), (.80, .484)], .0035, filtro=FN); recorte('frente', cantos([(-.01, .186), (.385, .186), (.385, .212), (-.01, .212)], .006), 'grelha_baixa', NOVA, FN)      # vinco do para-choques e fresta de baixo
recorte('frente', cantos([(-.01, .232), (.385, .232), (.398, .338), (-.01, .338)], .012), 'grelha_baixa', NOVA, FN); recorte('frente', cantos([(.418, .240), (.655, .252), (.672, .325), (.645, .345), (.410, .340)], .014), 'grelha_baixa', NOVA, FN)
recorte('frente', [(-.01, .10), (.95, .10), (.95, .178), (-.01, .178)], 'plastico', NOVA, FN)
# ---- capo e para-brisas, vistos de cima
CP = lambda c: c.z > .75
recorte('cima', [(-.01, 1.045), (.25, 1.030), (.48, .985), (.64, .915), (.735, .815), (.690, .765), (.595, .845), (.45, .905), (.25, .945), (-.01, .960)], 'plastico', ('pintura',), CP)
recorte('cima', [(-.01, .970), (.25, .955), (.45, .912), (.600, .850), (.700, .765), (.668, .58), (.625, .37), (.590, .210), (.42, .240), (.20, .266), (-.01, .274)], 'preto_brilhante', ('pintura', 'plastico'), CP); recorte('cima', [(-.01, .935), (.25, .920), (.44, .878), (.580, .818), (.668, .745), (.640, .58), (.598, .38), (.567, .242), (.42, .268), (.20, .293), (-.01, .300)], 'vidro', ('preto_brilhante',), CP)
linha('cima', suave([(.742, .86), (.768, 1.05), (.772, 1.25), (.762, 1.45), (.742, 1.62), (.722, 1.74), (.690, 1.835)], 4, False), .006, filtro=CP)
linha('cima', [(.555, -1.40), (.572, -.80), (.580, .0), (.575, .16)], .012, 'plastico', filtro=lambda c: c.z > 1.2)      # goteiras do tejadilho
# ---- traseira
TR = lambda c: c.y < -1.35
MALA = [(-.01, .652), (.470, .652), (.525, .676), (.548, .715), (.550, .905), (.716, .911), (.690, 1.00), (.645, 1.15), (.590, 1.335), (.560, 1.362), (-.01, 1.374)]
recorte('tras', MALA, 'mala', ('pintura',), TR); recorte('tras', [(-.01, .958), (.40, .960), (.610, .968), (.638, .985), (.636, 1.02), (.590, 1.16), (.545, 1.305), (.525, 1.335), (.48, 1.345), (-.01, 1.350)], 'preto_brilhante', ('mala',), TR)
recorte('tras', [(-.01, .980), (.40, .982), (.590, .990), (.613, 1.008), (.606, 1.05), (.566, 1.16), (.522, 1.292), (.502, 1.314), (.46, 1.324), (-.01, 1.329)], 'vidro', ('preto_brilhante',), TR)
# farolim: moldura escura, fumado em cima (pisca), vermelho ao meio e em baixo
recorte('lado', cantos([(-1.590, .660), (-1.632, .78), (-1.668, .872), (-1.700, .896), (-2.4, .900), (-2.4, .660)], .03), 'canto_t', ('pintura',), TR, 0.0); recorte('tras', cantos([(.556, .664), (.556, .899), (1.0, .899), (1.0, .664)], .012), 'aro_t', ('canto_t',), TR, 0.0)
FT = lambda z0, z1, x0=.563, x1=1.0: [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]
recorte('tras', FT(.671, .738), 'luz_presenca', ('aro_t',), TR, 0.0); recorte('tras', FT(.744, .786, .640), 'luz_travao', ('aro_t',), TR, 0.0); recorte('tras', FT(.744, .786, .563, .634), 'luz_marcha_atras', ('aro_t',), TR, 0.0); recorte('tras', FT(.792, .893), 'pisca', ('aro_t',), TR, 0.0)
linha('tras', MALA[1:-1], .0065, 'junta', ('pintura', 'mala', 'canto_t'), TR); linha('tras', [(-.01, .648), (.47, .648)], .008, 'junta', ('pintura', 'mala'), TR); linha('tras', [(.525, .676), (.56, .652), (.66, .645), (.95, .643)], .006, 'junta', ('pintura', 'canto_t'), TR)
linha('tras', [(.300, .580), (.60, .580), (.80, .582)], .0035, 'junta', ('pintura',), TR)      # vinco do para-choques
recorte('tras', cantos([(-.01, .10), (.95, .10), (.95, .182), (.62, .186), (-.01, .188)], .01), 'plastico', ('pintura',), TR)
montar()
K.COR.update(pintura=((.0035, .008, .034), .5, .24), vidro=((.012, .014, .016), 0, .03), junta=((.004, .004, .004), 0, .9), plastico=((.018, .018, .019), 0, .55), farol_vidro=((.6, .63, .66), 0, .03), luz_medios=((.85, .87, .9), .6, .12), luz_presenca=((.11, .002, .003), 0, .06), luz_travao=((.15, .002, .003), 0, .06), luz_pisca_esq=((.026, .013, .011), 0, .06), luz_pisca_dir=((.026, .013, .011), 0, .06), luz_marcha_atras=((.055, .040, .040), 0, .08),
    jante=((.36, .36, .365), .85, .26), jante_escura=((.05, .05, .053), .5, .4), pneu=((.014, .014, .014), 0, .85), pneu_sulco=((.004, .004, .004), 0, .9), farol_fundo=((.16, .165, .17), .7, .25), emblema=((.012, .012, .014), .3, .25), fumado=((.02, .02, .022), .3, .15), vermelho_tdi=((.55, .008, .010), .1, .25))
lente('farol_vidro', .14); une('pintura', 'mala', 'canto', 'canto_t'); une('fumado', 'aro_farol', 'aro_t')
lisas('pintura', 'preto_brilhante', 'plastico', 'luz_marcha_atras', 'fumado', 'luz_presenca', 'luz_travao'); lisas('vidro')
piscas('pisca'); relevo('junta', -.006, 'junta'); relevo('saia', .018, 'pintura'); relevo('grelha', -.035, 'junta', 'plastico'); relevo('grelha_baixa', -.05, 'junta', 'plastico'); 
relevo('farol_', -.085, 'farol_fundo', 'fumado'); v, f, nn = zona('farol_', .001); obj('farol_vidro', v, f, 'farol_vidro', nn)
from carroca import _acha, _lado, _cima, _vira
for z in (.620, .650, .680): barra(passos(-.386, .386, 24), z, .0085, .03, 'pintura', -.004)
for s in (-1, 1):
    optica(s, .492, .641, .064, fundo=.048, dentro=.020, aro='fumado'); optica(s, .690, .648, .070, fundo=.048, dentro=.024, aro='fumado')      # medios e maximos
    for z, r in ((.600, .026), (.682, .024)): optica(s, .592, z, r, fundo=.022, dentro=.022, lupa=False, aro='fumado')      # pisca e nevoeiro, um por cima do outro
    y = _acha(.592, .682, 1) - .030; K.torno((s * .592, y, .682), [(0, .012), (.008, .009), (.012, .0005)], 'luz_pisca_dir' if s > 0 else 'luz_pisca_esq', K.rot(-8, 0, -s * 10), 16, frente=False)
    for i in range(4): z = .250 + i * .025; K.tubo([(s * x, _acha(x, z, 1) - .022, z) for x in passos(0, .385, 8)], .0035, 'plastico', 5); K.tubo([(s * x, _acha(x, z + .006, 1) - .022, z + .006) for x in passos(.425, .652, 6)], .0035, 'plastico', 5)
    espelho(s, .642, .985, .182, .080)
    for e in (EIXO, -EIXO): aba_cava(s, e)
    puxador(s, -.345, .800)
    for ya, yb in ((-.482, .835), (-.840, -.522)): faixa(passos(ya, yb, 10), .545, .020, .010, 'pintura', s)
    K.torno((s * .22, 1.17, _cima(.22, 1.17)), [(-.004, .011), (.006, .009), (.010, .0005)], 'junta', K.rot(90), 12, frente=False); K.ponteira(-.500 + s * .038, -2.030, .182, .030, .30)
    faixa(passos(-.82, .82, 16), .232, .030, .020, 'pintura', s, 1)      # saia lateral
escovas(((-.56, .885, .05, .955), (.03, .950, .58, .800))); antena(-1.42)
K.tubo([(.03, _acha(0, .985, -1) - .014, .985), (.20, _acha(.20, 1.012, -1) - .014, 1.012), (.44, _acha(.44, 1.022, -1) - .012, 1.022)], .007, 'junta', 6); K.torno((.03, _acha(0, .975, -1) - .010, .978), [(-.022, .0005), (-.020, .022), (.012, .028)], 'plastico', None, 20)
aba(-1.40, -1.740, .600, cai=-.036); tampa_deposito(-1.530, .845, .067)
q = redondo((0, .770), (.085, .024), .5); K.loft([[(x * k, _acha(x * k, .770 + (z - .770) * k, -1) - d, .770 + (z - .770) * k) for x, z in q] for k, d in ((1, .001), (.94, .004), (.88, .001))], 'junta', 0, False); _vira(lambda n: -n.y); K.caixa((0, _acha(0, .778, -1) - .002, .776), (.115, .012, .018), 'pintura', .005)      # pega da mala
emblema_vw(.660, 1, .068); emblema_vw(.868, -1, .054); K.texto('GOLF', (-.40, _acha(.40, .845, -1) - .003, .845), .030, 'cromado', None, .005, .0, True, 1.12); K.texto('TDI', (.415, _acha(.415, .845, -1) - .003, .845), .034, 'vermelho_tdi', None, .005, .2)
K.NOME = 'TDI'; ext = fechar([[.430, 1, 0], [.500, -1, 0]])
# ---- roda de 17 polegadas, cinco raios largos e direitos, centro com o emblema
vazio('roda'); J = .2320; pneu(PNEU, J); K.torno((0, 0, 0), [(.050, .078), (.070, .076), (.080, .066), (.082, .050), (.078, .036), (.078, .0005)], 'jante', R_, 40, frente=False); para_fora()
for i in range(5):
    a = i * 2 * math.pi / 5; raio(a, ((.040, .036, .074, 0), (.080, .038, .083, 0), (.130, .041, .090, 0), (.185, .045, .095, 0), (J - .010, .056, .100, 0)))
for i in range(5): a = (i + .5) * 2 * math.pi / 5 + math.pi / 2; K.torno((.076, .056 * math.cos(a), .056 * math.sin(a)), [(.0, .009), (.006, .008), (.006, .0005)], 'junta', R_, 8, frente=False)
K.torno((.0785, 0, 0), [(0, .034), (.004, .033), (.004, .0005)], 'emblema', R_, 28, frente=False); para_fora(); K.torno((.0785, 0, 0), [(.004, .034), (.007, .032), (.004, .029)], 'cromado', R_, 28, frente=False); para_fora()
for P in ([(-.36, .74), (0, .10), (.36, .74)], [(-.76, .30), (-.38, -.70), (0, .0), (.38, -.70), (.76, .30)]): K.tubo([(.0845, a * .028, c * .028) for a, c in P], .0022, 'cromado', 5)
exportar('golf', ext, .160)
