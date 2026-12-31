class_name Condutor extends Node3D
## Quem vai ao volante: um so modelo para todos os carros (tools/build_condutor.py), preso ao interior. Por isso so existe quando o interior se ve: na camara de dentro
## e no S2000 de capota aberta. Nos outros o vidro e escuro e por fora nao se via. Na primeira pessoa so ficam os bracos e as pernas.
## Cada mao agarra um ponto do aro e vai com ele; quando o braco chega ao fim do curso larga, volta atras e torna a agarrar, uma de cada vez. A mao de dentro mete as mudancas.
## Os ossos nao tem rotacao na pose de base: 'g' guarda para onde cada um esta virado, no espaco do carro.
const CENA := "res://carros/condutor/condutor.glb"
const VOL := Vector3(0, .77, .066); const INCL := .384; const RAIO := .172      # volante com que a pose de base foi feita, iguais aos do guiao
const SOBE := .95; const DESCE := .50; const AGARRA := .20      # ate onde cada mao acompanha o aro, para cima e para baixo (radianos), e o tempo de largar e tornar a agarrar
class Mao:
	var s := "_e"; var x := -1.0; var th := 0.0; var de := 0.0; var para := 0.0; var k := -1.0; var al := 0.0; var abre := 0.0      # th: angulo no aro a partir das 9 ou das 3; k: 0 a 1 enquanto muda de sitio; al: 1 na alavanca
var c: Carro; var esq: Skeleton3D; var tronco: Array[MeshInstance3D] = []; var maos: Array[Mao] = [Mao.new(), Mao.new()]
var _o := {}; var _p0: Array[Vector3] = []; var _pai := PackedInt32Array(); var g: Array[Basis] = []; var pos: Array[Vector3] = []
var _eixo := Vector3.ZERO; var _raio := RAIO; var _anca := Vector3.ZERO; var _alav := Vector3.ZERO; var _dentro: Mao
var _corpo := Vector3.ZERO; var _vc := Vector3.ZERO; var _olhar := 0.0; var _mud := 1; var _troca := 0.0; var _pe := 0.0; var _gira := 0.0; var _quieto := 0.0; var _reto := 0.0; var _pousa := 0.0; var _t := 0.0; var _relance := 5.0; var _tras := 0.0; var _jeito := 0.0

func preparar(carro: Carro) -> void:
	c = carro; name = "Condutor"; var cena: Node3D = load(CENA).instantiate(); add_child(cena); esq = cena.find_children("*", "Skeleton3D", true, false)[0]
	for i in esq.get_bone_count():
		_o[esq.get_bone_name(i)] = i; _pai.append(esq.get_bone_parent(i)); _p0.append(esq.get_bone_global_rest(i).origin); g.append(Basis()); pos.append(_p0[i])
	for m in cena.find_children("*", "MeshInstance3D", true, false): m.custom_aabb = AABB(Vector3(-.7, 0, -.8), Vector3(1.4, 1.6, 1.8)); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; if m.name != "malha_membros": tronco.append(m)
	for n in [self] + find_children("*", "Node3D", true, false): n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_eixo = c.volante.position; position.x = _eixo.x; _eixo.x = 0; var ol := c.v3("olhos", Vector3(-.36, 1.17, .16)); _anca = c.v3("assento", Vector3(0, ol.y - .61, clampf(ol.z - .07, _eixo.z + .37, _eixo.z + .40))); _raio = c.d.get("volante_raio", .185)
	maos[1].s = "_d"; maos[1].x = 1.0; _dentro = maos[1 if position.x < 0 else 0]; if c.d.has("alavanca"): _alav = c.v3("alavanca", Vector3.ZERO) - Vector3(position.x, 0, 0)
	_mud = c.mudanca; _gira = -c.direc * 4.2; posar()
## o boneco sem carro, para o ecra de carregamento preparar os materiais (ver aquecer.gd): assim abrir a capota nao para a imagem
static func amostra() -> Node3D:
	var n: Node3D = load(CENA).instantiate()
	for m in n.find_children("*", "MeshInstance3D", true, false): m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = 2
	return n

static func _entre(a: Vector3, b: Vector3) -> Basis:
	var x := a.cross(b); var s := x.length(); return Basis() if s < 1e-6 else Basis(x / s, atan2(s, a.dot(b)))
## dois ossos ate um alvo: devolve o meio (cotovelo ou joelho) e a ponta
static func _dobra(p: Vector3, q: Vector3, l1: float, l2: float, polo: Vector3) -> Array:
	var d := q - p; var l := minf(d.length(), (l1 + l2) * .999); var u := d.normalized(); var a := (l1 * l1 - l2 * l2 + l * l) / (2 * l); var n := (polo - u * polo.dot(u)).normalized()
	return [p + u * a + n * sqrt(maxf(l1 * l1 - a * a, 0)), p + u * l]
func _poe(n: String, b: Basis) -> void:
	var i: int = _o[n]; var k := _pai[i]; g[i] = b
	if k >= 0: pos[i] = pos[k] + g[k] * (_p0[i] - _p0[k]); esq.set_bone_pose_rotation(i, (g[k].transposed() * b).get_rotation_quaternion())
	else: esq.set_bone_pose_rotation(i, b.get_rotation_quaternion())
func _membro(a: String, b: String, m: String, alvo: Vector3, polo: Vector3, gm: Basis, meio := "") -> void:
	var ia: int = _o[a]; var ib: int = _o[b]; var im: int = _o[m]; var gp := g[_pai[ia]]; var de := pos[_pai[ia]] + gp * (_p0[ia] - _p0[_pai[ia]]); var va := _p0[ib] - _p0[ia]; var vb := _p0[im] - _p0[ib]
	var r := _dobra(de, alvo, va.length(), vb.length(), polo); var ga := _entre(gp * va, r[0] - de) * gp; _poe(a, ga); var gb := _entre(ga * vb, r[1] - r[0]) * ga
	if meio == "": _poe(b, gb)
	else:      # a torcao do pulso reparte-se pelos dois trocos do antebraco
		var e: Vector3 = (r[1] - r[0]).normalized(); var q := (gm * gb.transposed()).get_rotation_quaternion(); var t := wrapf(2 * atan2(Vector3(q.x, q.y, q.z).dot(e), q.w), -PI, PI); _poe(b, Basis(e, t * .25) * gb); _poe(meio, Basis(e, t * .7) * gb)
	_poe(m, gm)

func _process(dt: float) -> void:
	if not is_visible_in_tree(): return
	var p := c.get_parent(); var cam = p.get("cam") if p else null; var ve: bool = cam == null or cam.modo != 2
	for m in tronco: m.visible = ve
	passo(minf(dt, .05), Vector3.ZERO if c.freeze else c.acel_g, not c.freeze); posar()

## o que cada parte do corpo quer fazer neste instante
func passo(dt: float, a: Vector3, anda: bool) -> void:
	_t += dt; a = a.clampf(-1.3, 1.3); _vc += ((a - _corpo) * 90.0 - _vc * 9.5) * dt; _corpo = (_corpo + _vc * dt).clampf(-1.8, 1.8)      # o corpo e uma mola: cede, passa um pouco e assenta
	_pe = lerpf(_pe, c.trav, 1 - exp(-dt * 12)); _tras = lerpf(_tras, float(c.mudanca == -1 and c.vel < -.3), 1 - exp(-dt * 4)); _relance -= dt; if _relance < -.75: _relance = randf_range(5, 11)
	_olhar = lerpf(_olhar, -clampf(c.direc * 1.2, -.55, .55) + (signf(-position.x) * -.42 if _relance < 0 and anda and absf(c.direc) < .1 else 0.0), 1 - exp(-dt * 7))      # olha para a curva e, de vez em quando, para o espelho
	# maos no aro
	var gira := -c.direc * 4.2; var dg := gira - _gira; _gira = gira; _quieto = _quieto + dt if absf(dg) < .35 * dt else 0.0; _reto = _reto + dt if absf(gira) < .22 and absf(a.z) < .5 and c.vel > 6 else 0.0
	for i in 2:
		var m := maos[i]; var o := maos[1 - i]
		if m.k >= 0:
			m.k += dt / AGARRA; m.th = lerpf(m.de, m.para, smoothstep(0, 1, m.k)); if m.k >= 1: m.k = -1; m.th = m.para
		elif m.al <= 0:
			m.th += dg; var cima := m.x * m.th; var livre := o.k < 0 and o.al <= 0
			if cima > SOBE: _larga(m, -.25 * m.x) if livre else _corre(m, SOBE)
			elif cima < -DESCE: _larga(m, .60 * m.x) if livre else _corre(m, -DESCE)
			elif _quieto > .45 and absf(m.th) > .22 and livre: _larga(m, 0.0)      # em curva comprida ou a direito, volta a posicao de descanso
	# alavanca: ao meter mudancas, e de vez em quando a descansar nela, a direito
	if c.mudanca != _mud: _mud = c.mudanca; if anda and absf(gira) < 1.0: _troca = .52
	_troca = maxf(_troca - dt, 0); if _reto > 6: _pousa = randf_range(3.5, 7.0); _reto = -randf_range(5, 10)
	_pousa = maxf(_pousa - dt, 0) if absf(gira) < .35 and c.vel > 4 and a.z < .45 else 0.0
	var d := _dentro; var quer := _alav != Vector3.ZERO and anda and (_troca > .14 or _pousa > 0) and maos[0 if d == maos[1] else 1].k < 0
	d.al = move_toward(d.al, float(quer), dt / (.15 if _troca > 0 else .32)); if d.al > 0: d.th = 0.0; d.k = -1
	_jeito = lerpf(_jeito, (.035 if _mud % 2 == 0 else -.035) if _troca > 0 else 0.0, 1 - exp(-dt * 16))
	for m in maos: var ab := sin(PI * m.k) if m.k >= 0 else sin(PI * m.al) * .9 + .18 * m.al; m.abre = lerpf(m.abre, ab, 1 - exp(-dt * 30))
func _larga(m: Mao, para: float) -> void: m.de = m.th; m.para = para; m.k = 0
func _corre(m: Mao, lim: float) -> void: m.th = m.x * lim      # a outra mao esta no ar: esta fica e o aro corre-lhe nos dedos

func posar() -> void:
	var resp := sin(_t * 1.5) * .008; var vai := smoothstep(0, 1, _dentro.al); var lado := _dentro.x; var vira := clampf(_gira, -2.2, 2.2) / 2.2
	var tomba := Basis(Vector3.BACK, _corpo.x * .062 - vai * lado * .035) * Basis(Vector3.RIGHT, -_corpo.z * .055 + resp); var torce := Basis(Vector3.UP, vira * .07 + _tras * lado * -.22); pos[0] = _anca; esq.set_bone_pose_position(0, _anca)
	_poe("bacia", Basis()); _poe("tronco", tomba); _poe("peito", torce * tomba * tomba); _poe("pescoco", Basis(Vector3.UP, _olhar * .4 - _tras * lado * .5) * tomba)
	_poe("cabeca", Basis(Vector3.UP, _olhar - _tras * lado * 1.0) * Basis(Vector3.BACK, -_corpo.x * .10) * Basis(Vector3.RIGHT, _corpo.z * .10 - _corpo.y * .05 - resp))
	var gp := g[_o.peito]; var bv := c.volante.basis; var n := bv.z.normalized(); var plano := Basis(Vector3.RIGHT, -atan2(n.y, n.z)) * Basis(Vector3.RIGHT, INCL); var tan0 := Vector3(0, cos(INCL), -sin(INCL))
	for m in maos:
		var s := m.s; var x := m.x; var roda := Basis(n, m.th) * plano; var cima := x * m.th; var ergue := sin(PI * m.k) if m.k >= 0 else 0.0; var gm := roda
		var alvo := _eixo + roda * (_p0[_o["mao" + s]] - VOL + Vector3(x * (_raio - RAIO), 0, 0)) + (n * .055 + Vector3(x * .02, 0, 0)) * ergue; var al := smoothstep(0, 1, m.al)
		if al > 0:      # palma para baixo, em cima da bola da alavanca
			gm = Basis(gm.get_rotation_quaternion().slerp((Basis(Vector3.UP, x * .25) * Basis(Vector3.BACK, x * 1.25) * Basis(Vector3.RIGHT, INCL * .5)).get_rotation_quaternion(), al)); alvo = alvo.lerp(_alav + Vector3(x * .015, .062, .085 + _jeito), al) + Vector3(0, .05, .02) * sin(PI * al)
		_poe("ombro" + s, gp * Basis(Vector3.BACK, x * (cima * .16 + ergue * .08 - al * .10)) * Basis(Vector3.UP, x * (cima * .05 + al * .12 + .03)))      # o ombro sobe e avanca com a mao
		_membro("braco" + s, "antebraco" + s, "mao" + s, alvo, Vector3(x * (.85 + cima * .55 + ergue * .5 - al * .35) - _corpo.x * .30, -1 + _corpo.y * .25, .10 + al * .5), gm, "radio" + s)
		var bate := maxf(sin(_t * 11), 0) * .16 * float(_pousa > 1.0 and fmod(_t, 4.0) < 1.1) * al      # tamborila na alavanca
		_poe("dedos" + s, gm * Basis(tan0, -x * (m.abre * .55 + bate))); _poe("pontas" + s, gm * Basis(tan0, -x * (m.abre * 1.25 + bate))); _poe("polegar" + s, gm * Basis(tan0, x * m.abre * .35))
		var tz := _p0[_o["pe" + s]]; var t := Vector3(tz.x, tz.y + _eixo.y - VOL.y - .02, tz.z + _eixo.z - VOL.z); var pisa := maxf(c.acel, _pe) if x > 0 else clampf(_troca * 5, 0, 1); if x > 0: t.x -= _pe * .09
		t.z -= pisa * .03; _membro("coxa" + s, "perna" + s, "pe" + s, t, Vector3(x * .30 - _corpo.x * .10, 1, -.2), Basis(Vector3.RIGHT, -.20 * pisa))      # direito: acelerador e travao; esquerdo: embraiagem
