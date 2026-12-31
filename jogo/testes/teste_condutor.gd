extends RefCounted
## condutor sentado: ha sempre uma mao no aro, elas trocam de sitio quando ele roda muito, o corpo mexe-se, e so se ve quando faz falta.
## Com ecra: condutor fotos [id...] guarda /tmp/cond_ID_N.jpg; condutor preparado (com AQUECE=1) conta o que a placa ainda tem de preparar; condutor filme ID VISTA (0 lado, 1 frente, 2 dentro, 3 jogo) guarda /tmp/filme/N.jpg, a 15 por segundo
func correr(t, op) -> void:
	var p = t.principal
	if op.size() and op[0] in ["fotos", "filme"]: await _imagens(t, op); return
	if op.size() and op[0] == "custo": await _custo(t); return
	if op.size() and op[0] == "preparado": await _preparado(t); return
	for q in Garagem.CARROS:
		p.gar.atual = q.id; p.atualizar_carro(); var c: Carro = p.carro; await t.passos(5)
		if c.mota: t.ok(q.id + ": a mota nao tem condutor de carro", c.condutor == null); continue
		var d := c.condutor; p._cam(2, true); d.set_process(false); var pior := 0.0; var liso := true; var sempre := true; var trocas := 0; var cot := [9.0, 0.0]; var no_ar := [false, false]
		for k in 900:      # 15 s a virar de um lado ao outro, devagar e depressa
			c.direc = sin(k / 60.0 * (1.0 if k < 450 else 3.0)); c._process(0); d.passo(1 / 60.0, Vector3(c.direc, 0, 0), true); d.posar(); var n := c.volante.basis.z.normalized(); var agarradas := 0
			for i in 2:
				var m := d.maos[i]; if m.k >= 0 and not no_ar[i]: trocas += 1
				no_ar[i] = m.k >= 0; if m.k >= 0 or m.al > 0: continue
				agarradas += 1; var v: Vector3 = d.pos[d._o["mao" + m.s]] - d._eixo; pior = maxf(pior, absf((v - n * v.dot(n)).length() - (d._p0[d._o.mao_d] - d.VOL - Vector3(0, sin(d.INCL), cos(d.INCL)) * (d._p0[d._o.mao_d] - d.VOL).dot(Vector3(0, sin(d.INCL), cos(d.INCL))) + Vector3(d._raio - d.RAIO, 0, 0)).length()))
				var o1: Vector3 = d.pos[d._o["antebraco" + m.s]]; var an := rad_to_deg((d.pos[d._o["braco" + m.s]] - o1).angle_to(d.pos[d._o["mao" + m.s]] - o1)); cot = [minf(cot[0] if cot[0] > 9 else 180.0, an), maxf(cot[1], an)]
			sempre = sempre and agarradas > 0
			for b in d.g: liso = liso and b.is_finite() and absf(b.determinant() - 1) < .01
		t.ok(q.id + ": ha sempre uma mao no aro", sempre); t.ok(q.id + ": as maos agarram o aro", pior < .02, "desvio %.3f m" % pior); t.ok(q.id + ": as maos trocam de sitio", trocas >= 8, trocas); t.ok(q.id + ": os cotovelos dobram", cot[1] - cot[0] > 25 and cot[1] < 178, "de %.0f a %.0f graus" % cot); t.ok(q.id + ": ossos sem erros", liso)
		c.direc = 0; for k in 90: d.passo(1 / 60.0, Vector3.ZERO, true)
		t.ok(q.id + ": a direito as maos voltam ao sitio", absf(d.maos[0].th) < .23 and absf(d.maos[1].th) < .23); c.mudanca = 2 if d._mud != 2 else 3; var foi := 0.0; var perto := 9.0
		for k in 60: d.passo(1 / 60.0, Vector3.ZERO, true); d.posar(); foi = maxf(foi, d._dentro.al); perto = minf(perto, d.pos[d._o["mao" + d._dentro.s]].distance_to(d._alav))
		t.ok(q.id + ": a mao vai a alavanca e volta", foi == 1 and d._dentro.al == 0 and perto < .16, "a %.2f m" % perto); d.set_process(true)
		for k in 2: await t.get_tree().process_frame
		t.ok(q.id + ": na camara de dentro so bracos e pernas", d.is_visible_in_tree() and d.tronco.size() == 2 and d.tronco.all(func(x): return not x.visible)); p._cam(0, true)
		if c.capota == null: t.ok(q.id + ": por fora nao se desenha", not d.is_visible_in_tree())
	p.gar.atual = "s2000"; p.atualizar_carro(); var s: Carro = p.carro; s.capota.por(false); t.ok("S2000 fechado: nao se desenha", not s.condutor.is_visible_in_tree()); s.capota.por(true); for k in 2: await t.get_tree().process_frame
	t.ok("S2000 aberto: ve-se inteiro", s.condutor.is_visible_in_tree() and s.condutor.tronco.all(func(x): return x.visible)); var e := s.condutor; e.set_process(false); var onde := []
	for a in [1.0, -1.0]: for k in 120: e.passo(1 / 60.0, Vector3(a, 0, 0), true); if k == 119: e.posar(); onde.append(e.pos[e._o.cabeca].x)
	t.ok("o corpo cede para fora da curva", onde[0] < onde[1] - .05, "%.2f m de um lado ao outro" % (onde[1] - onde[0]))
func _custo(t) -> void:
	var p = t.principal; p.gar.atual = "s2000"; p.atualizar_carro(); var d: Condutor = p.carro.condutor; var t0 := Time.get_ticks_usec(); for i in 5000: d.passo(.016, Vector3.ZERO, true); d.posar()
	var us := Time.get_ticks_usec() - t0; print("  condutor: %.3f ms por imagem no processador" % (us / 5e6)); t.ok("custa menos de 0,3 ms", us < 1500000)
## com ecra e AQUECE=1: abrir a capota do S2000 com o condutor a vista nao pode obrigar a placa a preparar nada
func _preparado(t) -> void:
	var p = t.principal; p.gar.atual = "s2000"; p.atualizar_carro(); var c: Carro = p.carro; p.hora = 12.0; p.jogar(); p.set_process(false); c.freeze = true; await t._carregado(c.global_position); c.capota.por(false)
	p.cam.global_transform = Transform3D(Basis(), c.global_transform * Vector3(-1.45, 1.40, 0)); p.cam.look_at(c.global_transform * Vector3(-.3, .83, .25)); for i in 8: await t.get_tree().process_frame
	var cc: Node3D = c.condutor; cc.visible = false; c.capota.por(true); for i in 8: await t.get_tree().process_frame
	var a: Array = t._prep(); cc.visible = true; for i in 8: await t.get_tree().process_frame
	var b: Array = t._prep(); print("  preparacoes antes e depois: ", a, " ", b); t.ok("o condutor ve-se", cc.is_visible_in_tree()); t.ok("nada por preparar quando o condutor aparece", a.slice(0, 4) == b.slice(0, 4))      # a quinta conta, a afinacao, faz-se em segundo plano e nao para a imagem
func _imagens(t, op) -> void:
	var p = t.principal; p.hud.visible = false; p.painel.visible = false; p.jogando = false; p.hora = 15; var filme: bool = op[0] == "filme"; var W := t.get_viewport() as Viewport; DirAccess.make_dir_absolute("/tmp/filme")
	for id in (op.slice(1, 2) if filme else op.slice(1)):
		p.gar.atual = id; p.atualizar_carro(); var c: Carro = p.carro; c.repor(Vector3(-1500, p.mundo.altura(-1500, 300), 300), 0); p._repor_estrada(); p.mundo.actualizar(c.global_position, true)
		while p.mundo.pedidos.size(): await t.get_tree().process_frame; p.mundo.actualizar(c.global_position, true)
		c.alvo_trav = .4; if c.capota: c.capota.por(true)
		await t.passos(90); p.set_process(false); c.freeze = true; c.set_physics_process(false); var d := c.condutor; d.set_process(false); if OS.has_environment("SEM_CONDUTOR"): d.visible = false
		# vista: [camara, posicao relativa ao carro, alvo]
		var V := [[0, Vector3(-1.45, 1.40, .0), Vector3(-.3, .83, .25)], [0, Vector3(-1.5, 1.45, -1.3), Vector3(-.3, .9, .3)], [2, null, null], [0, null, null], [0, Vector3(-2.3, 1.75, 1.9), Vector3(-.3, .85, .2)]]
		var ver := func(v: Array):
			p._cam(v[0], true); for m in d.tronco: m.visible = v[0] != 2
			p.cam.passo(.016); if v[1] != null: p.cam.global_transform = Transform3D(Basis(), c.global_transform * v[1]); p.cam.look_at(c.global_transform * v[2]); p.cam.fov = 50; p.cam.near = .05
			p._ceu()
		if filme:      # a direito, meter duas mudancas, curva a esquerda, curva apertada a direita, travar
			var f := 0; var ate := float(op[3]) if op.size() > 3 else 7.0; var viu := 0; var gx := 0.0
			while f < ate * 60:
				var s := f / 60.0; var alvo := (.05 * sin(s * 5) if s < 2.2 else -.32 if s < 3.6 else .95 if s < 5.2 else 0.0); c.direc = move_toward(c.direc, alvo, 2.2 / 60); c.mudanca = 1 if s < .4 else 2 if s < 1.3 else 3; c.trav = float(s > 6.0) * .7; c.acel = float(s < 2.2); c.vel = 9; gx = lerpf(gx, clampf(c.direc * 1.6, -1, 1), .1); c._process(0)
				d.passo(1 / 60.0, Vector3(gx, sin(s * 17) * .12, -.4 if s < 2.2 else .9 if s > 6.0 else 0.0), true)
				if f % 4 == 0: d.posar(); ver.call(V[int(op[2])]); RenderingServer.render_loop_enabled = true; await t.get_tree().process_frame; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; W.get_texture().get_image().save_jpg("/tmp/filme/%s_%03d.jpg" % [op[2], viu], .9); viu += 1
				f += 1
			return
		var i := 0
		for q in [[2, 0.0], [2, .28], [0, -.25], [1, .25], [4, 0.0], [3, .2]] if c.capota else [[2, 0.0], [2, .28]]:
			c.direc = 0; for k in 60: d.passo(1 / 60.0, Vector3.ZERO, true)
			for k in 60: c.direc = move_toward(c.direc, q[1], .02); d.passo(1 / 60.0, Vector3(signf(q[1]) * .8, 0, 0), true)
			c._process(0); d.posar(); ver.call(V[q[0]]); RenderingServer.render_loop_enabled = true; for k in 4: await t.get_tree().process_frame
			await RenderingServer.frame_post_draw; print("  %s %d: %d triangulos, %d chamadas" % [id, i, Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)]); RenderingServer.render_loop_enabled = false; W.get_texture().get_image().save_jpg("/tmp/cond_%s_%d.jpg" % [id, i], .9); i += 1
		p.set_process(true); c.freeze = false
