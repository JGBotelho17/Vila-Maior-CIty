class_name Capota extends Node3D
## Capota de lona do S2000: a tecla P abre-a e fecha-a, parado ou devagar. Aberta, somem a lona e os vidros de tras e dos lados e ve-se o habitaculo de fora.
## Os dois materiais ja nascem com recorte por transparencia: assim abrir a capota nao obriga a placa grafica a preparar nada a meio do jogo.
const VEL := 20.0      # km/h: acima disto nao mexe
const TEMPO := 1.6; const EIXO := Vector3(0, .90, 1.05)      # segundos a dobrar, e o sitio a volta do qual a lona roda
const MATS := ["capota", "vidro"]
var c: Carro; var aberta := false; var x := 0.0; var pano: MeshInstance3D      # x: 0 fechada, 1 aberta
func preparar(carro: Carro) -> void:
	c = carro; set_process(false)
	for k in MATS: var m: StandardMaterial3D = c.mats[k]; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; m.alpha_scissor_threshold = .5
	var am := ArrayMesh.new()      # copia que se dobra: a carrocaria fica quieta
	for i in c.malha.mesh.get_surface_count():
		var o := c.malha.mesh.surface_get_material(i); if o == null or o.resource_name != "capota": continue
		var a := c.malha.mesh.surface_get_arrays(i); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		for k in v.size(): v[k] -= EIXO
		a[Mesh.ARRAY_VERTEX] = v; am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); var m: StandardMaterial3D = c.mats.capota.duplicate(); am.surface_set_material(am.get_surface_count() - 1, m)
	pano = MeshInstance3D.new(); pano.mesh = am; pano.position = EIXO; pano.visible = false; add_child(pano)
## poe ja como estava gravada, sem animar
func por(a: bool) -> void: aberta = a; x = float(a); set_process(false); vestir()
func mudar() -> String:
	if absf(c.vel) * 3.6 > VEL: return "Abranda para menos de %d km/h para mexer na capota" % int(VEL)
	aberta = not aberta; set_process(true); return "A abrir a capota" if aberta else "A fechar a capota"
func _process(dt: float) -> void:
	x = move_toward(x, float(aberta), dt / TEMPO); if x == float(aberta): set_process(false)
	vestir()
func vestir() -> void:
	var meio := x > 0 and x < 1; pano.visible = meio
	if meio: var k := smoothstep(0, 1, x); pano.basis = Basis(Vector3.RIGHT, k * .55) * Basis.from_scale(Vector3(lerpf(1, .92, k), lerpf(1, .10, k), lerpf(1, .30, k))); pano.position = EIXO + Vector3(0, -.05 * k, .05 * k)
	c.mats.capota.albedo_color.a = 1.0 if x == 0 else 0.0; c.mats.vidro.albedo_color.a = 1.0 if x == 0 else 0.0
	if c.interior and c.get_parent(): var p := c.get_parent(); c.interior.visible = x > 0 or ("cam" in p and p.cam and p.cam.modo == 2)
