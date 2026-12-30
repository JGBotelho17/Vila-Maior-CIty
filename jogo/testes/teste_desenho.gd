extends RefCounted
## desenho: quanto pesa cada parte da imagem, em triangulos e chamadas, nas mesmas vistas. Precisa de ecra (xvfb serve): --teste=desenho "x,z" ... ou sem nada para as vistas de sempre
const VISTAS := {"Vila Maior, centro" = "-1500,300", "Avenida do Padrao" = "-1777,329", "Canedo" = "1100,-1500", "mata da N223" = "1913,-3987", "mata da EN 222" = "1415,-2570", "Gaeta" = "-3700,900", "Guisande" = "1200,3600"}
func correr(t, op) -> void:
	var p = t.principal; p.jogar(); p.jogando = false; p.hora = 12.0; t.get_viewport().use_taa = false; p.hud.visible = false
	if not OS.has_environment("RAIO_Q"): p.mundo.raio = 1400.0      # RAIO_Q: o alcance de cada qualidade
	var l := {}; if op.size(): for o in op: l[o] = o
	else: l = VISTAS
	for nome in l:
		var a: PackedStringArray = l[nome].split(","); var o := Vector3(float(a[0]), 0, float(a[1])); o.y = p.mundo.altura(o.x, o.z); RenderingServer.render_loop_enabled = false
		var e: Dictionary = p.mundo.estrada_para(Vector2(o.x, o.z)); p.carro.repor(e.p + Vector3(0, .35, 0), atan2(-e.dir.x, -e.dir.z)); await t.passos(5); p.mundo.actualizar(e.p, true)
		while p.mundo.pedidos.size(): await t.get_tree().process_frame; p.mundo.actualizar(e.p, true)
		for k in 3: p.mundo.actualizar(e.p, true)
		p.carro.freeze = true; p._cam(0, true); await t.get_tree().process_frame; p.set_process(false)
		print("%s  %s" % [nome, e.p.round()])
		for rumo in 2:
			p.cam.global_position = e.p + Vector3(0, 2.0, 0); p.cam.rotation = Vector3(0, atan2(-e.dir.x, -e.dir.z) + rumo * PI, 0); p.cam.fov = 62; RenderingServer.render_loop_enabled = true
			for k in 3: await t.get_tree().process_frame
			var tudo := _conta(t); var linha := "  rumo %d: tudo %s |" % [rumo, _txt(tudo)]
			for g in ["sombras", "solidos", "outros", "detalhes", "chao", "rente", "terreno", "impostores", "arvores", "aderecos", "erva", "resto"]:
				if OS.has_environment("SO_TOTAL"): break
				var v := _grupo(p, g); for x in v: x.visible = false
				if g == "sombras": p.sol.shadow_enabled = false
				for k in 2: await t.get_tree().process_frame
				var c := _conta(t); linha += " %s %s" % [g, _txt([tudo[0] - c[0], tudo[1] - c[1]])]; for x in v: x.visible = true
				p.sol.shadow_enabled = true
			print(linha)
		p.set_process(true)
	t.ok("contou o desenho", true)
func _conta(_t) -> Array: return [Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)]
func _txt(c: Array) -> String: return "%.2fM/%d" % c
func _grupo(p, g: String) -> Array:
	var v := []; var m: Mundo = p.mundo
	if g == "erva": return [m.erva] if m.erva.visible else []
	if g == "resto": return p.get_children().filter(func(x): return x is Node3D and x != m and x != p.sol and x != p.cam and x.visible)
	for b in m.blocos.values():
		for x in b.no.get_children():
			if not x is GeometryInstance3D:
				if g == "arvores" and b.perto and x == b.det: v.append(x)
				elif g == "aderecos" and x is Node3D and x != b.get("det"): v.append(x)
				continue
			var q := "aderecos"
			if x == b.ter or x == b.get("som"): q = "terreno"
			elif x is MeshInstance3D and x.mesh == b.r.solidos: q = "solidos"
			elif x is MeshInstance3D and x.mesh == b.r.outros: q = "outros"
			elif x is MeshInstance3D and x.mesh == b.r.detalhes: q = "detalhes"
			elif x is MeshInstance3D and x.mesh == b.r.get("chao"): q = "chao"
			elif x is MeshInstance3D and x.mesh == b.r.get("rente"): q = "rente"
			elif x is MultiMeshInstance3D and x.multimesh.mesh == m.imp_malha: q = "impostores"
			if q == g: v.append(x)
	return v.filter(func(x): return x.visible)
