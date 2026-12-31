class_name Volta extends RefCounted
## O que se ve a volta do mapa, no mapa grande e no pequeno: relevo verde e as ruas que saem, a apagar-se. Feito por tools/volta.py. So desenho: o GPS e o mundo nao o conhecem.
const LARGURA := {primary = 7.0, secondary = 6.6, tertiary = 6.0, residential = 5.2, unclassified = 4.8}
const PERTO := 140.0      # no mapa pequeno a rua acaba logo a seguir ao limite, para nao parecer que se pode seguir por ela
static var feito := {}      # os dois mapas usam o mesmo
var tex: Texture2D; var area := Rect2(); var cor := Color(.055, .07, .085); var ruas: Array = []
static func ler(pasta: String) -> Volta:
	if not feito.has(pasta): var v := Volta.new(); v._ler(pasta); feito[pasta] = v
	return feito[pasta]
## um mapa feito antes da 0.37 nao tem estes ficheiros: fica o fundo escuro de antes
func _ler(pasta: String) -> void:
	if not FileAccess.file_exists(pasta + "/volta.json") or not ResourceLoader.exists(pasta + "/mapa_volta.png"): return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(pasta + "/volta.json")); tex = load(pasta + "/mapa_volta.png"); var m := float(d.raio); area = Rect2(-m, -m, m * 2, m * 2); cor = Color(d.fundo[0], d.fundo[1], d.fundo[2])
	for e in d.ruas:
		var v := PackedVector2Array(); var r := {c = e.c, w = LARGURA.get(e.c, 4.0), cores = PackedColorArray(), escuro = PackedColorArray(), cores_perto = PackedColorArray(), escuro_perto = PackedColorArray()}
		var c1: Color = MapaGrande.RUA.get(e.c, [Color(.70, .73, .76)])[0]; var c2: Color = Minimapa.COR.get(e.c, Color(.62, .66, .70))
		for q in e.p:
			v.append(Vector2(q[0], q[1])); var a := 1 - smoothstep(0.0, float(d.some), float(q[2])); var b := 1 - smoothstep(0.0, PERTO, float(q[2]))
			r.cores.append(Color(c1, a)); r.escuro.append(Color(.06, .075, .09, a)); r.cores_perto.append(Color(c2, b)); r.escuro_perto.append(Color(.03, .04, .05, .9 * b))
		r.v = v; r.r = Rect2(v[0], Vector2.ZERO); for q in v: r.r = r.r.expand(q)
		r.r = r.r.grow(4); ruas.append(r)
