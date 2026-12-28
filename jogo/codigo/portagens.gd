class_name Portagens extends Node3D
## Pracas de portagem da A32 e da A41: cobertura, ilhas, cabinas, barreiras e pagamento.
## O sitio, as vias, os sentidos e o tamanho vem do mapa e das Ortofotos 2021 da DGT; nos dados abertos as vias junto ao separador sao da Via Verde. Alturas, cores, letreiros e precos sao aproximados.
## Via Verde: passa-se sem parar e o valor sai sozinho. Outras vias: para-se junto a barreira, paga-se e ela abre. Em provas e fugas as barreiras ficam abertas e nada se paga.
signal cobrado(titulo: String, texto: String)
## centro, nome e preco em euros. Os mesmos centros estao em tools/build_map.py (PRACAS)
const SITIOS := [[-115, 2167, "Gião", 1], [-2866, -2348, "Sandim", 1], [-724, -647, "Canedo", 1]]
const MEIO := 20.0      # metade do comprimento da placa de betao
const COB := 8.0; const ALTO := 5.4      # meia cobertura ao longo da via, e altura livre
const LIVRE := 3.3      # largura livre de cada via
const BARRA := 4.0      # a barreira fica a esta distancia do meio da praca, para a frente
const FRENTE := 2.1; const ESPERA := 7.5      # do centro do carro ao para-choques; ate onde a maquina da pelo carro
const T_JOGADOR := 1.6; const T_CIVIL := 2.4; const T_PARTIDA := 12.0; const MULTA := 100
const FECHADA := 0; const A_PAGAR := 1; const ABERTA := 2; const PARTIDA := 3
class Via:
	var praca := 0; var est := 0; var verde := false; var linha: Vector3; var dir: Vector3; var lado: Vector3; var estado := 0; var t := 0.0; var abre := 0.0; var quem: Object = null; var ant := INF
	var braco: Node3D; var forma: CollisionShape3D; var luz: MeshInstance3D; var x := 0.0; var sent := 1.0
var p; var vias: Array[Via] = []; var centros: Array[Vector3] = []; var malhas: Array[ArrayMesh] = []; var focos: Array[OmniLight3D] = []; var info := ""; var pagas := 0; var gasto := 0; var mat: StandardMaterial3D; var mat_luz: ShaderMaterial

## antes de a rede de ruas ser feita: descobre as vias e baixa-lhes o limite, para o GPS preferir a Via Verde
func medir(principal) -> void:
	p = principal; var m: Mundo = p.mundo
	for i in SITIOS.size():
		var o := Vector3(SITIOS[i][0], m.altura(SITIOS[i][0], SITIOS[i][1]), SITIOS[i][1]); var l: Array[Via] = []
		for k in m.estradas.size():
			var e: Dictionary = m.estradas[k]
			if e.c != "motorway" or not e.o or float(e.w) > 8: continue
			var a := _corte(e.p, o)
			if a.is_empty() or a[0].distance_to(o) > 17: continue
			var v := Via.new(); v.praca = i; v.est = k; v.linha = a[0]; v.dir = a[1]; l.append(v)
		centros.append(o)
		if l.size() < 2: continue
		var d: Vector3 = l[0].dir; var r := d.cross(Vector3.UP)
		for v in l: v.x = (v.linha - o).dot(r); v.sent = signf(v.dir.dot(d)); v.lado = v.dir.cross(Vector3.UP)
		for s in [1.0, -1.0]:      # a via de dentro, encostada ao separador, e a da Via Verde
			var g := l.filter(func(v): return v.sent == s); g.sort_custom(func(a, b): return a.x * s < b.x * s)
			for k in g.size(): g[k].verde = k == 0; m.estradas[g[k].est].v = 60 if k == 0 else 45; vias.append(g[k])
static func _corte(q: Array, o: Vector3) -> Array:      # ponto da rua mais perto de 'o' e o sentido ai
	var melhor := 900.0; var r := []
	for i in q.size() - 1:
		var a := Vector3(q[i][0], q[i][1], q[i][2]); var b := Vector3(q[i + 1][0], q[i + 1][1], q[i + 1][2]); var c := Geometry3D.get_closest_point_to_segment(o, a, b); var d := c.distance_squared_to(o)
		if d < melhor: melhor = d; var u := b - a; u.y = 0; r = [c, u.normalized()]
	return r

# ------------------------------------------------------------------ construcao
var _o: Vector3; var _d: Vector3; var _r: Vector3; var _corpo: StaticBody3D; var _st: SurfaceTool; var _lz: SurfaceTool
const BETAO := Color(.31, .29, .255); const CINZA := Color(.30, .305, .31); const CLARO := Color(.47, .475, .475); const BRANCO := Color(.62, .62, .60); const PRETO := Color(.025, .025, .03); const VERDE := Color(.0, .27, .10); const AZUL := Color(.02, .10, .30); const TIJOLO := Color(.34, .17, .10); const VERM := Color(.62, .03, .03); const AMAR := Color(.85, .55, .03)

func preparar() -> void:
	mat = StandardMaterial3D.new(); mat.vertex_color_use_as_albedo = true; mat.roughness = .7
	mat_luz = ShaderMaterial.new(); mat_luz.shader = Shader.new(); mat_luz.shader.code = "shader_type spatial; global uniform float noite; void fragment(){ ALBEDO=COLOR.rgb*.6; ROUGHNESS=.4; EMISSION=COLOR.rgb*mix(.5, 1.6, noite); }"
	for i in SITIOS.size():
		var l := vias.filter(func(v): return v.praca == i)
		if l.is_empty(): continue
		l.sort_custom(func(a, b): return a.x < b.x); _praca(i, l)
## x de uma via a 's' metros do meio da praca, medido para o lado direito; NAN onde ela ja nao existe
func _x(v: Via, s: float) -> float:
	var q: Array = p.mundo.estradas[v.est].p; var c := _o + _d * s
	for i in q.size() - 1:
		var a := Vector3(q[i][0], 0, q[i][2]) - c; var b := Vector3(q[i + 1][0], 0, q[i + 1][2]) - c; var sa := a.dot(_d); var sb := b.dot(_d)
		if (sa <= 0) != (sb <= 0): return lerpf(a.dot(_r), b.dot(_r), sa / (sa - sb))
	return NAN
func _pt(s: float, x: float, h := 0.0) -> Vector3: var q := _o + _d * s + _r * x; q.y = p.mundo.altura(q.x, q.z) + h; return q - _o
func _caixa(s: float, x: float, h: float, t: Vector3, cor: Color, choca := false, guinada := 0.0, st: SurfaceTool = null, base := INF) -> void:      # t = largura, altura, comprimento; h = altura do meio
	var q := _pt(s, x, h); if base < INF: q.y = base + h
	var b := Basis(_r, Vector3.UP, -_d) * Basis(Vector3.UP, guinada); p.mundo._prim(st if st else _st, p.mundo._cx(t), Transform3D(b, q), cor)
	if choca: var cs := CollisionShape3D.new(); var f := BoxShape3D.new(); f.size = t; cs.shape = f; cs.transform = Transform3D(b, q); _corpo.add_child(cs)
func _poste(s: float, x: float, h: float, raio: float, cor: Color, base := 0.0) -> void:
	var q := _pt(s, x, base + h * .5); p.mundo._prim(_st, p.mundo._cil(raio, raio, h, 12), Transform3D(Basis(), q), cor); var cs := CollisionShape3D.new(); var f := CylinderShape3D.new(); f.radius = raio; f.height = h; cs.shape = f; cs.position = q; _corpo.add_child(cs)
## letras em relevo, viradas para quem vem no sentido 'para'
func _letras(t: String, s: float, x: float, y: float, alt: float, para: float, cor: Color, larg := 99.0) -> void:
	var m := TextMesh.new(); m.text = t; m.font = Tema.letra(2); m.font_size = 32; m.depth = .01; m.curve_step = 3.0; m.pixel_size = alt / 23.0; var w := m.get_aabb().size.x; var e := minf(1, larg / maxf(w, .01))
	var q := _d * s + _r * x + Vector3(0, y, 0); p.mundo._prim(_lz, m, Transform3D(Basis(_r * para * e, Vector3.UP * e, -_d * para), q), cor)
func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, cor: Color) -> void:
	if (b - a).cross(c - a).y > 0: var k := b; b = d; d = k
	for q in [a, b, c, a, c, d]: st.set_color(cor); st.set_normal(Vector3.UP); st.add_vertex(q)
## tira pintada entre x0 e x1 (podem mudar ao longo da via)
func _risca(st: SurfaceTool, s0: float, xa: float, s1: float, xb: float, larg: float, cor := BRANCO) -> void:
	var n := maxi(1, int(absf(s1 - s0) / 2.0))
	for i in n:
		var a := float(i) / n; var b := float(i + 1) / n; var sa := lerpf(s0, s1, a); var sb := lerpf(s0, s1, b); var p0 := lerpf(xa, xb, a); var p1 := lerpf(xa, xb, b)
		_quad(st, _pt(sa, p0 - larg * .5, .034), _pt(sa, p0 + larg * .5, .034), _pt(sb, p1 + larg * .5, .034), _pt(sb, p1 - larg * .5, .034), cor)

func _praca(i: int, l: Array) -> void:
	_o = centros[i]; _d = l.filter(func(v): return v.sent > 0)[0].dir; _r = _d.cross(Vector3.UP); var no := Node3D.new(); no.position = _o; add_child(no); _corpo = StaticBody3D.new(); _corpo.collision_layer = 2; _corpo.collision_mask = 0; no.add_child(_corpo)
	_st = SurfaceTool.new(); _st.begin(Mesh.PRIMITIVE_TRIANGLES); _lz = SurfaceTool.new(); _lz.begin(Mesh.PRIMITIVE_TRIANGLES); var ch := SurfaceTool.new(); ch.begin(Mesh.PRIMITIVE_TRIANGLES)
	var xs: Array = l.map(func(v): return _x(v, 0)); var e0: float = xs[0] - 3.1; var e1: float = xs[-1] + 3.1; var topo := 0.0
	# placa de betao, por lajes, e a zona riscada dos lados
	for a in range(int(-MEIO), int(MEIO), 2):
		var x0 := _x(l[0], a) - 3.1; var x1 := _x(l[-1], a) + 3.1; var y0 := _x(l[0], a + 2) - 3.1; var y1 := _x(l[-1], a + 2) + 3.1; var n := int(ceil((x1 - x0) / 2.0))
		for k in n:
			var f := float(k) / n; var g := float(k + 1) / n; var tom := .94 + .10 * fposmod(sin((a / 4) * 12.99 + (k / 2) * 78.2) * 437.5, 1.0); _quad(ch, _pt(a, lerpf(x0, x1, f), .018), _pt(a, lerpf(x0, x1, g), .018), _pt(a + 2, lerpf(y0, y1, g), .018), _pt(a + 2, lerpf(y0, y1, f), .018), BETAO * tom)
	for s in [-1.0, 1.0]:
		var v: Via = l[0] if s < 0 else l[-1]
		for a in range(int(-MEIO) - 14, int(MEIO) + 14, 2):
			var x := _x(v, a); if is_nan(x): continue
			_quad(ch, _pt(a, x + s * 1.95, .036), _pt(a + .7, x + s * 1.95, .036), _pt(a + 1.5, x + s * 2.95, .036), _pt(a + .8, x + s * 2.95, .036), BRANCO)
	# ilhas entre vias do mesmo sentido e separador entre sentidos
	for k in l.size() - 1:
		var A: Via = l[k]; var B: Via = l[k + 1]; var xa := _x(A, 0); var xb := _x(B, 0); var mx := (xa + xb) * .5; topo = maxf(topo, _pt(0, mx).y)
		for s in [-1.0, 1.0]:      # ponta riscada, a afunilar ate as vias se juntarem
			var ant := [NAN, NAN]
			for a in range(int(MEIO), 62, 2):
				var pa := _x(A, a * s) + 1.85; var pb := _x(B, a * s) - 1.85
				if is_nan(pa) or is_nan(pb) or pb - pa < .35 or pb - pa > 9: break
				if not is_nan(ant[0]):
					_risca(ch, (a - 2) * s, ant[0], a * s, pa, .15); _risca(ch, (a - 2) * s, ant[1], a * s, pb, .15); var md: float = (pa + pb) * .5; var w: float = pb - pa
					for h in [-1.0, 1.0]: _quad(ch, _pt((a - .3) * s, md, .035), _pt((a - .9) * s, md, .035), _pt((a - 1.9) * s, md + h * w * .5, .035), _pt((a - 1.3) * s, md + h * w * .5, .035), BRANCO)
				ant = [pa, pb]
		if A.sent != B.sent: _separador(A, B); continue
		var larg := clampf(xb - xa - LIVRE, .9, 2.2)
		for a in range(-18, 18, 4): var m0 := (_x(A, a) + _x(B, a)) * .5; var m1 := (_x(A, a + 4) + _x(B, a + 4)) * .5; var lg := clampf(minf(_x(B, a) - _x(A, a), _x(B, a + 4) - _x(A, a + 4)) - LIVRE, .4, larg); _caixa(a + 2, (m0 + m1) * .5, .06, Vector3(lg, .26, 4.02), TIJOLO, true, atan2(m0 - m1, 4)); _caixa(a + 2, (m0 + m1) * .5 - lg * .5, .065, Vector3(.16, .27, 4.03), CLARO, false, atan2(m0 - m1, 4)); _caixa(a + 2, (m0 + m1) * .5 + lg * .5, .065, Vector3(.16, .27, 4.03), CLARO, false, atan2(m0 - m1, 4))      # onde as vias se juntam a ilha estreita
		var fora := -A.sent      # nariz da ilha virado a quem chega: cilindro de protecao as riscas
		var xn := (_x(A, 17.2 * fora) + _x(B, 17.2 * fora)) * .5
		for q in 4: p.mundo._prim(_st, p.mundo._cil(minf(larg * .42, .55), minf(larg * .42, .55), .26, 14), Transform3D(Basis(), _pt(17.2 * fora, xn, .32 + .26 * q)), AMAR if q % 2 == 0 else PRETO)
		var cs := CollisionShape3D.new(); var fc := CylinderShape3D.new(); fc.radius = .5; fc.height = 1.1; cs.shape = fc; cs.position = _pt(17.2 * fora, xn, .7); _corpo.add_child(cs)
	# cobertura: pilares nas ilhas e dos lados, chapa ondulada em cima
	var y := topo + ALTO; var larg_c := e1 - e0 + 1.0; var cx := (e0 + e1) * .5
	for k in range(-1, l.size()):
		var x: float = e0 - .35 if k < 0 else e1 + .35 if k == l.size() - 1 else (xs[k] + xs[k + 1]) * .5
		for a in [-5.8, 5.8]: var h := y - _pt(a, x).y; _poste(a, x, h + .2, .17, CLARO)
	_caixa(0, cx, .28, Vector3(larg_c, .56, COB * 2), CLARO, true, 0, null, y); _caixa(0, cx, -.02, Vector3(larg_c - .3, .05, COB * 2 - .3), Color(.60, .61, .60), false, 0, null, y)
	var no_ := int(larg_c / 2.6); var pas := larg_c / no_
	for k: int in no_:      # ondas ao comprido, como se veem de cima
		var x := cx - larg_c * .5 + (k + .5) * pas
		for h in [-1.0, 1.0]: _tri_onda(x, pas, h, y + .56)
	for h in [-1.0, 1.0]: _caixa(h * (COB + .02), cx, .28, Vector3(larg_c + .06, .16, .08), VERDE, false, 0, null, y); _letras("PORTAGEM DE " + String(SITIOS[i][2]).to_upper(), -h * (COB + .10), cx, y + .56 + .28, .42, h, Color(.75, .77, .78)); _caixa(-h * (COB + .02), cx, .84, Vector3(7.4, .60, .10), AZUL, false, 0, null, y)
	for v: Via in l:
		for a in [-4.5, 0.0, 4.5]: _caixa(a, _x(v, a), -.06, Vector3(.30, .05, 1.5), Color(.95, .96, 1.0), false, 0, _lz, y)
		_via(v, l, y)
	var m := ArrayMesh.new(); ch.commit(m); _st.commit(m); _lz.commit(m); m.surface_set_material(0, mat); m.surface_set_material(1, mat); m.surface_set_material(2, mat_luz); malhas.append(m)
	var mi := MeshInstance3D.new(); mi.mesh = m; mi.visibility_range_end = 700; no.add_child(mi)
	var f := OmniLight3D.new(); f.position = Vector3(0, y - 1.2, 0) + _r * cx; f.omni_range = 24; f.omni_attenuation = .8; f.light_color = Color(1, .97, .9); f.shadow_enabled = false; f.visible = false; no.add_child(f); focos.append(f)
func _tri_onda(x: float, pas: float, h: float, y: float) -> void:
	var a := _d * -COB + _r * (x - h * pas * .5) + Vector3(0, y, 0); var b := _d * -COB + _r * x + Vector3(0, y + .42, 0); var f := _d * COB * 2; var nn := (_r * -h * .42 + Vector3.UP * pas * .5).normalized(); var q := [a, b, b + f, a, b + f, a + f]
	if (q[1] - q[0]).cross(q[2] - q[0]).dot(nn) > 0: q = [q[0], q[2], q[1], q[3], q[5], q[4]]
	for z in q: _st.set_color(CINZA if h < 0 else CINZA * 1.25); _st.set_normal(nn); _st.add_vertex(z)
	for s in [-1.0, 1.0]:      # topos fechados
		var c: Vector3 = _d * COB * s + Vector3(0, y, 0); var t := [c + _r * x, c + _r * x + Vector3(0, .42, 0), c + _r * (x - h * pas * .5)]; if (t[1] - t[0]).cross(t[2] - t[0]).dot(_d * s) > 0: t = [t[0], t[2], t[1]]
		for z in t: _st.set_color(CLARO); _st.set_normal(_d * s); _st.add_vertex(z)
## muro de betao entre os dois sentidos
func _separador(A: Via, B: Via) -> void:
	for a in range(-46, 46, 4):
		var x := [_x(A, a), _x(B, a), _x(A, a + 4), _x(B, a + 4)]; if x.any(func(q): return is_nan(q)) or x[1] - x[0] < 4.2 or x[1] - x[0] > 12: continue
		var m0: float = (x[0] + x[1]) * .5; var m1: float = (x[2] + x[3]) * .5; var g := atan2(m0 - m1, 4); _caixa(a + 2, (m0 + m1) * .5, .13, Vector3(.60, .30, 4.03), CLARO, false, g); _caixa(a + 2, (m0 + m1) * .5, .52, Vector3(.24, .60, 4.03), CLARO, true, g)
## o que e so de uma via: letreiro, sinal de limite, cabina, maquina e barreira
func _via(v: Via, l: Array, y: float) -> void:
	var c := v.sent; var x := _x(v, -COB * c); var s := -(COB + .16) * c; var esq := -c      # esquerda de quem conduz, no referencial da praca
	_caixa(s, x, .14, Vector3(3.0, .95, .10), VERDE if v.verde else AZUL, false, 0, null, y - .35)
	if v.verde: _letras("VIA VERDE", s - .06 * c, x, y - .21 + .10, .40, c, Color(.95, 1, .95), 2.6); _letras("SEM PARAR", s - .06 * c, x, y - .21 - .27, .20, c, Color(.80, .95, .82), 2.6)
	else: _letras("PAGAMENTO", s - .06 * c, x, y - .21 + .10, .36, c, Color(.95, .97, 1), 2.6); _letras("CARTÃO · MOEDAS", s - .06 * c, x, y - .21 - .27, .20, c, Color(.80, .87, .98), 2.6)
	# a barreira e a maquina ficam na ilha da esquerda; na Via Verde e o poste das antenas
	var b := BARRA * c; var ix := _x(v, b) + esq * (LIVRE * .5 + .42); v.linha = _o + _pt(b, _x(v, b)); v.lado = v.dir.cross(Vector3.UP)
	if v.verde:
		for a in [-2.0, 1.0]: _caixa(a * c, _x(v, a * c), -.25, Vector3(.42, .16, .30), BRANCO, false, 0, null, y)      # antenas por cima da via
		_limite(-13.5 * c, _x(v, -13.5 * c) - esq * (LIVRE * .5 + .42), c, 60); return
	var ic := _x(v, -.6 * c) + esq * (LIVRE * .5 + .85); _cabina(-1.6 * c, ic)
	var im := _x(v, 1.2 * c) + esq * (LIVRE * .5 + .38); _caixa(1.2 * c, im, .85, Vector3(.42, 1.45, .50), AMAR, true); _caixa(1.2 * c, im - esq * .215, 1.22, Vector3(.02, .34, .36), PRETO); _caixa(1.2 * c, im - esq * .23, 1.25, Vector3(.01, .20, .26), Color(.25, .65, 1), false, 0, _lz); _caixa(1.2 * c, im - esq * .23, .86, Vector3(.02, .12, .30), CLARO)
	_caixa(b, ix, .72, Vector3(.36, 1.10, .36), AMAR, true); _caixa(b, ix, 1.29, Vector3(.38, .05, .38), PRETO)
	# parte que mexe
	v.braco = Node3D.new(); add_child(v.braco); v.braco.transform = Transform3D(Basis(-_r * esq, Vector3.UP, (-_r * esq).cross(Vector3.UP)), _o + _pt(b, ix, 1.05) + v.dir * .24); var mb := MeshInstance3D.new(); mb.mesh = _malha_braco(); mb.visibility_range_end = 350; v.braco.add_child(mb)
	var corpo := StaticBody3D.new(); corpo.collision_layer = 2; corpo.collision_mask = 0; corpo.transform = v.braco.transform; v.forma = CollisionShape3D.new(); var f := BoxShape3D.new(); f.size = Vector3(LIVRE, .5, .1); v.forma.shape = f; v.forma.position = Vector3(LIVRE * .5 + .3, -.15, 0); corpo.add_child(v.forma); add_child(corpo)
	v.luz = MeshInstance3D.new(); v.luz.mesh = _malha_luz(); v.luz.visibility_range_end = 350; add_child(v.luz); v.luz.transform = Transform3D(Basis(_r * c, Vector3.UP, -_d * c), _o + _pt(b, ix, 1.32)); v.luz.set_instance_shader_parameter("aceso", .1)
func _cabina(s: float, x: float) -> void:
	_caixa(s, x, .62, Vector3(1.15, .95, 2.5), BRANCO, true); _caixa(s, x, 1.55, Vector3(1.05, .95, 2.4), Color(.05, .07, .08), true); _caixa(s, x, 2.10, Vector3(1.30, .16, 2.7), CINZA)
	for a in [-1.2, 1.2]: for h in [-.52, .52]: _caixa(s + a, x + h, 1.55, Vector3(.07, .95, .07), BRANCO)
func _limite(s: float, x: float, c: float, kmh: int) -> void:
	_poste(s, x, 2.4, .035, CLARO, .1); var q := _pt(s, x, 2.45); var vira := Basis(_r, -_d * c, Vector3.UP * c)
	for k in [[.32, VERM, .03], [.25, BRANCO, .045]]: p.mundo._prim(_st, p.mundo._cil(k[0], k[0], .02, 24), Transform3D(Basis(_r, Vector3.UP, -_d) * Basis(Vector3.RIGHT, PI / 2), q - _d * c * k[2]), k[1])
	_letras(str(kmh), s - .062 * c, x, q.y - .01, .26, c, PRETO)
var _mb: ArrayMesh; var _ml: ArrayMesh
func _malha_braco() -> ArrayMesh:      # ao longo de +x, a partir do eixo
	if _mb: return _mb
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 8: p.mundo._prim(st, p.mundo._cx(Vector3(.42, .10, .05)), Transform3D(Basis(), Vector3(.21 + .42 * k, 0, 0)), VERM if k % 2 else BRANCO)
	p.mundo._prim(st, p.mundo._cx(Vector3(.34, .20, .09)), Transform3D(Basis(), Vector3(-.12, 0, 0)), PRETO); _mb = st.commit(); _mb.surface_set_material(0, mat); return _mb
func _malha_luz() -> ArrayMesh:      # semaforo pequeno por cima do motor da barreira: vermelho e verde
	if _ml: return _ml
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); p.mundo._prim(st, p.mundo._cx(Vector3(.24, .46, .16)), Transform3D(Basis(), Vector3(0, .23, 0)), PRETO); _ml = st.commit(); _ml.surface_set_material(0, mat)
	st = SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); for k in 2: p.mundo._prim(st, p.mundo._cil(.085, .085, .02, 16), Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3(0, .34 - .22 * k, .09)), [Color(1, .02, .01, .1), Color(0, .95, .38, .9)][k])
	st.commit(_ml); var lz := ShaderMaterial.new(); lz.shader = load("res://shaders/semaforo.gdshader"); _ml.surface_set_material(1, lz); return _ml

# ------------------------------------------------------------------ funcionamento
func preco(v: Via) -> int: return SITIOS[v.praca][3]
func passo(dt: float) -> void:
	info = ""; var c: Carro = p.carro; var o := c.global_position; var isento: bool = p.policia.isento(); var noite: float = p.mundo.noite
	for i in focos.size(): var f := focos[i]; f.visible = noite > .15 and f.global_position.distance_squared_to(o) < 90000; f.light_energy = 2.4 * noite
	for v in vias:
		if v.linha.distance_squared_to(o) > 160000: v.ant = INF; continue
		var q := o - v.linha; var a := q.dot(v.dir); var lat := q.dot(v.lado); var vel := c.linear_velocity.dot(v.dir); var dentro := absf(lat) < 2.0 and absf(q.y) < 3; var ant := v.ant; v.ant = a
		if v.verde:
			if not isento and dentro and ant < 0 and a >= 0 and a - ant < 5: _cobrar(v, "Via Verde")
			continue
		_manual(v, dt, c, a, vel, dentro, ant, isento)
func _manual(v: Via, dt: float, c: Carro, a: float, vel: float, dentro: bool, ant: float, isento: bool) -> void:
	if v.estado == PARTIDA:
		v.t -= dt; if v.t <= 0 and not _ocupada(v, c, a, dentro): v.estado = FECHADA; v.abre = 0; v.braco.visible = true
	elif isento: v.estado = ABERTA; v.quem = null
	elif v.estado == ABERTA:
		var fora := true
		if v.quem != null and is_instance_valid(v.quem): var q: Vector3 = v.quem.global_position - v.linha; var s := q.dot(v.dir); fora = s > 3.0 or s < -14 or absf(q.dot(v.lado)) > 2.4 or not v.quem.visible
		if fora and not _ocupada(v, c, a, dentro): v.estado = FECHADA; v.quem = null; v.t = 0
	else:
		var x: Object = _primeiro(v, c, a, dentro)
		if x != v.quem: v.quem = x; v.t = 0
		v.estado = A_PAGAR if x != null else FECHADA
		if x != null:
			v.t += dt; if x == c: info = "A pagar %s..." % Trabalhos.eur(preco(v))
			if v.t > (T_JOGADOR if x == c else T_CIVIL):
				v.estado = ABERTA; v.t = 0; if x == c: _cobrar(v, "Portagem paga")
		elif dentro and a < -ESPERA and a > -70 and vel > .5: info = "Para junto à barreira para pagar"
		elif dentro and a > -ESPERA and a < 0: info = "Para para pagar"
	v.abre = move_toward(v.abre, 1.0 if v.estado == ABERTA else 0.0, dt * 1.5)
	if v.estado != PARTIDA:
		var embate := dentro and absf(vel) > 4.0 and v.abre < .55 and absf(a) < FRENTE + .15 + absf(vel) * .05 and a * vel < 0
		if embate: _partir(v, c, vel)
		elif v.quem != c and not isento and dentro and ant < 0 and a >= 0 and a - ant < 5: _multa()      # colado ao carro da frente, sem pagar
	v.forma.disabled = v.estado == PARTIDA or v.abre > .5; v.braco.transform.basis = _base(v) * Basis(Vector3.BACK, smoothstep(0, 1, v.abre) * deg_to_rad(86)); v.luz.set_instance_shader_parameter("aceso", .9 if v.estado == ABERTA else .1)
func _base(v: Via) -> Basis: var x := v.lado; return Basis(x, Vector3.UP, x.cross(Vector3.UP))      # do poste, a esquerda, para a direita de quem conduz
func _carros() -> Array: return p.transito.carros.filter(func(o): return o.visible)
## alguem debaixo do braco?
func _ocupada(v: Via, c: Carro, a: float, dentro: bool) -> bool:
	if dentro and absf(a) < 3.0: return true
	return _carros().any(func(o): var q: Vector3 = o.global_position - v.linha; return absf(q.dot(v.dir)) < 3.2 and absf(q.dot(v.lado)) < 2.0 and absf(q.y) < 3)
## o primeiro carro parado junto a maquina
func _primeiro(v: Via, c: Carro, a: float, dentro: bool) -> Object:
	var m := -ESPERA; var r: Object = null
	if dentro and a > m and a < -1.0: m = a; r = c
	for o in _carros():
		var q: Vector3 = o.global_position - v.linha; var s := q.dot(v.dir)
		if s > m and s < -1.0 and absf(q.dot(v.lado)) < 2.0 and absf(q.y) < 3: m = s; r = o
	return r if r != null and r.linear_velocity.length() < (2.2 if r == v.quem else .7) else null      # depois de comecar a pagar, mexer um pouco o carro nao faz recomecar
func _cobrar(v: Via, titulo: String) -> void:
	var t: Trabalhos = p.trab; var e := mini(preco(v), t.dinheiro); t.dinheiro -= e; pagas += 1; gasto += e; p.som.toque("passagem", 1.5)
	cobrado.emit("%s: %s" % [titulo, Trabalhos.eur(preco(v))], "Portagem de " + String(SITIOS[v.praca][2]) if e == preco(v) else "Não tinhas dinheiro, desta vez passa")
func _multa() -> void: if p.d.multas: p.policia.multar(MULTA, "Portagem por pagar", "Para junto à barreira e espera que abra")
func _partir(v: Via, c: Carro, vel: float) -> void:
	v.estado = PARTIDA; v.t = T_PARTIDA; v.quem = null; v.braco.visible = false; c.bater(Vector3(0, .75, -FRENTE * signf(vel)), Vector3(0, 0, signf(vel)), minf(2.0 + absf(vel) * .06, 4.0)); p.som.toque("embate_leve_0", 1.3); _multa()

## metros que faltam ate a barreira onde este carro do transito tem de parar, ou 1e9
func distancia(c: CarroIA) -> float:
	var r := 1e9
	for v in vias:
		if v.verde or v.linha.distance_squared_to(c.global_position) > 19600 or v.estado == PARTIDA or (v.estado == ABERTA and (v.quem == c or v.quem == null) and v.abre > .8): continue
		var q := v.linha - c.global_position; var d := q.dot(c.dir)
		if d < 1.0 or absf(q.y) > 6: continue
		var x := c.caminho(d); if Vector2(x.x - v.linha.x, x.z - v.linha.z).length() < 1.8: r = minf(r, d - .5)
	return r
## o jogador esta a espera de pagar? serve para os de tras nao buzinarem
func espera(pos: Vector3) -> bool: return vias.any(func(v): var q: Vector3 = pos - v.linha; return not v.verde and absf(q.dot(v.lado)) < 2.0 and q.dot(v.dir) < 2 and q.dot(v.dir) > -30)
