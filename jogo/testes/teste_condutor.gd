extends RefCounted
## condutor sentado: as maos ficam no aro, o corpo mexe-se, so se ve quando faz falta. Com 'fotos' (precisa de ecra) guarda imagens em /tmp/cond_*.jpg: condutor fotos [id do carro...]
func correr(t, op) -> void:
	var p = t.principal
	if op.size() and op[0] == "fotos": await _fotos(t, op.slice(1)); return
	if op.size() and op[0] == "custo": await _custo(t); return
	for q in Garagem.CARROS:
		if op.size() > 1 and q.id != op[1]: continue
		p.gar.atual = q.id; if not p.gar.meus.has(q.id): p.gar.meus[q.id] = p.gar.meus.values()[0].duplicate(true)
		p.atualizar_carro(); var c: Carro = p.carro; await t.passos(5)
		if c.mota: t.ok(q.id + ": a mota nao tem condutor de carro", c.condutor == null); continue
		var d := c.condutor; p._cam(2, true); var pior := 0.0; var liso := true
		for k in 41:
			c.direc = -1 + k * .05; c._process(0); d.posar()
			var n := c.volante.basis.z.normalized()
			for s in ["_e", "_d"]:
				if op.size() and op[0] == 'ver' and k % 10 == 0: print(q.id, s, ' dir %.2f' % c.direc, ' mao ', d.pos[d._o['mao' + s]], ' ombro ', d.pos[d._o['braco' + s]], ' eixo ', d._eixo)
				var m: Vector3 = d.pos[d._o["mao" + s]] - d._eixo; var no_plano := m - n * m.dot(n); pior = maxf(pior, absf(no_plano.length() - d._raio - .028))
			for b in d.g: liso = liso and b.is_finite() and absf(b.determinant() - 1) < .01
		t.ok(q.id + ": as maos nao largam o aro", pior < .03, "desvio %.3f m" % pior); t.ok(q.id + ": ossos sem erros", liso)
		for k in 2: await t.get_tree().process_frame
		t.ok(q.id + ": na camara de dentro so sem a cabeca", d.is_visible_in_tree() and not d.cabeca.visible); p._cam(0, true)
		if c.capota == null: t.ok(q.id + ": por fora nao se desenha", not d.is_visible_in_tree())
	p.gar.atual = "s2000"; p.atualizar_carro(); var s: Carro = p.carro; s.capota.por(false); t.ok("S2000 fechado: nao se desenha", not s.condutor.is_visible_in_tree()); s.capota.por(true); await t.get_tree().process_frame; await t.get_tree().process_frame; t.ok("S2000 aberto: ve-se inteiro", s.condutor.is_visible_in_tree() and s.condutor.cabeca.visible)
	s.condutor._g = Vector3(1, 0, 0); s.condutor.posar(); var a: Vector3 = s.condutor.pos[s.condutor._o.cabeca]; s.condutor._g = Vector3(-1, 0, 0); s.condutor.posar(); var b: Vector3 = s.condutor.pos[s.condutor._o.cabeca]; t.ok("o corpo cede para fora da curva", a.x < b.x - .05, "%.2f m de um lado ao outro" % (b.x - a.x))
func _custo(t) -> void:
	var p = t.principal; p.gar.atual = "s2000"; if not p.gar.meus.has("s2000"): p.gar.meus.s2000 = p.gar.meus.values()[0].duplicate(true)
	p.atualizar_carro(); var d: Condutor = p.carro.condutor; var t0 := Time.get_ticks_usec(); for i in 5000: d.posar()
	print("  condutor: %.3f ms por imagem no processador" % ((Time.get_ticks_usec() - t0) / 5e6)); t.ok("custa menos de 0,3 ms", Time.get_ticks_usec() - t0 < 1500000)
func _fotos(t, ids) -> void:
	var p = t.principal; p.hud.visible = false; p.painel.visible = false; p.jogando = false; p.hora = 15; var i := 0
	for id in ids:
		p.gar.atual = id; if not p.gar.meus.has(id): p.gar.meus[id] = p.gar.meus.values()[0].duplicate(true)
		p.atualizar_carro(); var c: Carro = p.carro; c.repor(Vector3(-1500, p.mundo.altura(-1500, 300), 300), 0); p._repor_estrada(); p.mundo.actualizar(c.global_position, true)
		while p.mundo.pedidos.size(): await t.get_tree().process_frame; p.mundo.actualizar(c.global_position, true)
		c.alvo_trav = .4; if c.capota: c.capota.por(true)
		await t.passos(90); p.set_process(false); c.freeze = true; c.set_physics_process(false)
		# [camara, viragem, travagem ou aceleracao g, posicao relativa ao carro ou nada, alvo]
		var vis := [[2, 0.0, Vector3.ZERO, null, null], [2, .35, Vector3.ZERO, null, null]]
		if c.capota: vis += [[0, 0.0, Vector3.ZERO, null, null], [0, .3, Vector3(.9, 0, 0), Vector3(-2.3, 1.75, 1.9), Vector3(-.3, .85, .2)], [0, -.3, Vector3(-.9, 0, 0), Vector3(-1.7, 1.45, -1.5), Vector3(-.3, .9, .3)], [0, 0.0, Vector3.ZERO, Vector3(-1.35, 1.35, .2), Vector3(-.3, .8, .2)], [0, 0.0, Vector3.ZERO, Vector3(.45, 1.45, -.5), Vector3(-.36, .85, .25)]]
		if OS.has_environment("SEM_CONDUTOR"): c.condutor.visible = false
		for v in vis:
			p._cam(v[0], true); c.direc = v[1]; p.cam.passo(.016); if v[3] != null: p.cam.global_transform = Transform3D(Basis(), c.global_transform * v[3]); p.cam.look_at(c.global_transform * v[4]); p.cam.fov = 50; p.cam.near = .05
			p._ceu(); RenderingServer.render_loop_enabled = true
			for k in 4: c.condutor._g = v[2]; await t.get_tree().process_frame; c.condutor._g = v[2]
			await RenderingServer.frame_post_draw; print("  %s %d: %d triangulos, %d chamadas" % [id, i, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)]); RenderingServer.render_loop_enabled = false; p.get_viewport().get_texture().get_image().save_jpg("/tmp/cond_%s_%d.jpg" % [id, i % 100], .9); i += 1
		i = 0; p.set_process(true); c.freeze = false
