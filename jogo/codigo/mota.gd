class_name Mota extends Node
## O que se ve da mota: direcao, forquilha, braco de tras, rodas e piloto. A fisica esta em mota_fisica.gd; aqui so se desenha o que ela diz, interpolado entre dois passos.
## O modelo (tools/build_mota.py) vem com as pecas separadas e o piloto com varias poses: 'parado' (pe no chao), 'guia_*' (maos com o guiador virado), 'tronco_*' (corpo para dentro da curva),
## 'frente' e 'tras' (peso sobre o guiador ou sobre a roda de tras), 'de_pe' (nos poisa-pes) e 'deitado' (sobre o deposito, a alta velocidade). As maos e os pes estao no mesmo sitio em todas, por isso podem somar-se.
const POSES := ["parado", "guia_e1", "guia_e2", "guia_d1", "guia_d2", "tronco_e", "tronco_d", "frente", "tras", "de_pe", "deitado"]
const VIRA := [.26, .62]      # angulo do guiador em cada par de poses, igual ao de tools/piloto_motocross.py
var c: Carro; var fis := MotaFisica.new()
var direcao: Node3D; var garfo: Node3D; var braco: Node3D; var roda_f: Node3D; var roda_t: Node3D; var piloto: MeshInstance3D; var membros: MeshInstance3D; var capacete: Node3D
var amort: Node3D; var ponteiro: Node3D; var _am := [Vector3.ZERO, Vector3.ZERO]      # so na XF-17: mola de tras a vista e conta-quilometros de agulha
var _pose := PackedInt32Array(); var _pe := 1.0; var _olhar := 0.0; var _cab := Vector3.ZERO; var _mexe := []; var desvio := Vector3.ZERO      # desvio: quanto a cabeca esta fora do sitio, para a camara de primeira pessoa
## o corpo de quem conduz sao tres molas: para a frente e para tras, para cima e para baixo, e para os lados. A mota sacode-o e ele volta ao sitio com atraso, em vez de estar colado a ela
var cf := Vector2.ZERO; var cv := Vector2.ZERO; var cl := Vector2.ZERO; var cd := Vector2.ZERO      # x: posicao, y: velocidade; cd: quanto esta deitado sobre o deposito
var _g := Vector3.ZERO; var _v0 := Vector3.ZERO; var _solto := 0.0; var _t := 0.0
var _braco0 := Vector3.ZERO; var _garfo0 := Vector3.ZERO; var _eixo := Vector3.UP
var _vira := [0.0, 0.0]; var _molas := [[0.0, 0.0], [0.0, 0.0]]

func preparar(carro: Carro, cena: Node3D) -> void:
	c = carro; name = "Mota"; fis.preparar(c); var acha := func(n: String): return cena.find_child(n, true, false)
	direcao = acha.call("direcao"); garfo = acha.call("garfo"); braco = acha.call("braco"); roda_f = acha.call("roda_f"); roda_t = acha.call("roda_t"); piloto = acha.call("piloto"); membros = acha.call("membros"); capacete = acha.call("capacete")
	amort = acha.call("amortecedor"); ponteiro = acha.call("ponteiro"); var desc: Node3D = acha.call("descanso"); if desc: desc.visible = false      # o descanso so esta em baixo com ela estacionada (achados.gd)
	if amort: _am = c.d.amortecedor.map(func(q): return Vector3(q[0], q[1], q[2])); amort.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	for n in POSES: _pose.append(piloto.find_blend_shape_by_name(n)); _mexe.append(c.d.cabeca_mexe.get(n, [0, 0, 0, 0, 0]))
	_eixo = c.v3("eixo_dir", Vector3.UP).normalized(); _cab = capacete.position; _garfo0 = garfo.position; _braco0 = c.v3("eixo_t", Vector3.ZERO) - braco.position
	for n in [direcao, garfo, braco, roda_f, roda_t, capacete, piloto, membros]: n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	var casco := MeshInstance3D.new(); casco.mesh = _malha_casco(); casco.name = "casco_malha"; casco.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; casco.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF; capacete.get_node("casco").add_child(casco)
	for n in [piloto, membros]: n.custom_aabb = AABB(Vector3(-.7, 0, -.7), Vector3(1.4, 2.1, 1.4))
	for k in c.mats:      # plasticos envernizados
		if k in ["ktm_Orange_Plastics", "xf_tanque", "xf_vermelho"]: c.mats[k].clearcoat_enabled = true; c.mats[k].clearcoat = .5; c.mats[k].clearcoat_roughness = .1
	for l in c.farois: l.light_energy = 0
## o capacete e o do condutor dos carros: a mesma malha e as mesmas imagens, que o ecra de carregamento ja preparou
static var _casco: Mesh
static func _malha_casco() -> Mesh:
	if _casco == null: var n: Node3D = load(Condutor.CENA).instantiate(); _casco = (n.find_child("malha_capacete", true, false) as MeshInstance3D).mesh; n.free()
	return _casco
func repor() -> void: fis.repor(); _molas = [[MotaFisica.AFUNDA, MotaFisica.AFUNDA], [MotaFisica.AFUNDA, MotaFisica.AFUNDA]]; _vira = [0.0, 0.0]; cf = Vector2.ZERO; cv = Vector2.ZERO; cl = Vector2.ZERO; cd = Vector2.ZERO; _g = Vector3.ZERO; _v0 = c.linear_velocity; _solto = 0; desvio = Vector3.ZERO

## um passo da fisica: chamado pelo carro no lugar da fisica dele
func passo(s: PhysicsDirectBodyState3D) -> void:
	var dt := s.step; if dt <= 0: return
	fis.empina = _quer_empinar(); fis.passo(s); _corpo(s.linear_velocity, dt); _vira = [_vira[1], fis.vira]; _molas[0] = [_molas[0][1], fis.frente.comp]; _molas[1] = [_molas[1][1], fis.tras.comp]
	for r in c.rodas: r.ang_ant = r.ang; r.ang = wrapf(r.ang + r.w * dt, -PI, PI); r.dir_ant = r.vis_dir; r.vis_dir = r.dir; r.vis_ant = r.vis; r.vis = r.comp
## quem conduz: para onde quer levar o peso, e o que a mota lhe faz ao acelerar, ao travar e nas pancadas do piso. Contas simples, sem corpos de fisica
func _corpo(v: Vector3, dt: float) -> void:
	var b := c.global_basis; var a := ((v - _v0) / dt).limit_length(30.0) / 9.81; _v0 = v; _g = _g.lerp(Vector3(a.dot(b.x), a.y, a.dot(-b.z)), 1 - exp(-dt * 18)); var va := absf(c.vel); var ar := not fis.frente.toca and not fis.tras.toca; var anda := smoothstep(1.0, 5.0, va)
	var mole := float(Carro.SUP[fis.tras.sup][2] > .004) * smoothstep(3.0, 9.0, va); _solto = lerpf(_solto, 1.0 if ar else mole, 1 - exp(-dt * (9.0 if ar else 2.5)))
	var cavalo := smoothstep(.2, .5, fis.arfa - fis.ladeira) * float(fis.tras.toca)
	# para a frente ao acelerar, a subir e a alta velocidade (deitado sobre o deposito); para tras a travar, a descer e nas duas habilidades
	var frente := clampf(_g.z * 1.25, 0, .75) + smoothstep(16.0, 38.0, va) * .55 + clampf(fis.ladeira * 1.6, -.4, .5) * anda - clampf(-_g.z * .75, 0, .7) - fis.eg_p * .45 - cavalo * 1.1
	var alto := _solto * .75 + fis.eg_p * .30 + smoothstep(.02, .10, c.rodas[0].lomba) * .35 * anda
	var lado := clampf(fis.inclina / .72, -1.1, 1.1) * anda + fis.q * .22 * smoothstep(3.0, 9.0, va)      # o corpo entra na curva um pouco antes da mota
	cf = _mola(cf, clampf(frente, -1, 1), 8.5, .55, -_g.z * 9.0, dt); cv = _mola(cv, clampf(alto, 0, 1), 11.0, .38, -_g.y * 26.0, dt); cl = _mola(cl, lado, 8.0, .62, 0.0, dt)
	var dv: Array = c.d.get("deita", [100, 112]); cd = _mola(cd, smoothstep(dv[0], dv[1], va * 3.6) * (1 - clampf((-_g.z - .12) * 6.0, 0, 1)) * (1 - _solto) * (1 - fis.eg_p) * (1 - cavalo), 5.0, .85, 0.0, dt); cd.x = clampf(cd.x, 0, 1.03)
	cf.x = clampf(cf.x, -1.1, 1.1); cl.x = clampf(cl.x, -1.15, 1.15)
	if cv.x < -.05: cv = Vector2(-.05, maxf(cv.y, 0.0))      # o banco
	elif cv.x > 1.1: cv = Vector2(1.1, minf(cv.y, 0.0))      # pernas esticadas
static func _mola(e: Vector2, alvo: float, w: float, z: float, empurra: float, dt: float) -> Vector2:
	var vel := e.y + (w * w * (alvo - e.x) - 2 * z * w * e.y + empurra) * dt; return Vector2(e.x + vel * dt, vel)

## X, ou Shift e RB enquanto nao houver nitro montado, ou o manipulo esquerdo puxado para tras. 'pede_empinar' serve para os testes
var pede_empinar := false
func _quer_empinar() -> bool:
	if pede_empinar: return true
	var p := c.get_parent(); if p == null or not p.get("jogando") or p.get("teste") and p.teste.manda: return false
	return Input.is_action_pressed("empinar") or (c.auto and float(c.d.get("nitro", 0.0)) <= 0 and Input.is_action_pressed("sobe") and not Input.is_physical_key_pressed(KEY_E)) or Input.get_joy_axis(0, JOY_AXIS_LEFT_Y) > .75

## na primeira pessoa a cabeca acompanha so parte da inclinacao: quem conduz mantem os olhos no horizonte. Numa egua levanta-a, para nao ficar a olhar para o chao
func vista(b: Basis) -> Basis:
	var f := -b.z; var d := f.cross(Vector3.UP).normalized(); var a := atan2(b.y.dot(d), b.y.dot(d.cross(f))); return b.rotated(f.normalized(), -a * .62).rotated(d, maxf(fis.ladeira - asin(clampf(f.y, -1, 1)) - .05, 0) * .6 * fis.eg_p)

## escala so ao longo de um eixo
static func _estica(e: Vector3, k: float) -> Basis: return Basis(Vector3.RIGHT + e * (e.x * (k - 1)), Vector3.UP + e * (e.y * (k - 1)), Vector3.BACK + e * (e.z * (k - 1)))
func _process(dt: float) -> void:
	if c == null or c.rodas.size() < 4: return
	var f := 1.0 if c.freeze else Engine.get_physics_interpolation_fraction(); var vira := lerpf(_vira[0], _vira[1], f); var mf := lerpf(_molas[0][0], _molas[0][1], f) - MotaFisica.AFUNDA; var mt := lerpf(_molas[1][0], _molas[1][1], f) - MotaFisica.AFUNDA
	direcao.basis = Basis(_eixo, -vira); garfo.position = _garfo0 + _eixo * (mf / _eixo.y)
	braco.rotation.x = -(asin(clampf((_braco0.y + mt) / _braco0.length(), -1, 1)) - asin(_braco0.y / _braco0.length()))
	roda_f.rotation.x = -lerp_angle(c.rodas[0].ang_ant, c.rodas[0].ang, f); roda_t.rotation.x = -lerp_angle(c.rodas[2].ang_ant, c.rodas[2].ang, f) - braco.rotation.x
	if amort:      # a mola aponta sempre ao apoio de baixo, no braco, e encolhe com ele
		var v0: Vector3 = _am[1] - _am[0]; var v1: Vector3 = braco.transform * (_am[1] - braco.position) - _am[0]; var e0 := v0.normalized(); amort.basis = Basis(Vector3.RIGHT, Vector2(-v0.y, v0.z).angle_to(Vector2(-v1.y, v1.z)) * -1.0) * _estica(e0, v1.length() / v0.length())
	if ponteiro: ponteiro.rotation.y = -deg_to_rad(270.0) * clampf(absf(c.vel) * 3.6 / float(c.d.vel_mostrador), 0, 1.03)
	# piloto: pe no chao quando para, maos no guiador e tronco para dentro da curva
	_pe = move_toward(_pe, float(absf(c.vel) < 1.0 and fis.tras.toca), dt * (2.6 if absf(c.vel) < 1.0 else 3.4)); _t += dt; var par := smoothstep(0.0, 1.0, _pe)
	# parado respira, mexe o peso e olha em volta; a andar olha para onde a curva vai
	_olhar = lerpf(_olhar, clampf(fis.guina * .42 + fis.vira * .30 + fis.q * .10, -.65, .65) + par * (.42 * sin(_t * .43) * smoothstep(.2, .8, sin(_t * .19 + 1.0))), 1 - exp(-dt * 5))
	var k := f * c.get_physics_process_delta_time(); var x_ := cf.x + cf.y * k * float(not c.freeze); var y_ := maxf(cv.x + cv.y * k * float(not c.freeze), -.05) * (1 - par); var z_ := cl.x * (1 - par); var resp := par * (.05 * sin(_t * 1.7) + .07 * sin(_t * .31)); x_ = x_ * (1 - par * .6) + resp
	var dt_ := clampf(cd.x + cd.y * k * float(not c.freeze), 0, 1.03) * (1 - par); x_ *= 1 - dt_ * .85; y_ *= 1 - dt_ * .8; z_ *= 1 - dt_ * .35
	var a := absf(vira); var g1 := clampf(a / VIRA[0], 0, 1) if a <= VIRA[0] else clampf(1 - (a - VIRA[0]) / (VIRA[1] - VIRA[0]), 0, 1); var g2 := clampf((a - VIRA[0]) / (VIRA[1] - VIRA[0]), 0, 1); var e := vira < 0
	if not capacete.visible: dt_ *= .3      # na primeira pessoa os cotovelos dobrados tapavam a estrada
	var pesos := [par, g1 if e else 0.0, g2 if e else 0.0, 0.0 if e else g1, 0.0 if e else g2, maxf(-z_, 0), maxf(z_, 0), maxf(x_, 0), maxf(-x_, 0), y_, dt_]
	desvio = Vector3.ZERO; var cima := 0.0; var rola := 0.0
	for i in POSES.size(): var w: float = pesos[i]; var m: Array = _mexe[i]; piloto.set_blend_shape_value(_pose[i], w); membros.set_blend_shape_value(_pose[i], w); desvio += Vector3(m[0], m[1], m[2]) * w; cima += m[3] * w; rola += m[4] * w
	# a cabeca fica mais direita do que o corpo, e abana um pouco com as pancadas
	capacete.position = _cab + desvio; capacete.basis = Basis(Vector3.UP, -_olhar) * Basis(Vector3.BACK, rola + clampf(fis.inclina, -.8, .8) * .22) * Basis(Vector3.RIGHT, cima - clampf(fis.arfa, -.6, 1) * .5 - clampf(cv.y * .035, -.12, .12) + par * .05 * sin(_t * .7))
	# na primeira pessoa nao se ve o capacete nem o tronco, so os bracos e as pernas; e a mota nao tem retrovisor
	var cam := get_viewport().get_camera_3d(); capacete.visible = cam == null or cam.global_position.distance_to(capacete.global_position) > .6; piloto.visible = capacete.visible; membros.visible = not c.vazio
	if c.vazio: capacete.visible = false; piloto.visible = false
	var p := c.get_parent()
	if p and p.get("vidro_esp") and p.vidro_esp.visible: p.vidro_esp.visible = false; p.espelho.render_target_update_mode = SubViewport.UPDATE_DISABLED
