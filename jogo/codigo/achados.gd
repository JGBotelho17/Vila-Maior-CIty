class_name Achados extends Node3D
## Motas e carros que nao se compram: estao parados num sitio do mapa e quem la chega fica com eles. Para ja so a XF-17, no cais da Rua da Ribeirinha, junto ao Inha.
## O sitio vem do mapa ('locais_jogo' com este id: x, z e r, a direcao para onde aponta); sem ele vale o da tabela. A altura e a do que la estiver: tabuado ou terreno.
const LISTA := [{id = "xf17", n = "Famel XF-17 Super", txt = "Está à tua espera. Fica com ela e leva-a daqui", sitio = "Cais da Ribeirinha", p = [2993.15, -2665.69, 2.5656]}]
const RAIO := 9.0; const LONGE := 260.0
const DE_PASSEIO := ["piloto", "membros", "capacete"]      # so com alguem em cima
var p; var nos := {}; var _t := 0.0

func preparar(principal) -> void: p = principal
func _process(dt: float) -> void:
	_t -= dt; if _t > 0 or p == null or p.carro == null: return
	_t = .5; ver()
## poe ou tira cada um conforme a garagem e a distancia; o modelo carrega-se noutra thread antes de se ver
func ver() -> void:
	for f in LISTA:
		var falta: bool = not p.gar.meus.has(f.id) and p.gar.atual != f.id; var o := Locais.lugar(p.mundo.info, f); var perto: bool = falta and Vector2(p.carro.global_position.x - o[0], p.carro.global_position.z - o[1]).length() < LONGE
		if nos.has(f.id):
			if not perto: nos[f.id].queue_free(); nos.erase(f.id)
			else: _assentar(nos[f.id], o)
		elif perto: _por(f, o)
func _por(f: Dictionary, o: Array) -> void:
	var cam: String = Garagem.ficha(f.id).pasta + "/" + String(f.id) + ".glb"; var e := ResourceLoader.load_threaded_get_status(cam)
	if not ResourceLoader.has_cached(cam):
		if e == ResourceLoader.THREAD_LOAD_INVALID_RESOURCE: ResourceLoader.load_threaded_request(cam); return
		if e == ResourceLoader.THREAD_LOAD_IN_PROGRESS: return
	var cena: PackedScene = ResourceLoader.load_threaded_get(cam) if e == ResourceLoader.THREAD_LOAD_LOADED else load(cam)
	var no := StaticBody3D.new(); no.collision_layer = 2; no.collision_mask = 0; no.rotation.y = o[2]; var m: Node3D = cena.instantiate(); no.add_child(m)
	for n in DE_PASSEIO: var x := m.find_child(n, true, false); if x: x.visible = false
	var g: Node3D = m.find_child("direcao", true, false); if g: var q: Array = Garagem.dados(f.id).eixo_dir; g.basis = Basis(Vector3(q[0], q[1], q[2]).normalized(), .38)      # guiador virado, como quem a deixou no descanso
	var cs := CollisionShape3D.new(); var b := BoxShape3D.new(); b.size = Vector3(.35, .9, 1.75); cs.shape = b; cs.position.y = .5; no.add_child(cs); add_child(no); nos[f.id] = no; _assentar(no, o)
## o tabuado do cais pode aparecer depois do terreno: a altura confirma-se enquanto se esta por perto
func _assentar(no: StaticBody3D, o: Array) -> void:
	var y := chao(o[0], o[1], no.get_rid()); if absf(no.position.y - y) > .004 or no.position.x != o[0]: no.position = Vector3(o[0], y, o[1])
func chao(x: float, z: float, fora := RID()) -> float:
	var y: float = p.mundo.altura(x, z); var r := PhysicsRayQueryParameters3D.create(Vector3(x, y + 6, z), Vector3(x, y - .5, z), 2); if fora.is_valid(): r.exclude = [fora]
	var h := get_world_3d().direct_space_state.intersect_ray(r); return maxf(y, h.position.y) if h else y

## o que ha para levar aqui, no formato de Trabalhos.perto()
func aqui(c: Vector3) -> Dictionary:
	if p.gar.emprestado.size(): return {}
	for f in LISTA: if nos.has(f.id) and not p.gar.meus.has(f.id) and nos[f.id].global_position.distance_to(c) < RAIO: return {t = "achado", titulo = f.n, txt = f.txt, preco = 0, local = true, id = f.id}
	return {}
## fica com ela e sai logo dali a conduzi-la; o carro em que se veio vai para a garagem, com a gasolina e os danos que tinha
func levar(id: String) -> void:
	if not nos.has(id) or p.gar.meus.has(id): return
	var no: Node3D = nos[id]; var onde := no.global_position; var ry := no.global_rotation.y; var c: Carro = p.carro; var g: Garagem = p.gar; nos.erase(id); no.free()
	g.meu().uso = [clampf(c.comb / c.d.deposito, 0, 1), c.dano] + Array(c.zonas); g.meus[id] = g._novo(); g.atual = id; p.corte(); p.atualizar_carro(); c = p.carro
	c.repor(onde + Vector3(0, .05, 0), ry); c.reparar(); c.comb = c.d.deposito; c.freeze = p.parado(); p.som.toque("premio"); p.som.toque("arranque", 1.5); p.dizer("A %s é tua. O outro carro foi para a garagem" % Garagem.ficha(id).n, 4.0)
	if not p.teste: p.gravar()
