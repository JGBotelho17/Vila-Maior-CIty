extends RefCounted
## Portagens. --teste=portagens lista|verde|paga|fura|isento|transito   (sem nada: tudo)
var t; var p; var po: Portagens; var tr: Trabalhos; var c: Carro
func correr(teste, op) -> void:
	t = teste; p = t.principal; po = p.portagens; tr = p.trab; c = p.carro; p.jogar(); tr.dinheiro = 5000; p.d.multas = true; p.policia.aplicar(); p.transito.ligar(false)
	for k in (["lista", "verde", "paga", "fura", "isento", "transito"] if op.is_empty() else Array(op)): print("-- ", k); await call(k)
func _nome(v: Portagens.Via) -> String: return "%s, sentido %d, x %.1f" % [Portagens.SITIOS[v.praca][2], int(v.sent), v.x]
func lista() -> void:
	for i in Portagens.SITIOS.size():
		var l: Array = po.vias.filter(func(v): return v.praca == i); t.ok("%s: cinco vias" % Portagens.SITIOS[i][2], l.size() == 5, l.size())
		for s in [1.0, -1.0]: var g := l.filter(func(v): return v.sent == s); t.ok("  Via Verde e pagamento em cada sentido", g.filter(func(v): return v.verde).size() == 1 and g.size() >= 2, g.size())
	for v in po.vias:      # nada dentro da via livre, de ponta a ponta da praca
		await t._carregado(v.linha); var q: Array = p.mundo.estradas[v.est].p; var mau := []
		for a in range(-44, 45, 2):
			if not v.verde and absf(a) < 2: continue
			var s := PhysicsShapeQueryParameters3D.new(); var f := BoxShape3D.new(); f.size = Vector3(2.4, 1.2, 1.6); s.shape = f; s.collision_mask = 2; var pt: Array = Portagens._corte(q, v.linha + v.dir * a)
			if pt.is_empty() or pt[0].distance_to(v.linha + v.dir * a) > 8: continue
			var o: Vector3 = pt[0]; o.y = p.mundo.altura(o.x, o.z) + 1.0; s.transform = Transform3D(Basis.looking_at(pt[1]), o)
			for h in p.get_world_3d().direct_space_state.intersect_shape(s, 2): if h.collider != c and not (not v.verde and absf(a) < 3): mau.append([a, h.collider.get_parent().name])
		t.ok("via livre: " + _nome(v), mau.is_empty(), str(mau.slice(0, 4)))
## conduz pela via; 'para' = travar junto a barreira ate abrir
func _passa(v: Portagens.Via, kmh: float, para: bool, seg := 40.0) -> Dictionary:
	var q: Array = p.mundo.estradas[v.est].p; var rt := PackedVector3Array(); for z in q: rt.append(Vector3(z[0], z[1], z[2]))
	var prc := CarroIA.medir(rt, 5.0, PackedFloat32Array([kmh / 3.6]), 3.0); var meio := 0.0; var m := 1e9
	for i in prc.pts.size(): var d: float = prc.pts[i].distance_to(v.linha); if d < m: m = d; meio = prc.acum[i]
	var s: float = maxf(meio - 70, 2); var i0: int = clampi(prc.acum.bsearch(s), 0, prc.pts.size() - 2); var d0: Vector3 = (prc.pts[i0 + 1] - prc.pts[i0]).normalized()
	await t._carregado(prc.pts[i0]); c.reparar(); c.repor(prc.pts[i0] + Vector3(0, .3, 0), atan2(-d0.x, -d0.z)); await t.passos(60); c.linear_velocity = d0 * kmh / 3.6 * .8
	var g: int = tr.dinheiro; var x := 0.0; var parado := 0.0; var viu := false; var saltos := 0.0
	while x < seg:
		s = t._piloto(c, prc, s, 1.0); var a: float = (c.global_position - v.linha).dot(v.dir)
		if para and v.estado != Portagens.ABERTA and a < 0: var falta := -a - 4.2; if c.vel > sqrt(maxf(2 * 4.5 * falta, 0)): c.alvo_acel = 0; c.alvo_trav = 1.0
		elif not para and a < 6: c.alvo_acel = maxf(c.alvo_acel, .2)
		await t.passos(1); x += 1 / 120.0; saltos = maxf(saltos, absf(c.acel_g.y)); if c.vel < .5: parado += 1 / 120.0
		if "pagar" in po.info: viu = true
		if a > 14: break
	return {passou = (c.global_position - v.linha).dot(v.dir) > 13, custo = g - tr.dinheiro, t = x, parado = parado, dano = c.dano, viu = viu, salto = saltos}
func verde() -> void:
	for v in po.vias:
		if not v.verde: continue
		var r: Dictionary = await _passa(v, 60, false); t.ok("Via Verde sem parar: " + _nome(v), r.passou and r.parado < .1 and r.dano < .01 and r.custo == po.preco(v), str(r))
func paga() -> void:
	for v in po.vias:
		if v.verde: continue
		var r: Dictionary = await _passa(v, 50, true); t.ok("para, paga e passa: " + _nome(v), r.passou and r.parado > 1 and r.parado < 6 and r.dano < .01 and r.custo == po.preco(v) and r.viu, str(r))
		await t.passos(240); t.ok("  a barreira volta a fechar", v.estado == Portagens.FECHADA and v.abre < .05, [v.estado, v.abre])
func fura() -> void:
	var v: Portagens.Via = po.vias.filter(func(x): return not x.verde)[0]; var r: Dictionary = await _passa(v, 70, false)
	t.ok("quem nao para parte a barreira e leva multa", r.passou and v.estado == Portagens.PARTIDA and r.custo == Portagens.MULTA and r.dano > .01 and r.dano < .2, str(r)); await t.passos(int(Portagens.T_PARTIDA * 120) + 60); t.ok("  a barreira e reposta", v.estado == Portagens.FECHADA, v.estado)
	r = await _passa(v, 8, false, 25.0); t.ok("devagar, a barreira segura o carro ate pagar", r.custo <= po.preco(v), str(r))
	tr.dinheiro = 0; r = await _passa(v, 50, true); t.ok("sem dinheiro tambem abre", r.passou and tr.dinheiro == 0, str(r)); tr.dinheiro = 5000
func isento() -> void:
	var v: Portagens.Via = po.vias.filter(func(x): return not x.verde)[-1]; tr.prova.fase = "corrida"; var g: int = tr.dinheiro; await t._carregado(v.linha); c.repor(v.linha - v.dir * 60 + Vector3(0, .4, 0), atan2(-v.dir.x, -v.dir.z)); await t.passos(10); tr.prova.fase = "corrida"
	for k in 200: po.passo(1 / 120.0)
	t.ok("em prova as barreiras ficam abertas", v.abre > .95 and tr.dinheiro == g, v.abre); tr.prova.fase = ""
func transito() -> void:
	var tt: Transito = p.transito; tt.ligado = true; tt.maximo = 1; tt.carros.clear(); tt.carros.append(tt._novo_carro()); var civ: Transito.Civil = tt.carros[0]
	for v in po.vias:
		var q: Array = p.mundo.estradas[v.est].p; var rt := PackedVector3Array(); for z in q: rt.append(Vector3(z[0], z[1], z[2]))
		var vm := PackedFloat32Array(); vm.resize(rt.size()); vm.fill(15.0); c.alvo_trav = 1; c.repor(v.linha + v.lado * 30 * (1.0 if v.lado.dot((v.linha - po.centros[v.praca])) > 0 else -1.0) + Vector3(0, 2, 0), 0); await t._carregado(v.linha)
		civ.seguir(CarroIA.medir(rt, 2.6, vm, 2.2)); civ.no_ = int(p.mundo.estradas[v.est].b); civ.pc = int(p.mundo.estradas[v.est].a); civ.s = 2; civ.v = 10; civ.solto = 0; civ.passa = 0; civ.pressa = 1.0; civ.freeze = false; civ.colocar(); civ.visible = true; civ.set_physics_process(true)
		var x := 0.0; var par := 0.0; var pior := 9.0
		while x < 70:
			c.alvo_trav = 1; tt.t_nasce = 9; await t.passos(1); x += 1 / 120.0; var a: float = (civ.global_position - v.linha).dot(v.dir); if civ.v < .3: par += 1 / 120.0
			if not v.verde and absf(a) < 2.2: pior = minf(pior, v.abre)
			if a > 12: break
		t.ok("transito passa: " + _nome(v) + (" (Via Verde)" if v.verde else ""), (civ.global_position - v.linha).dot(v.dir) > 11 and (par < .5 if v.verde else par > 1.5 and pior > .7), "%.0f s, parado %.1f s, braco %.2f" % [x, par, pior])
