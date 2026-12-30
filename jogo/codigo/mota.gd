class_name Mota extends Node
## O que se ve da mota: direcao, forquilha, braco de tras, rodas e piloto. A fisica esta em mota_fisica.gd; aqui so se desenha o que ela diz, interpolado entre dois passos.
## O modelo (tools/build_mota.py) vem com as pecas separadas e o piloto com varias poses: 'parado' (pe no chao), 'guia_*' (maos com o guiador virado) e 'tronco_*' (corpo para dentro da curva).
const POSES := ["parado", "guia_e1", "guia_e2", "guia_d1", "guia_d2", "tronco_e", "tronco_d"]
const VIRA := [.26, .62]      # angulo do guiador em cada par de poses, igual ao de tools/piloto_motocross.py
var c: Carro; var fis := MotaFisica.new()
var direcao: Node3D; var garfo: Node3D; var braco: Node3D; var roda_f: Node3D; var roda_t: Node3D; var piloto: MeshInstance3D; var membros: MeshInstance3D; var capacete: Node3D
var amort: Node3D; var ponteiro: Node3D; var _am := [Vector3.ZERO, Vector3.ZERO]      # so na XF-17: mola de tras a vista e conta-quilometros de agulha
var _pose := PackedInt32Array(); var _pe := 1.0; var _tronco := 0.0; var _olhar := 0.0; var _cab := Vector3.ZERO; var _dentro := Vector3.ZERO; var _braco0 := Vector3.ZERO; var _garfo0 := Vector3.ZERO; var _eixo := Vector3.UP
var _vira := [0.0, 0.0]; var _molas := [[0.0, 0.0], [0.0, 0.0]]

func preparar(carro: Carro, cena: Node3D) -> void:
	c = carro; name = "Mota"; fis.preparar(c); var acha := func(n: String): return cena.find_child(n, true, false)
	direcao = acha.call("direcao"); garfo = acha.call("garfo"); braco = acha.call("braco"); roda_f = acha.call("roda_f"); roda_t = acha.call("roda_t"); piloto = acha.call("piloto"); membros = acha.call("membros"); capacete = acha.call("capacete")
	amort = acha.call("amortecedor"); ponteiro = acha.call("ponteiro"); var desc: Node3D = acha.call("descanso"); if desc: desc.visible = false      # o descanso so esta em baixo com ela estacionada (achados.gd)
	if amort: _am = c.d.amortecedor.map(func(q): return Vector3(q[0], q[1], q[2])); amort.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	for n in POSES: _pose.append(piloto.find_blend_shape_by_name(n))
	_eixo = c.v3("eixo_dir", Vector3.UP).normalized(); _cab = capacete.position; _dentro = c.v3("cabeca_dentro", Vector3.ZERO); _garfo0 = garfo.position; _braco0 = c.v3("eixo_t", Vector3.ZERO) - braco.position
	for n in [direcao, garfo, braco, roda_f, roda_t, capacete, piloto, membros]: n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	for n in [piloto, membros]: n.custom_aabb = AABB(Vector3(-.7, 0, -.7), Vector3(1.4, 2.1, 1.4))
	for k in c.mats:      # plasticos e capacete envernizados
		if k in ["ktm_Orange_Plastics", "capacete", "pil_pala", "xf_tanque", "xf_vermelho"]: c.mats[k].clearcoat_enabled = true; c.mats[k].clearcoat = .5; c.mats[k].clearcoat_roughness = .1
	for l in c.farois: l.light_energy = 0
func repor() -> void: fis.repor(); _molas = [[MotaFisica.AFUNDA, MotaFisica.AFUNDA], [MotaFisica.AFUNDA, MotaFisica.AFUNDA]]; _vira = [0.0, 0.0]

## um passo da fisica: chamado pelo carro no lugar da fisica dele
func passo(s: PhysicsDirectBodyState3D) -> void:
	var dt := s.step; if dt <= 0: return
	fis.empina = _quer_empinar(); fis.passo(s); _vira = [_vira[1], fis.vira]; _molas[0] = [_molas[0][1], fis.frente.comp]; _molas[1] = [_molas[1][1], fis.tras.comp]
	for r in c.rodas: r.ang_ant = r.ang; r.ang = wrapf(r.ang + r.w * dt, -PI, PI); r.dir_ant = r.vis_dir; r.vis_dir = r.dir; r.vis_ant = r.vis; r.vis = r.comp
## X, ou Shift e RB enquanto nao houver nitro montado, ou o manipulo esquerdo puxado para tras. 'pede_empinar' serve para os testes
var pede_empinar := false
func _quer_empinar() -> bool:
	if pede_empinar: return true
	var p := c.get_parent(); if p == null or not p.get("jogando") or p.get("teste") and p.teste.manda: return false
	return Input.is_physical_key_pressed(KEY_X) or (c.auto and float(c.d.get("nitro", 0.0)) <= 0 and Input.is_action_pressed("sobe") and not Input.is_physical_key_pressed(KEY_E)) or Input.get_joy_axis(0, JOY_AXIS_LEFT_Y) > .75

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
	_pe = move_toward(_pe, float(absf(c.vel) < 1.0 and fis.tras.toca), dt * (2.6 if absf(c.vel) < 1.0 else 3.4)); _tronco = lerpf(_tronco, clampf(fis.inclina / .75, -1, 1) * (1 - _pe), 1 - exp(-dt * 6)); _olhar = lerpf(_olhar, clampf(fis.guina * .30 + fis.vira * .25, -.45, .45), 1 - exp(-dt * 5))
	var a := absf(vira); var g1 := clampf(a / VIRA[0], 0, 1) if a <= VIRA[0] else clampf(1 - (a - VIRA[0]) / (VIRA[1] - VIRA[0]), 0, 1); var g2 := clampf((a - VIRA[0]) / (VIRA[1] - VIRA[0]), 0, 1); var e := vira < 0
	var pe := smoothstep(0.0, 1.0, _pe); var pesos := [pe, g1 if e else 0.0, g2 if e else 0.0, 0.0 if e else g1, 0.0 if e else g2, maxf(-_tronco, 0), maxf(_tronco, 0)]
	for i in POSES.size(): piloto.set_blend_shape_value(_pose[i], pesos[i]); membros.set_blend_shape_value(_pose[i], pesos[i])
	capacete.position = _cab + Vector3(_dentro.x * _tronco, _dentro.y * absf(_tronco), _dentro.z * absf(_tronco)); capacete.basis = Basis(Vector3.UP, -_olhar) * Basis(Vector3.BACK, _tronco * .10) * Basis(Vector3.RIGHT, -clampf(fis.arfa, -.6, 1) * .5)
	# na primeira pessoa nao se ve o capacete nem o tronco, so os bracos e as pernas; e a mota nao tem retrovisor
	var cam := get_viewport().get_camera_3d(); capacete.visible = cam == null or cam.global_position.distance_to(capacete.global_position) > .6; piloto.visible = capacete.visible
	var p := c.get_parent()
	if p and p.get("vidro_esp") and p.vidro_esp.visible: p.vidro_esp.visible = false; p.espelho.render_target_update_mode = SubViewport.UPDATE_DISABLED
