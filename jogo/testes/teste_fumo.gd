extends RefCounted
## Imagens do fumo preto do Golf 3 e do Golf IV, com ecra: --teste=fumo fotos PASTA   Parado no corte e a andar, 1, 2 e 3 s depois de o carro passar.
func fotos(t, pasta: String) -> void:
	var p = t.principal; p.d.qualidade = 1; p.hora = 13.0; p.hud.visible = false; p.painel.visible = false; p.transito.ligar(false); var r := {}
	for e in p.mundo.estradas:      # uma reta comprida e quase plana
		if e.w < 6 or e.p.size() < 3: continue
		var a := Vector3(e.p[0][0], e.p[0][1], e.p[0][2]); var b := Vector3(e.p[-1][0], e.p[-1][1], e.p[-1][2]); var l := a.distance_to(b); var soma := 0.0
		for i in e.p.size() - 1: soma += Vector2(e.p[i + 1][0] - e.p[i][0], e.p[i + 1][2] - e.p[i][2]).length()
		if soma < l * 1.002 and absf(b.y - a.y) < l * .03 and l > r.get("l", 130.0) and l < 400: r = {l = l, a = a, b = b}
	var d: Vector3 = (r.b - r.a).normalized(); var ry := atan2(-d.x, -d.z); print("  reta de %.0f m em %s" % [r.l, r.a])
	# so o carro, o fumo e um chao liso: sem placa grafica, desenhar o mapa em todas as imagens levava horas. Corre com SEM_3D=1 QUAL=0 e --fixed-fps 20
	p.mundo.visible = false; p.get_viewport().disable_3d = false; var ch := MeshInstance3D.new(); var pl := PlaneMesh.new(); pl.size = Vector2(12, 900); ch.mesh = pl; var mt := StandardMaterial3D.new(); mt.albedo_color = Color(.34, .34, .35); ch.material_override = mt; p.add_child(ch); var meio: Vector3 = (r.a + r.b) / 2; ch.global_transform = Transform3D(Basis.looking_at(r.b - r.a), meio + Vector3.DOWN * .5)
	for id in ["golf3", "golf"]:
		p.jogar(); p.gar.atual = id; p.atualizar_carro(); var c: Carro = p.carro; await t._carregado(r.a); c.repor(r.a + d * 15 + Vector3(0, .3, 0), ry); c.motor_ligado = true; c.auto = false; c.mudar(0); c.alvo_acel = 0; c.alvo_trav = 1; await t.passos(60)
		p.jogando = false; p.set_process(false); c.pede_fumo = true; RenderingServer.render_loop_enabled = true
		await _anda(t, p, 150); _ve(p, c.global_position - d * 6.5 + d.cross(Vector3.UP) * 2.6 + Vector3.UP * 1.7, c.global_position + Vector3.UP * .5); await _foto(p, pasta, id + "_parado"); p.set_process(true)
		var o: Vector3 = c.global_position + d * 25; c.pede_fumo = false; await _anda(t, p, 250); c.alvo_trav = 0; c.mudar(3); c.linear_velocity = d * 15; p.set_process(false); for q in c.rodas: q.w = 15 / c.d.raio
		c.alvo_acel = .5; c.pede_fumo = true; var passou := 0.0; var n := 0
		for k in 90:      # 10 imagens por segundo
			await _anda(t, p, 12); c.linear_velocity = d * 15 + Vector3.UP * c.linear_velocity.y
			if passou == 0.0 and (c.global_position - o).dot(d) > 0: passou = .1
			elif passou > 0: passou += .1
			_ve(p, o - d * 6 + d.cross(Vector3.UP) * 9.0 + Vector3.UP * 2.6, o + d * 8 + Vector3.UP * .6)
			if passou > n + 1: n += 1; c.pede_fumo = n < 1; await _foto(p, pasta, "%s_%ds" % [id, n]); if n == 4: break
func _ve(p, de: Vector3, para: Vector3) -> void: p.cam.global_transform = Transform3D(Basis(), de).looking_at(para); p.cam.fov = 62; p.mundo.actualizar(de)
func _anda(t, p, n: int) -> void:
	for k in n: await t.passos(1); p.efeitos.passo(1 / 120.0)
func _foto(p, pasta: String, nome: String) -> void: await RenderingServer.frame_post_draw; p.get_viewport().get_texture().get_image().save_jpg("%s/%s.jpg" % [pasta, nome], .9)
