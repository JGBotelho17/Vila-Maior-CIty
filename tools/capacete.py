"""Capacete integral de corrida para o condutor dos carros, desenhado de raiz e sem marcas. Usado por build_condutor.py.
A casca e uma superficie por direcoes a partir do centro da cabeca: latitude 'la' e longitude 'lo' (0 a frente). O relevo grande fica na malha e o fino na imagem de relevo.
Imagens: metade de cima da folha, a casca; faixa de baixo, que a casca nao usa, a viseira e as cores lisas."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
V = lambda *a: np.array(a, float)
CAP = V(0,1.655,-.060); PY = np.pi
# perfis em metros a partir do centro: (para fora, altura), de cima para baixo
FRENTE = [(.050,.1422),(.096,.119),(.128,.080),(.144,.040),(.151,.0),(.156,-.036),(.166,-.064),(.166,-.092),(.154,-.118),(.135,-.140)]
LADO = [(.050,.1410),(.087,.117),(.110,.078),(.121,.038),(.125,.0),(.124,-.040),(.119,-.080),(.112,-.115),(.104,-.145)]
TRAS = [(.052,.1420),(.102,.121),(.137,.083),(.153,.038),(.156,.0),(.150,-.040),(.139,-.078),(.127,-.108),(.115,-.140)]
def perfil(p): a = np.array([np.arctan2(y, x) for x, y in p][::-1]); r = np.array([np.hypot(*q) for q in p][::-1]); a = np.r_[-PY/2, a, PY/2, PY-a[-1]]; r = np.r_[r[0], r, .1508, r[-1]]; return PchipInterpolator(a, r)
PF, PL, PT = perfil(FRENTE), perfil(LADO), perfil(TRAS)
def sm(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def dire(la, lo): return np.stack([np.cos(la)*np.sin(lo), np.sin(la), -np.cos(la)*np.cos(lo)], -1)
def liso(la, lo): c, s = np.cos(lo), np.abs(np.sin(lo)); q = 2.12; return ((np.abs(c)/np.where(c > 0, PF(la), PT(la)))**q+(s/PL(la))**q)**(-1/q)
EIXO = (1.37, .045)      # onde a viseira roda, ao lado
def faixa(lo): a = np.clip(np.abs(lo)/1.52, 0, 1); ci = .405-.215*a**3.2; ba = -.265+.185*a**2.6; return (ci+ba)/2, (ci-ba)/2*(1-a**9)**.5
def visor(la, lo): m, h = faixa(lo); return np.where(np.abs(lo) < 1.52, h-np.abs(la-m), -.2)      # > 0 dentro da viseira, em radianos
def corte(lo): a = np.abs(lo); return np.arctan2(-.127+.020*sm(.55,1.5,a)-.004*sm(2.0,2.9,a), np.where(a < PY/2, .152-.036*(a/(PY/2))**2, .116+.012*((a-PY/2)/(PY/2))))      # bordo de baixo
def topo(la, lo): d = dire(la, lo); r = liso(la, lo); return d[...,0]*r, .148*np.arctan2(-d[...,2], d[...,1])      # de lado e para a frente, em metros sobre o alto
def duto(la, lo):      # as duas entradas de ar no alto: altura, boca
    x, s = topo(la, lo); k = np.clip((s-.034)/.090, 0, 1); w = .0060+.0085*k**.7; u = (np.abs(x)-.040+.006*(1-k))/w; cor = np.clip(1-u**4, 0, 1)**.6*(np.abs(u) < 1)
    return .0078*k**.8*cor*sm(.1270,.1205,s)*(s > .034), sm(.86,.74,np.abs(u))*sm(.1205,.1225,s)*sm(.1330,.1305,s)
def caixa(la, lo, a0, b0, la0, h, e=.012): return np.minimum(sm(-e, e, b0-np.abs(np.abs(lo)-a0)), sm(-e, e, h-np.abs(la-la0)))
def bocas(la, lo):      # rasgos da queixeira e saidas atras
    q = caixa(la, lo, 0, .27, -.555, .050); l = caixa(la, lo+0, .56, .13, -.500+.10*(np.abs(lo)-.56), .034); t = caixa(la, lo, PY-.42, .20, .235, .030); return q, l, t
def relevo(la, lo):      # o que sai ou entra na casca, em metros
    q, l, t = bocas(la, lo); d, b = duto(la, lo); ab = PY-np.abs(lo); v = visor(la, lo)
    aba = .0070*sm(.25,.34,la)*sm(.80,.42,la)*sm(1.15,.75,ab)
    r = d-.0025*b*sm(.1235,.1275,topo(la, lo)[1])+aba-.005*np.maximum(np.maximum(q, l), t); return r+.0028*sm(-.24,-.10,v)*sm(-.01,-.075,v)*(la < 0)*sm(1.35,.85,np.abs(lo))      # labio por baixo da viseira
def fino(la, lo): v = visor(la, lo); return -.0011*sm(-.031,-.022,v)+.0009*sm(.047,.036,la-corte(lo))      # degraus finos, so na imagem: na malha reduzida ficavam aos altos e baixos
def malha():      # [(vertices, uv, triangulos, normais)] no espaco do MakeHuman
    out = []
    def g(a, b): i = np.arange((a-1)*b).reshape(a-1, b)[:, :-1].ravel(); return np.vstack([np.c_[i, i+b, i+b+1], np.c_[i, i+b+1, i+1]])
    def fim(v, uv, f, c=CAP, vira=None):
        q = np.cross(v[f[:,1]]-v[f[:,0]], v[f[:,2]]-v[f[:,0]]); s = (((v[f].mean(1)-c) if vira is None else vira)*q).sum(); f = f if s > 0 else f[:, ::-1]; out.append((v, uv, f))
    nu, nv = 540, 320; lo = np.linspace(-PY, PY, nu+1); t = np.linspace(0, 1, nv)[:,None]; la = PY/2-.003+(corte(lo)-PY/2+.003)*t; LO = np.tile(lo, (nv,1)); S = CAP+dire(la, LO)*(liso(la, LO)+relevo(la, LO))[...,None]
    fim(S.reshape(-1,3), np.stack([LO/(2*PY)+.5, .5-la/PY], -1).reshape(-1,2), g(nv, nu+1))
    e = S[-1][::9]; m = V(0,e[:,1].mean(),CAP[2]+.004); A = lambda k, y: e+(m-e)*V(k,0,k)+V(0,y,0); n = len(e)
    tr = [A(0,0), A(-.004,-.0025), A(.008,-.0055), A(.035,-.0055), A(.045,-.002)]; fim(np.vstack(tr), np.tile(COR['borracha'], (n*5,1)), g(5, n), vira=V(0,-1,0))
    al = [A(.045,-.002), A(.07,-.010), A(.13,-.0145), A(.21,-.012), A(.29,-.001), A(.40,.03), A(.60,.05)]; fim(np.vstack(al), np.tile(COR['forro'], (n*7,1)), g(7, n), vira=V(0,-1,0))      # almofada do pescoco
    na, nb = 73, 17; a = np.sin(np.linspace(-1,1,na)*1.35)/np.sin(1.35)*1.505; b = np.sin(np.linspace(-1,1,nb)*1.3)/np.sin(1.3); LO = np.tile(a, (nb,1)); m_, h = faixa(a); la = m_+h*b[:,None]*.985
    bo = np.minimum((1-np.abs(b[:,None]))/.10, ((1.505-np.abs(a))/.06)).clip(0,1); r = liso(la, LO)+.0002+.0040*np.sin(bo*PY/2)**.7+.0025*(1-(b[:,None])**2)*np.cos(a/1.52*PY/2)      # viseira, um pouco mais redonda do que a casca
    fim((CAP+dire(la, LO)*r[...,None]).reshape(-1,3), np.stack([np.tile(np.linspace(0,1,na), (nb,1))*(VX[1]-VX[0])+VX[0], np.tile((1-(b[:,None]+1)/2)*(VX[3]-VX[2])+VX[2], (1,na))], -1).reshape(-1,2), g(nb, na))
    def disco(la0, lo0, ps, cor, k=20):
        d = dire(np.array(la0), np.array(lo0)); e = 1e-3; p = lambda a, b: dire(np.array(a), np.array(b))*liso(np.array(a), np.array(b)); u = p(la0,lo0+e)-p(la0,lo0-e); w = p(la0+e,lo0)-p(la0-e,lo0); nz = lambda x: x/np.linalg.norm(x); u, w = nz(u), nz(w); n = np.cross(u, w); n = n if n@d > 0 else -n; an = np.linspace(0, 2*PY, k+1); c = CAP+p(la0,lo0)
        fim(np.vstack([c+(u*np.cos(an)[:,None]+w*np.sin(an)[:,None])*r+n*h for r, h in ps]), np.vstack([np.tile(COR[q], (k+1,1)) for q in cor]), g(len(ps), k+1), c=c-n*.02)
    for x in (-1,1):
        disco(EIXO[1], x*EIXO[0], [(.0225,.002),(.0222,.0068),(.0200,.0084),(.0125,.0086)], ['plastico']*4); disco(EIXO[1], x*EIXO[0], [(.0125,.0086),(.0115,.0070),(.0080,.0070),(.0074,.0088),(.0,.0092)], ['borracha','borracha','metal','metal','metal'], 14)
        disco(-.33, x*2.30, [(.0085,.0),(.0085,.003),(.0045,.0035),(.0042,.009),(.0078,.010),(.0074,.0125),(.0,.0130)], ['metal']*7, 12)      # pinos do apoio do pescoco
    disco(-.222, .0, [(.0075,.002),(.0070,.0068),(.0,.0072)], ['plastico']*3, 12)      # patilha da viseira
    return out
# ------------------------------------------------------------------ imagens: cor, relevo e brilho (rugosidade no verde, metal no azul)
W, H_ = 2048, 1024; VX = (.02,.80,.800,.985)      # faixa da viseira, em uv
LISAS = {'borracha': ((.020,.020,.021), .72, 0), 'forro': ((.030,.030,.033), .95, 0), 'plastico': ((.030,.031,.034), .38, 0), 'metal': ((.62,.62,.64), .28, 1)}
COR = {k: V(.85+.035*i, .9) for i, k in enumerate(LISAS)}
def ruido(f, s): r = np.random.default_rng(s).normal(size=(H_, W)); r = gaussian_filter(r, f, mode=('nearest','wrap')); return r/r.std()
def imagens(pintura='branco'):
    lo, la = np.meshgrid((np.arange(W)+.5)/W*2*PY-PY, PY/2-(np.arange(H_)+.5)/H_*PY); a = np.abs(lo); r = liso(la, lo); x, s = topo(la, lo); v = visor(la, lo); m = lambda k, e=.0035: sm(-e, e, k)[...,None]
    BASE, FUNDO, RISCA, FIO = {'branco': (V(.43,.44,.45), V(.040,.042,.047), V(.50,.018,.022), V(.30,.31,.33)), 'preto': (V(.014,.015,.018), V(.050,.053,.060), V(.50,.018,.022), V(.55,.56,.58))}[pintura]
    c = np.tile(BASE, (H_,W,1)); ru = np.full((H_,W), .13); me = np.zeros((H_,W)); h = np.zeros((H_,W))
    def poe(k, cor, rug=None, met=None):
        nonlocal c, ru, me; c = c*(1-k)+cor*k
        if rug is not None: ru = ru*(1-k[...,0])+rug*k[...,0]
        if met is not None: me = me*(1-k[...,0])+met*k[...,0]
    # carbono: sarja de 2 por 2, em metros sobre a casca
    t = .0027; i, j = np.floor(lo*.135/t).astype(int), np.floor(la*.150/t).astype(int); tr = ((i+j) % 4 < 2); carb = (FUNDO*np.where(tr, 1.35, .70)[...,None])
    cu = -.74+1.02*sm(.50,2.75,a)+.05*np.sin(np.clip(a-.5,0,None)*2.2); larg = .030+.055*sm(.6,2.2,a)
    poe(m(cu-la), carb, .20); poe(m(la-cu)*m(cu+larg-la), RISCA); poe(m(la-cu-larg-.018)*m(cu+larg+.030-la), FIO)
    meio = .024-.010*sm(.05,-.16,s); alto = m(la-.42); poe(alto*m(meio-np.abs(x), .0006), carb, .20); poe(alto*m(np.abs(x)-meio, .0006)*m(meio+.0035-np.abs(x), .0006), RISCA)
    d, b = duto(la, lo); poe(m(d-.0006, .0004), V(.030,.031,.034), .34); poe(m(b-.5, .4), V(.006,.006,.007), .9)
    q, l, t_ = bocas(la, lo); fundo = np.maximum(np.maximum(q, l), t_); g1, g2 = np.abs(((lo*.135/.0052+la*.15/.0052) % 1)-.5), np.abs(((lo*.135/.0052-la*.15/.0052) % 1)-.5); rede = sm(.36,.44,np.maximum(g1, g2))
    poe(m(fundo-.45, .25), V(.006,.006,.007)*(1-rede[...,None])+V(.07,.07,.075)*rede[...,None], .6); h += .0010*rede*(fundo > .6)
    poe(m(v+.026), V(.016,.016,.017), .70)      # borracha a volta da viseira
    h += fino(la, lo)
    bo = la-corte(lo); poe(m(.040-bo), V(.016,.016,.017), .70)
    alt = gaussian_filter(relevo(la, lo), 2); oc = np.clip((gaussian_filter(alt, 12)-alt)/.0035, 0, 1); c = c*(1-.55*oc[...,None])      # sombra nos cantos
    tinta = (1-m(v+.03)[...,0])*(1-m(.045-bo)[...,0]); ru = ru+tinta*np.clip(.025*ruido(18,1)+.02*ruido(3,2), -.04, .08); ri = (ruido(1,5) > 3.3)*tinta; c = c*(1-.12*ri[...,None])
    # viseira: fumada e espelhada, com a pala contra o sol e a borda
    y0, y1, x0, x1 = int(VX[2]*H_), int(VX[3]*H_), int(VX[0]*W), int(VX[1]*W); c[y0-24:] = 0; ru[y0-24:] = .5; me[y0-24:] = 0; h[y0-24:] = 0
    Y, X = np.meshgrid(np.linspace(0,1,y1-y0), np.linspace(0,1,x1-x0), indexing='ij'); tom = V(.085,.105,.150)*(1-Y[...,None])+V(.120,.095,.075)*Y[...,None]; pala = sm(.255,.245,Y+.10*np.abs(2*X-1)**2)[...,None]; bd = sm(.985,.995,np.maximum(np.abs(2*Y-1), np.abs(2*X-1)))[...,None]
    c[y0:y1,x0:x1] = (tom*(1-pala)+V(.018,.018,.020)*pala)*(1-bd)+V(.02,.02,.02)*bd; ru[y0:y1,x0:x1] = .06+.10*pala[...,0]+.4*bd[...,0]; me[y0:y1,x0:x1] = .85*(1-pala[...,0])*(1-bd[...,0])
    for k in LISAS: u = COR[k]; yy, xx = int(u[1]*H_), int(u[0]*W); q_ = np.s_[yy-26:yy+26, xx-26:xx+26]; c[q_], ru[q_], me[q_] = LISAS[k]
    gx = -np.gradient(h, axis=1)/(2*PY/W*r*np.maximum(np.cos(la), .15)); gy = np.gradient(h, axis=0)/(PY/H_*r); N = np.stack([gx, gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    srgb = np.where(c <= .0031308, c*12.92, 1.055*np.clip(c, 1e-6, 1)**(1/2.4)-.055); return np.clip(srgb, 0, 1), N*.5+.5, np.stack([np.ones_like(ru), np.clip(ru, .04, 1), me], -1)
if __name__ == '__main__':      # ver so o capacete: python tools/capacete.py pintura saida.png
    import sys, bpy, cv2, tempfile, os
    from mathutils import Vector
    D = tempfile.mkdtemp(); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; mt = bpy.data.materials.new('m'); mt.use_nodes = True; nt = mt.node_tree; bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    def img(n, a, cs): p = os.path.join(D, n+'.png'); cv2.imwrite(p, (a[...,::-1]*255+.5).astype(np.uint8)); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.image.colorspace_settings.name = cs; return t
    c, n, o = imagens(sys.argv[1]); nt.links.new(img('c', c, 'sRGB').outputs[0], bs.inputs['Base Color']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(img('n', n, 'Non-Color').outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], bs.inputs['Normal']); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(img('o', o, 'Non-Color').outputs[0], sp.inputs[0]); nt.links.new(sp.outputs[1], bs.inputs['Roughness']); nt.links.new(sp.outputs[2], bs.inputs['Metallic'])
    for v, uv, f in malha():
        v = v-CAP; me = bpy.data.meshes.new('m'); me.from_pydata(np.c_[v[:,0], -v[:,2], v[:,1]].tolist(), [], f.tolist()); u = me.uv_layers.new(); u.data.foreach_set('uv', (uv[f]*V(1,-1)+V(0,1)).ravel()); me.polygons.foreach_set('use_smooth', [True]*len(f)); me.materials.append(mt); s.collection.objects.link(bpy.data.objects.new('m', me))
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; g = w.node_tree.nodes.new('ShaderNodeTexGradient'); mp = w.node_tree.nodes.new('ShaderNodeMapping'); tc = w.node_tree.nodes.new('ShaderNodeTexCoord'); mp.inputs[2].default_value = (0, 1.5708, 0); mp.inputs[1].default_value = (.5,0,0); cr = w.node_tree.nodes.new('ShaderNodeValToRGB'); L = w.node_tree.links; L.new(tc.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], g.inputs[0]); L.new(g.outputs[0], cr.inputs[0]); L.new(cr.outputs[0], bg.inputs[0])
    e = cr.color_ramp.elements; e[0].color = (.12,.12,.11,1); e[0].position = .47; e[1].color = (.75,.85,1,1); e[1].position = .53; x = e.new(1.0); x.color = (.12,.28,.70,1)
    su = bpy.data.lights.new('s', 'SUN'); su.energy = 3; su.angle = .02; so = bpy.data.objects.new('s', su); so.rotation_euler = (.7,-.5,.4); s.collection.objects.link(so); cam = bpy.data.cameras.new('c'); cam.lens = 85; co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co
    s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.use_denoising = False; s.render.resolution_x = s.render.resolution_y = 640; s.view_settings.view_transform = 'AgX'; fs = []
    for i, p in enumerate([(-.62,.75,.12), (-1.0,.05,.10), (-.55,-.80,.45), (0,1.0,.02)]): co.location = Vector(p); co.rotation_euler = (Vector((0,0,-.005))-co.location).to_track_quat('-Z','Y').to_euler(); s.render.filepath = os.path.join(D, '%d.png' % i); bpy.ops.render.render(write_still=True); fs.append(cv2.imread(s.render.filepath))
    cv2.imwrite(sys.argv[2], np.vstack([np.hstack(fs[:2]), np.hstack(fs[2:])]))
