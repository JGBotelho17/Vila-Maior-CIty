extends RefCounted
## Travao de estacionamento. --teste=parque   Numa rua inclinada: sem ele o carro desce, com ele nao se mexe; depois a tecla Z, o A do comando, arrancar e gravar.
var t; var p; var c: Carro; var onde := Vector3.ZERO; var rumo := 0.0
func correr(teste, _op) -> void:
	t = teste; p = t.principal; p.jogar(); p.transito.ligar(false); var auto0: bool = p.d.auto; _ladeira(true); await _parados(); _ladeira(false); await _parados()
	p.gar.atual = "golf"; p.atualizar_carro(); c = p.carro; await _teclas(); p.d.auto = auto0; p.guardar_def()
func _parados() -> void:
	for id in ["canidio", "supra", "golf", "ktm"]:
		if not Garagem.CARROS.any(func(f): return f.id == id): print("  sem ", id); continue
		p.gar.atual = id; p.atualizar_carro(); c = p.carro; await _por(0); c.auto = false
		for sentido in [0.0, PI]:
			for motor in [true, false]:
				await _por(sentido); c.auto = false; c.motor_ligado = motor; c.mudar(0 if motor else 1); c.alvo_trav = 1; await t.passos(120); c.parque = true; c.alvo_trav = 0; await t.passos(60); var q := c.global_position; await t.passos(120 * 20)
				t.ok("%s %s, motor %s: 20 s numa ladeira sem se mexer" % [id, "a subir" if sentido == 0 else "a descer", "ligado" if motor else "desligado"], c.global_position.distance_to(q) < .06, snappedf(c.global_position.distance_to(q), .001))
		await _por(0); c.auto = false; c.mudar(0); var q := c.global_position; await t.passos(120 * 4); print("  %s sem travao desceu %.1f m em 4 s" % [id, c.global_position.distance_to(q)])
func _ladeira(caminhos: bool) -> void:
	var melhor := 0.0; var m: Mundo = p.mundo
	for e in m.estradas:
		if e.c in ["footway", "steps", "path"] or e.w < (2.5 if caminhos else 4.5) or not caminhos and e.c in ["track", "service"]: continue
		for i in e.p.size() - 1:
			var a := Vector3(e.p[i][0], e.p[i][1], e.p[i][2]); var b := Vector3(e.p[i + 1][0], e.p[i + 1][1], e.p[i + 1][2]); var l := Vector2(b.x - a.x, b.z - a.z).length()
			if l < 8: continue
			var k := absf(b.y - a.y) / l
			if k > melhor and k < .35: melhor = k; onde = (a + b) / 2; var d := b - a if b.y > a.y else a - b; rumo = atan2(-d.x, -d.z)
	print("  ladeira de %.0f %% em %s" % [melhor * 100, onde])
func _por(mais: float) -> void: await t._carregado(onde); c.repor(onde + Vector3(0, .3, 0), rumo + mais); c.alvo_acel = 0; c.alvo_trav = 0; c.motor_ligado = true
func _tecla(k: int, v: bool) -> void: var x := InputEventKey.new(); x.physical_keycode = k; x.keycode = k; x.pressed = v; Input.parse_input_event(x); Input.flush_buffered_events()
func _botao(b: int, v: bool) -> void: var x := InputEventJoypadButton.new(); x.button_index = b; x.pressed = v; Input.parse_input_event(x); Input.flush_buffered_events()
func _toque(k: int) -> void: _tecla(k, true); await t.passos(6); _tecla(k, false); await t.passos(6)
func _teclas() -> void:
	await _por(0); c.auto = false; p.d.auto = false; c.alvo_trav = 1; await t.passos(200); t.manda = false; await _toque(KEY_Z); t.ok("Z puxa", c.parque and "puxado" in p.aviso.text, p.aviso.text); var q := c.global_position; await t.passos(600); t.ok("com a caixa manual fica parado", c.global_position.distance_to(q) < .06, c.global_position.distance_to(q))
	t.ok("fica gravado", p.estado().parque == true); await _toque(KEY_Z); t.ok("Z outra vez solta", not c.parque)
	c.repor(onde + Vector3(0, .3, 0), rumo); _tecla(KEY_S, true); await t.passos(120); _tecla(KEY_S, false)
	_botao(JOY_BUTTON_A, true); await t.passos(30); t.ok("um toque no A nao puxa", not c.parque); await t.passos(70); t.ok("A seguro com o carro parado puxa", c.parque); _botao(JOY_BUTTON_A, false); await t.passos(10); t.ok("largar o A nao solta", c.parque)
	_botao(JOY_BUTTON_A, true); await t.passos(6); t.ok("outro toque no A solta", not c.parque); await t.passos(150); t.ok("e nao volta a puxar enquanto o segurares", not c.parque); _botao(JOY_BUTTON_A, false); await t.passos(6)
	_tecla(KEY_S, true); await t.passos(120); await _toque(KEY_Z); _tecla(KEY_S, false); t.ok("com a caixa manual, travar nao solta", c.parque); c.mudar(1); _tecla(KEY_W, true); await t.passos(360); _tecla(KEY_W, false); t.ok("acelerar solta e o carro arranca", not c.parque and c.vel > 2, c.vel)
	await _toque(KEY_Z); t.ok("em andamento nao puxa", not c.parque); c.repor(onde + Vector3(0, .3, 0), rumo); t.manda = true
