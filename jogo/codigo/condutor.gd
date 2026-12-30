class_name Condutor extends Node3D
## Quem vai ao volante: um so modelo para todos os carros (tools/build_condutor.py), preso ao interior. Por isso so existe quando o interior se ve: na camara de dentro
## e no S2000 de capota aberta. Nos outros o vidro e escuro e por fora nao se via. As maos seguem o aro, o corpo cede as curvas e as travagens, e na primeira pessoa so ficam os bracos e as pernas.
## Os ossos nao tem rotacao na pose de base: 'g' guarda para onde cada um esta virado, no espaco do carro.
const CENA := "res://carros/condutor/condutor.glb"
const VOL := Vector3(0, .77, .066); const INCL := .384; const RAIO := .172      # volante com que a pose de base foi feita, iguais aos do guiao
const SOBE := 1.15; const DESCE := .4      # radianos: ate aqui a mao vai agarrada ao aro; dai em diante o aro corre-lhe na mao. A de baixo larga mais cedo, que o braco nao chega la
var c: Carro; var esq: Skeleton3D; var cabeca: MeshInstance3D; var corpo: MeshInstance3D
var _o := {}; var _p0: Array[Vector3] = []; var _pai := PackedInt32Array(); var g: Array[Basis] = []; var pos: Array[Vector3] = []
var _eixo := Vector3.ZERO; var _raio := RAIO; var _anca := Vector3.ZERO; var _alav := Vector3.ZERO; var _lado := "_d"; var _g := Vector3.ZERO; var _olhar := 0.0; var _mud := 1; var _troca := 0.0; var _pe := 0.0

func preparar(carro: Carro) -> void:
	c = carro; name = "Condutor"; var cena: Node3D = load(CENA).instantiate(); add_child(cena); esq = cena.find_children("*", "Skeleton3D", true, false)[0]; corpo = cena.find_child("malha_corpo", true, false); cabeca = cena.find_child("malha_cabeca", true, false)
	for i in esq.get_bone_count():
		_o[esq.get_bone_name(i)] = i; _pai.append(esq.get_bone_parent(i)); _p0.append(esq.get_bone_global_rest(i).origin); g.append(Basis()); pos.append(_p0[i])
	for m in [corpo, cabeca]: m.material_override = material(); m.custom_aabb = AABB(Vector3(-.6, 0, -.75), Vector3(1.2, 1.5, 1.7)); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	for n in [self] + find_children("*", "Node3D", true, false): n.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_eixo = c.volante.position; position.x = _eixo.x; _eixo.x = 0; var ol := c.v3("olhos", Vector3(-.36, 1.17, .16)); _anca = c.v3("assento", Vector3(0, ol.y - .60, minf(ol.z + .03, _eixo.z + .49))); _raio = c.d.get("volante_raio", .185)
	_lado = "_d" if position.x < 0 else "_e"; if c.d.has("alavanca"): _alav = c.v3("alavanca", Vector3.ZERO) - Vector3(position.x, 0, 0)
	_mud = c.mudanca; posar()
## o boneco sem carro, para o ecra de carregamento preparar o material (ver aquecer.gd): assim abrir a capota nao para a imagem
static func amostra() -> Node3D:
	var n: Node3D = load(CENA).instantiate()
	for m in n.find_children("*", "MeshInstance3D", true, false): m.material_override = material(); m.gi_mode = GeometryInstance3D.GI_MODE_DISABLED; m.layers = 2
	return n
static var _mat: StandardMaterial3D
static func material() -> StandardMaterial3D:
	if _mat == null: _mat = StandardMaterial3D.new(); _mat.vertex_color_use_as_albedo = true; _mat.roughness = .8
	return _mat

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
func _membro(a: String, b: String, m: String, alvo: Vector3, polo: Vector3, gm: Basis, roda: float) -> void:
	var ia: int = _o[a]; var ib: int = _o[b]; var im: int = _o[m]; var gp := g[_pai[ia]]; var de := pos[_pai[ia]] + gp * (_p0[ia] - _p0[_pai[ia]]); var va := _p0[ib] - _p0[ia]; var vb := _p0[im] - _p0[ib]
	var r := _dobra(de, alvo, va.length(), vb.length(), polo); var ga := _entre(gp * va, r[0] - de) * gp; _poe(a, ga); var gb := _entre(ga * vb, r[1] - r[0]) * ga
	if roda > 0: var e: Vector3 = (r[1] - r[0]).normalized(); var q := (gm * gb.transposed()).get_rotation_quaternion(); gb = Basis(e, 2 * atan2(Vector3(q.x, q.y, q.z).dot(e), q.w) * roda) * gb      # o antebraco roda com o pulso
	_poe(b, gb); _poe(m, gm)

func _process(dt: float) -> void:
	if not is_visible_in_tree(): return
	var p := c.get_parent(); var cam = p.get("cam") if p else null; cabeca.visible = cam == null or cam.modo != 2
	var a := Vector3.ZERO if c.freeze else c.acel_g; _g = _g.lerp(a.clampf(-1.3, 1.3), 1 - exp(-dt * 5)); _olhar = lerpf(_olhar, -c.direc * .55, 1 - exp(-dt * 6)); _pe = lerpf(_pe, c.trav, 1 - exp(-dt * 12))
	if c.mudanca != _mud: _mud = c.mudanca; if _alav != Vector3.ZERO and not c.freeze: _troca = .62
	_troca = maxf(_troca - dt, 0); posar()

func posar() -> void:
	var tomba := Basis(Vector3.BACK, _g.x * .075) * Basis(Vector3.RIGHT, -_g.z * .07); pos[0] = _anca; esq.set_bone_pose_position(0, _anca)
	_poe("bacia", Basis()); _poe("tronco", tomba); _poe("peito", tomba * tomba); _poe("pescoco", Basis(Vector3.UP, _olhar * .4) * tomba); _poe("cabeca", Basis(Vector3.UP, _olhar) * Basis(Vector3.BACK, -_g.x * .06) * Basis(Vector3.RIGHT, _g.z * .05 - _g.y * .02))
	# maos: o volante da pose de base e levado para o deste carro, e rodado com ele
	var bv := c.volante.basis; var n := bv.z.normalized(); var plano := Basis(Vector3.RIGHT, -atan2(n.y, n.z)) * Basis(Vector3.RIGHT, INCL); var gira := c.direc * 4.2; var vai := sin(PI * smoothstep(0, 1, 1 - _troca / .62)) if _troca > 0 else 0.0
	for s in ["_e", "_d"]:
		var x := -1.0 if s == "_e" else 1.0; var roda := Basis(n, clampf(-gira, -SOBE if x < 0 else -DESCE, DESCE if x < 0 else SOBE)) * plano; var gm := roda; var alvo := _eixo + roda * (_p0[_o["mao" + s]] - VOL + Vector3(x * (_raio - RAIO), 0, 0))
		if vai > 0 and s == _lado: gm = Basis(gm.get_rotation_quaternion().slerp((Basis(Vector3.BACK, -x * 1.2) * Basis(Vector3.RIGHT, .15)).get_rotation_quaternion(), vai)); alvo = alvo.lerp(_alav + Vector3(0, .055, .085), vai)      # vai a alavanca e volta
		_membro("braco" + s, "antebraco" + s, "mao" + s, alvo, Vector3(x * .55, -1, .15), gm, .5)
		var tz := _p0[_o["pe" + s]]; var t := Vector3(tz.x, tz.y + _eixo.y - VOL.y - .02, tz.z + _eixo.z - VOL.z); if s == "_d": t.x -= _pe * .09; t.z -= maxf(c.acel, _pe) * .02      # o pe direito passa do acelerador para o travao
		_membro("coxa" + s, "perna" + s, "pe" + s, t, Vector3(x * .28, 1, -.2), Basis(Vector3.RIGHT, -.18 * maxf(c.acel, _pe) if s == "_d" else 0.0), 0)
