class_name MotaFisica extends RefCounted
## Fisica da mota: duas rodas, cada uma com o seu apoio e a sua mola, inclinacao a serio e peso que passa de uma roda para a outra.
## Nao usa nada da suspensao nem dos pneus do carro. Um carro vira porque as rodas apontam para o lado; uma mota vira porque se deita: aqui quem conduz pede uma curva,
## a mota inclina-se ate ao angulo que a equilibra e e essa inclinacao que a faz rodar. O equilibrio e do piloto (_equilibrio): por isso nunca cai, nem parada nem depois de um choque.
## Angulos: 'inclina' positivo = deitada para a direita; 'arfa' positivo = frente para cima.
const G := 9.81
const AFUNDA := .10          # quanto as molas cedem com a mota parada: e a posicao do modelo
const CURSO := .27           # curso ate ao batente
const TOPO := .30            # daqui para cima a roda nao entra mais no quadro: levanta-se a mota
const SONDAS := [0.0, -.20, .20]      # onde cada pneu procura degraus: por baixo, a frente e atras do eixo
const EMPINA := .60          # angulo do cavalinho a meio gas
const EGUA_V := 11.5         # m/s (41 km/h): daqui para cima, travar a fundo a direito levanta a roda de tras

class Pe:      # uma roda no chao
	var z := 0.0; var comp := AFUNDA; var toca := false; var n := 0.0; var nrm := Vector3.UP; var p := Vector3.ZERO; var sup := 1; var ar := 0.0

var c: Carro
var frente := Pe.new(); var tras := Pe.new()
var q := 0.0                 # curva pedida, de -1 a 1, ja com a mao suave
var curva := 0.0             # curvatura (1/raio) com que a mota anda devagar, quando ainda e o guiador que manda
var inclina := 0.0; var arfa := 0.0; var guina := 0.0
var vira := 0.0              # angulo do guiador, em radianos (positivo = direita)
var gira := 0.0              # m/s que a roda de tras leva a mais do que o chao: patinar
var empina := false          # pedido de cavalinho
var egua := false            # egua: travao a fundo, a roda de tras no ar e o piloto a segurar o angulo
var eg_a := 0.0              # angulo que segura agora; entra e sai com suavidade
var eg_max := 0.0            # ate onde sobe: quanto mais depressa se vinha, mais alto
var eg_p := 0.0; var ladeira := 0.0      # para a camara de primeira pessoa: 0 a 1 se esta numa egua, e a inclinacao da rua
var presa := 0.0             # 0 a 1: roda de tras bloqueada pelo travao
var cx := 0.0; var cz := 0.0

func preparar(carro: Carro) -> void:
	c = carro; frente.z = c.d.eixo_f[2]; tras.z = c.d.eixo_t[2]
	cz = lerpf(tras.z, frente.z, float(c.d.peso_frente)); cx = float(c.d.cg_altura); c.center_of_mass = Vector3(0, cx, cz)
func repor() -> void:
	q = 0; curva = 0; inclina = 0; arfa = 0; guina = 0; vira = 0; gira = 0; presa = 0; empina = false; egua = false; eg_a = 0; eg_max = 0; eg_p = 0; ladeira = 0
	for r in [frente, tras]: r.comp = AFUNDA; r.toca = false; r.n = 0; r.ar = 0

## a mao entra depressa mas sem esticao, e larga mais depressa do que pede
func guiar(s: float, dt: float, analogico: bool) -> void:
	if analogico: s = signf(s) * pow(absf(s), 1.4)
	var larga := absf(s) < absf(q) or s * q < 0; q = move_toward(q, s, dt * (7.0 if analogico else 4.6 if larga else lerpf(4.2, 2.6, smoothstep(6, 30, absf(c.vel))))); c.dirc = q; c.guiado = true; c.guia_r = 0

## altura e normal do chao debaixo de um ponto. O terreno sao triangulos de 2 m: le-se uma media curta ao longo da marcha, para as arestas nao darem pancadas
func _terreno(x: float, z: float, f: Vector3) -> float:
	var m := c.mundo; return m.altura(x, z) * .5 + (m.altura(x - f.x * .45, z - f.z * .45) + m.altura(x + f.x * .45, z + f.z * .45)) * .25 + Lombas.em(x, z)
## ondulacao do piso, com ondas de mais de 1 m: mais curtas do que isso eram lidas aos saltos e punham a mota a tremer
func _ondas(s: int, x: float, z: float, v: float) -> float:
	var a: float = Carro.SUP[s][2]; return a * lerpf(1.0, .45, smoothstep(8, 28, v)) * (sin(x * 2.1 + z * 1.3) * sin(z * 2.3 - x * .7) + .35 * sin(x * 4.3 + z) * sin(z * 3.9 - x))

func _apoiar(r: Pe, t: Transform3D, f: Vector3, v: float, dt: float, esp: PhysicsDirectSpaceState3D) -> float:
	var b := t.basis; var raio: float = c.d.raio; var m := c.mundo; var antes := r.comp; var h := -1e9; var o := t * Vector3(0, 0, r.z); var ponto := o; var nr := Vector3.UP; var cub := raio - AFUNDA
	if m.no_mapa(o.x, o.z, 1.0):
		for k in 2:      # o ponto de apoio de um pneu deitado nao esta por baixo do eixo: duas voltas chegam para o encontrar
			nr = (m.normal(ponto.x - f.x * .5, ponto.z - f.z * .5) + m.normal(ponto.x, ponto.z) + m.normal(ponto.x + f.x * .5, ponto.z + f.z * .5)).normalized(); r.sup = m.superficie(ponto.x, ponto.z)
			var chao := Vector3(ponto.x, _terreno(ponto.x, ponto.z, f) + _ondas(r.sup, ponto.x, ponto.z, v), ponto.z); var dx := b.x.dot(nr)
			h = (raio * sqrt(maxf(1 - dx * dx, .05)) - (o - chao).dot(nr)) / maxf(b.y.dot(nr), .35); ponto = o + b.y * h - (nr - b.x * dx).normalized() * raio
	# passeios, pontes, rampas de betao: tudo o que tem corpo proprio
	var cima := t * Vector3(0, cub + TOPO, r.z)
	for i in 3:
		var de := cima - b.z * float(SONDAS[i]); var hit := esp.intersect_ray(PhysicsRayQueryParameters3D.create(de, de - b.y * (TOPO + raio + .06), 2))
		if hit.is_empty() or hit.normal.y < .5: continue
		var dn := absf(b.x.dot(hit.normal)); var alto: float = (hit.position - o).dot(b.y); var y: float = alto + (raio * sqrt(maxf(1 - dn * dn, .05)) / maxf(b.y.dot(hit.normal), .35) if i == 0 else sqrt(raio * raio - .04))
		if i > 0 and y - cub - maxf(antes, 0) > .16: continue      # mais alto do que um passeio: e um muro, trata dele o corpo
		if y > h: h = y; nr = hit.normal; ponto = hit.position; r.sup = 1 if hit.position.y - m.altura(ponto.x, ponto.z) > .5 or m.superficie(ponto.x, ponto.z) != 1 else 6
	var x := h - cub; r.toca = x > 0; r.nrm = nr; r.p = ponto; r.comp = clampf(minf(x, maxf(antes, 0) + 5.0 * dt), 0, TOPO); r.ar = 0.0 if r.toca else r.ar + dt
	return maxf(x - TOPO, 0) if x < 1.5 else 0.0      # o que falta levantar para a roda nao ficar enterrada

func passo(s: PhysicsDirectBodyState3D) -> void:
	var dt := s.step; var d := c.d; var m := c.mass; var raio: float = d.raio; var t := s.transform; var b := t.basis.orthonormalized(); var v := s.linear_velocity; var av := s.angular_velocity
	# referencial da estrada: para onde aponta, sem contar a inclinacao nem a subida
	var fb := -b.z; var fh := Vector3(fb.x, 0, fb.z); fh = fh.normalized() if fh.length() > .05 else Vector3(b.y.x, 0, b.y.z).normalized() * -signf(fb.y); var dl := fh.cross(Vector3.UP); var up := dl.cross(fb)
	arfa = asin(clampf(fb.y, -1, 1)); inclina = atan2(b.y.dot(dl), b.y.dot(up)); var sn := clampf(fb.y, -.9, .9); var den := 1 - sn * sn
	var w_arfa := av.dot(dl); var w_f := av.dot(fb); var w_inc := (w_f - av.y * sn) / den; var w_gui := (av.y - w_f * sn) / den
	var vf := v.dot(fh); var va := absf(vf); c.vel = vf
	# comandos
	c._nitro(dt); c.acel = move_toward(c.acel, c.alvo_acel, dt * (4.5 if c.alvo_acel > c.acel else 9.0)); c.trav = move_toward(c.trav, c.alvo_trav, dt * (4.0 if c.alvo_trav > c.trav else 10.0)); c.turbo = 0
	var esp := c.get_world_3d().direct_space_state; var enterra := maxf(_apoiar(frente, t, fh, va, dt, esp), 0.0); enterra = maxf(enterra, _apoiar(tras, t, fh, va, dt, esp))
	var chao := frente.toca or tras.toca; var ne := (frente.nrm * float(frente.toca) + tras.nrm * float(tras.toca)); ne = ne.normalized() if chao else Vector3.UP
	var tf := (fh - ne * fh.dot(ne)).normalized(); ladeira = asin(clampf(tf.y, -1, 1)); var sup := tras.sup if tras.toca else frente.sup
	var mu: float = c.agarra(sup) * float(d.aderencia); var forca := Vector3.ZERO; var bin := 0.0; var peso := m * G

	# ---- molas: cada roda empurra ao longo da forquilha; o chao recebe a parte que lhe e perpendicular
	for r: Pe in [frente, tras]:
		r.n = 0.0
		if not r.toca: r.set_meta("c", 0.0); continue
		var i := 0 if r == frente else 1; var part: float = d.peso_frente if i == 0 else 1.0 - float(d.peso_frente); var vc := clampf((r.comp - float(r.get_meta("c", r.comp))) / dt, -3, 3); r.set_meta("c", r.comp)
		var k: float = d.mola[i]; var fs := (peso * part - k * AFUNDA) * minf(r.comp / .03, 1) + k * r.comp + (float(d.amort_comp[i]) if vc > 0 else float(d.amort_ext[i])) * vc
		if r.comp > CURSO - .05: fs += (r.comp - CURSO + .05) * (60000.0 if vc > 0 else 25000.0)
		fs = clampf(fs, 0, 9000); r.n = fs * clampf(b.y.dot(r.nrm), .3, 1); forca += r.nrm * r.n; bin += fs * (cz - r.z)

	# ---- motor e caixa
	_caixa(dt, va); var rel := c._relacao_viva(); var nrot := (va + gira) / raio * absf(rel) * 60 / TAU; var lig := c.motor_ligado and c.comb > 0; var rmax: float = d.rpm_max; var ral: float = d.rpm_ralenti
	var pega := lerpf(ral, float(d.get("pega", 5200.0)), c.acel); var alvo_r := (maxf(nrot, pega if nrot < float(d.get("pega", 5200.0)) and c.t_muda <= 0 else ral) if c.mudanca != 0 else lerpf(ral, rmax, c.acel)) if lig else nrot * float(c.mudanca != 0)
	c.rpm = lerpf(c.rpm, clampf(alvo_r, 0, rmax + 100), 1 - exp(-dt * 20)); c.we = c.rpm * TAU / 60; c.carga = c.acel if lig else 0.0; var puxa := 0.0
	if lig and c.mudanca != 0: puxa = c.binario(minf(c.rpm, rmax - 60)) * c.acel * rel / raio * .92 * clampf((rmax + 40 - nrot) / 140, 0, 1) * (.55 if c.t_muda > 0 else 1.0) * (1 - .15 * smoothstep(.4, 1.0, c.zonas[0]))
	if lig and c.mudanca != 0 and va < 2 and chao: puxa += signf(c.mudanca) * float(d.get("pes", 0.0)) * c.acel * (1 - smoothstep(1.0, 2.0, va))      # mota fraca: quem conduz ajuda com os pes a arrancar
	if c.mudanca < 0 and vf < -1.7: puxa = 0      # para tras empurra-se com os pes
	# quanto falta de aderencia para a curva: o que se gasta de lado nao da para acelerar nem travar
	var lateral := clampf(va * absf(guina) / (mu * G), 0, .94); var sobra := sqrt(1 - lateral * lateral)
	var cap_t: float = mu * maxf(tras.n, peso * .3 * float(tras.toca)) * sobra; var h_cg := cx * cos(inclina); var em_v := float(d.get("empina", 31.0)); var quer := empina and lig and c.acel > .25 and c.trav < .1 and c.mao < .5 and vf > .5 and vf < em_v and tras.toca
	var levanta := peso * absf(tras.z - cz) / h_cg      # forca que tira a roda da frente do chao
	if not quer and not c.livre: puxa = clampf(puxa, -levanta, levanta * .82)
	if c.mudanca < 0 and va < 2 and chao: cap_t = maxf(cap_t, peso * .55)      # e os pes nao patinam: assim sai de uma encosta contra um muro
	_egua(vf, dt); var fx := clampf(puxa, -cap_t, cap_t); c.tc_act = false; var a_mais := absf(puxa) - cap_t
	if a_mais > 0 and tras.toca and c.tc_on and va > 2 and Carro.SUP[sup][0] > .7: a_mais = 0; c.tc_act = true
	var segura := c.alvo_trav > .3 and c.acel > .5 and va < 1.5 and c.mudanca > 0      # queimar pneu: a frente presa e a de tras a patinar
	if segura: a_mais = maxf(a_mais, 900.0 * c.acel); fx = 0
	gira = clampf(gira + (a_mais / 90.0 if a_mais > 0 else -18.0 - va) * dt, 0, (rmax / maxf(absf(rel), 1) * TAU / 60 * raio) * .9 - minf(va, 8) if rel != 0 else 0.0); c.queima = segura

	# ---- travoes. O da frente faz quase tudo: a fundo e depressa levanta a traseira (_egua), mas nunca chega a virar a mota; o de tras (travao de mao) bloqueia a roda e solta a traseira
	var fmax: float = d.travao_max * float(d.get("travao_ader", 1.0)) / raio * (1 - .35 * smoothstep(.55, 1.0, c.calor)); c.calor = clampf(c.calor + (c.trav * fmax * va / 6.0e5 * d.get("travao_calor", 1.0) - c.calor * (.03 + va * .002)) * dt, 0, 1)
	var cap := mu * (frente.n + tras.n) * sobra * (.98 if c.abs_on else .86); var tomba := peso * absf(frente.z - cz) / h_cg * .90; var pede := maxf(c.trav, .6 * float(c.parque)) * fmax; c.abs_act = c.abs_on and pede > cap and va > 2.5
	presa = move_toward(presa, float(c.mao > .5 and tras.toca), dt * 8); var trava := minf(pede, minf(cap, tomba)) * float(chao) * (.92 if egua else 1.0) + presa * mu * tras.n * .8
	trava += c._rola(sup) * (frente.n + tras.n) * lerpf(1.0, .5, float(d.get("terra", 0.0))) + (float(d.get("trava_motor", 260.0)) * (1 - c.acel) * smoothstep(1.5, 5, va) * float(c.mudanca != 0 and tras.toca))
	var trav_f := minf(trava, va * m / dt * .5) if va > .05 or trava > absf(fx) else 0.0; var solo := fx - signf(vf) * trav_f
	if va < .25 and trava > absf(fx) + peso * absf(tf.y) and chao and not quer: solo = -vf * m / dt * .5 + peso * tf.y      # parada, tambem numa ladeira
	forca += tf * solo; bin += solo * h_cg * (.75 if chao else 0.0)
	if egua: bin = 0      # o peso esta todo na roda da frente e quem decide o angulo e o piloto
	forca -= v * v.length() * .6 * float(d.cx) * float(d.area)

	# ---- curva: o que se pede, o que os pneus aguentam a esta velocidade, e a inclinacao que isso obriga
	var larg: float = absf(frente.z - tras.z); var kmax := tan(float(d.viragem_max)) / larg; var ay := mu * G * lerpf(.45, .93, smoothstep(3, 11, va)); # travar gasta aderencia: a meio da curva a mota endireita-se um pouco, abre a trajetoria e trava a serio. Com gas tambem abre, e fecha ao largar o punho
	ay *= sqrt(1 - pow(.74 * c.trav * smoothstep(3, 9, va), 2)) * (1 + .03 * smoothstep(3, 9, va) - .10 * c.acel * smoothstep(8, 16, va)); var kv := minf(kmax, ay / maxf(va * va, .5))
	var ped: float = q * kv if c.guiado else clampf(tan(c.alvo_dir * float(d.viragem_max)) / larg, -kv, kv)
	if quer or egua or arfa - ladeira > .15 and not frente.toca: ped *= .45
	var alvo := clampf(atan(va * va * ped / G), -.92, .92); if va < .8: alvo = lerpf(-.055, alvo, smoothstep(.3, .8, va))      # parada, encosta-se ao pe esquerdo
	if not chao: alvo = clampf(inclina, -.5, .5) * .9
	curva = lerpf(curva, ped, 1 - exp(-dt * 7)); w_inc = _equilibrio(alvo, w_inc, va, chao, dt)
	var pela_inc := G * tan(clampf(inclina, -1, 1)) / maxf(va, 1.0) * signf(vf); var r_ := lerpf(vf * curva, pela_inc, smoothstep(2.5, 6.5, va)); var lim := mu * G * 1.02 / maxf(va, 1.0); r_ = clampf(r_, -lim, lim)
	r_ += q * presa * smoothstep(4, 9, va) * 1.1 + q * smoothstep(1.5, 6, gira) * smoothstep(3, 8, va) * .45      # com a roda de tras solta, a traseira foge para fora
	if chao: w_gui = lerpf(w_gui, -r_, 1 - exp(-dt * 13))
	else: w_gui *= exp(-dt * .8)
	guina = -w_gui

	# ---- arfagem: as molas e o peso mandam; no cavalinho e o piloto que segura o angulo
	w_arfa += bin / float(d.inercia[0]) * dt; var sobre := arfa - ladeira
	if quer:
		var a_alvo := clampf(EMPINA + (c.acel - .6) * .5, .3, .9) * (1 - smoothstep(em_v * .77, em_v, vf)); w_arfa += (30.0 * (a_alvo - sobre) - 8.0 * w_arfa) * dt + 14.0 * dt * float(sobre < a_alvo)
	elif egua: w_arfa += (110.0 * (-eg_a - sobre) - 21.0 * w_arfa) * dt
	elif not frente.toca and tras.toca and sobre > .1: w_arfa -= (w_arfa * 1.5 + c.trav * 8 + c.mao * 8) * dt
	elif not chao: var cai := clampf(atan2(v.y, maxf(va, 4)) * .6, -.45, .45); w_arfa += (7.0 * (cai - arfa) - 3.2 * w_arfa) * dt
	else: w_arfa -= w_arfa * 2.0 * dt
	if absf(sobre) > 1.0: w_arfa -= signf(sobre) * (absf(sobre) - 1.0) * 90 * dt + w_arfa * 6 * dt
	w_arfa = clampf(w_arfa, -5, 5)
	var nova := Vector3.UP * w_gui + dl * w_arfa + fb * w_inc; s.angular_velocity = nova

	# ---- de lado as rodas nao andam: a de tras segue o rasto dela
	if chao:
		var ap := tras if tras.toca else frente; var vl := (v + nova.cross(ap.p - (t.origin + b * c.center_of_mass))).dot(dl); var ag := mu * (frente.n + tras.n) * (1.5 - 1.05 * presa) * (1 - .35 * smoothstep(1.5, 6, gira)); var fl := clampf(-vl * m / dt * .4, -ag, ag)
		c.beta = lerpf(c.beta, atan2(vl, maxf(va, 1)) if va > 3 else 0.0, 1 - exp(-dt * 10)); var ds := (dl - ne * dl.dot(ne)).normalized(); forca += ds * fl
		forca -= ne * m * clampf(v.dot(ne), -1.0, 2.0) * 1.6      # assenta depois de um salto
		_rodas(vl, sup)
	else: _rodas(0.0, sup)
	if enterra > 0: s.transform.origin += Vector3.UP * enterra; var vn := v.dot(ne); if vn < 0: s.linear_velocity = v - ne * vn
	s.apply_central_force(forca)

	# ---- guiador: o angulo que da esta curva, menos o que a mota ja vai de lado. Para se deitar depressa, a mao empurra primeiro para o lado contrario
	var k_ := lerpf(curva, guina / maxf(va, 1) * signf(vf), smoothstep(2.5, 6.5, va)); var g_ := clampf(atan(larg * k_) * cos(inclina) - clampf(c.beta, -.4, .4) * presa - w_inc * .045 * smoothstep(6, 13, va) * float(chao), -float(d.viragem_max), float(d.viragem_max)); vira = lerpf(vira, g_ if va > .3 else q * float(d.viragem_max) * .9, 1 - exp(-dt * 9)); c.direc = vira / float(d.viragem_max)

## mola que leva a inclinacao ao alvo sem passar dele; a velocidade a que se deita tem limite. Parte da inclinacao verdadeira do corpo: um choque abana-a e ela endireita-se
func _equilibrio(alvo: float, w: float, va: float, chao: bool, dt: float) -> float:
	var k := lerpf(7.5, 8.2, smoothstep(3, 8, va)) - 2.8 * smoothstep(8, 35, va) if chao else 3.0; w += (k * k * (alvo - inclina) - 2 * k * w) * dt; return clampf(w, -2.8, 2.8) if absf(inclina) < 1.0 else clampf(w, -5, 5)

## a egua comeca com o travao a fundo, a direito, depressa e em piso que agarre; aguenta-se com o travao apertado e desce ao aliviar, ao deitar a mota, ao usar o travao de tras ou quase a parar
func _egua(vf: float, dt: float) -> void:
	var piso: bool = Carro.SUP[frente.sup][0] > .75; var tr := c.trav
	if egua: egua = tr > .55 and vf > 2.0 and absf(inclina) < .5 and c.mao < .5 and c.acel < .5 and frente.ar < .15 and piso and c.get_contact_count() == 0 and not _vai_bater(vf)
	elif c.alvo_trav > .9 and tr > .85 and vf > EGUA_V and absf(inclina) < .2 and c.mao < .3 and c.acel < .3 and frente.toca and piso and c.get_contact_count() == 0 and not _vai_bater(vf):
		egua = true; eg_a = maxf(ladeira - arfa, 0); eg_max = float(c.d.get("egua", .45)) * lerpf(.55, 1.0, smoothstep(EGUA_V, 23, vf))
	eg_a = move_toward(eg_a, eg_max * smoothstep(.5, .9, tr) * smoothstep(1.5, 7, vf) if egua else 0.0, dt * 1.3); eg_p = move_toward(eg_p, float(egua), dt * 3.5)

## ha um muro ou um carro tao perto que ja nao para a tempo? Entao baixa a traseira: bater com ela no ar deixava a mota deitada ou em cima do muro
func _vai_bater(vf: float) -> bool:
	var t := c.global_transform; var fr := -t.basis.z; fr.y = 0; fr = fr.normalized(); fr.y = tan(ladeira); var esp := c.get_world_3d().direct_space_state
	for a in [.4, 1.0]:      # um muro baixo tambem conta
		var de := t * Vector3(0, .75, 0); de.y = t.origin.y + a; var h := esp.intersect_ray(PhysicsRayQueryParameters3D.create(de, de + fr * (1.2 + minf(vf * vf / 17, vf * .6)), c.collision_mask, [c.get_rid()]))
		if h and h.normal.y < .5: return true
	return false

## caixa automatica com rotacoes de mota: sobe tarde com o punho aberto e cedo a passear; em plena curva nao troca, para a corrente nao dar um puxao
func _caixa(dt: float, va: float) -> void:
	c.t_muda = maxf(0, c.t_muda - dt); c.fase += dt; c.t_na += dt; c.ped = lerpf(c.ped, c.acel, 1 - exp(-dt / (.12 if c.acel > c.ped else 1.0)))
	if not c.auto or c.mudanca < 1 or c.t_muda > 0: return
	var cx_: Array = c.d.caixa; var rr := va / float(c.d.raio) * 60 / TAU * float(c.d.final); var r := rr * float(cx_[c.mudanca - 1]); var topo := float(c.d.rpm_max) - 500; var sobe := lerpf(4600, topo, pow(c.ped, 1.2)); var desce := lerpf(2700, float(c.d.get("caixa_desce", 5600.0)), c.ped * c.ped)
	if c.mudanca < cx_.size() and r > sobe and rr * float(cx_[c.mudanca]) > desce * 1.06 and (r > topo or c.t_na > .55 and absf(inclina) < .45 and c.trav < .1) and gira < 2: c.mudar(c.mudanca + 1)
	elif c.mudanca > 1 and r < desce and rr * float(cx_[c.mudanca - 2]) < sobe * .94 and c.t_na > .35: c.mudar(c.mudanca - 1)

## o que os outros sistemas leem (som, marcas no chao, fumo, painel): as duas rodas aparecem em pares, a frente em 0 e 1 e a de tras em 2 e 3
func _rodas(vl: float, _s: int) -> void:
	var raio: float = c.d.raio
	for i in 4:
		var r := c.rodas[i]; var o := frente if i < 2 else tras; var lisa: bool = Carro.SUP[o.sup][0] > .7
		r.toca = o.toca; r.lomba = Lombas.em(o.p.x, o.p.z) if o.toca else 0.0; r.comp = o.comp; r.fz = o.n * .5; r.sup = o.sup; r.nrm = o.nrm; r.contacto = o.p; r.puxa = i > 1; r.kappa = 0; r.dir = vira if i < 2 else 0.0; r.fw = Vector3.ZERO
		var gira_ := c.vel / raio; if i > 1: gira_ = lerpf(gira_, 0.0, presa) + gira * signf(c.mudanca) / raio
		elif not o.toca: gira_ = r.w * .998
		elif c.queima: gira_ = 0.0
		r.w = gira_; r.desliza = 0.0
		if o.toca and i > 1: r.desliza = clampf(smoothstep(.6, 3.0, absf(vl)) * .8 + smoothstep(1.0, 7.0, gira) * (.9 if lisa else .6) + presa * smoothstep(2, 6, absf(c.vel)) * .8, 0, 1)
		elif o.toca: r.desliza = clampf(smoothstep(1.2, 4.0, absf(vl)) * .5 + float(not c.abs_on) * smoothstep(.85, 1.0, c.trav) * smoothstep(6, 12, absf(c.vel)) * .5 + float(egua) * smoothstep(4, 10, absf(c.vel)) * .5, 0, 1)
