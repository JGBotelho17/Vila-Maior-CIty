extends RefCounted
## Teste do radio do carro, em tempo real: godot --headless --path jogo -- --teste=radio   (sem --fixed-fps)
## Nao usa a internet: faz de emissora um servidor pequeno aqui dentro, que envia radio_teste.bin (5 s de apitos feitos para o teste, em MP3) com o nome da musica pelo meio.
## radio foto (com ecra) guarda /tmp/radio.jpg com o quadro no ecra de conducao
## radio real ["Nome"] experimenta a serio as emissoras do user://radios.txt, 6 s cada uma
var T; var p; var r: Radio; var serv := TCPServer.new(); var fio := Thread.new(); var fim := false; var corta := false; var ligacoes := 0; const PORTA := 18765
func correr(teste, op: PackedStringArray) -> void:
	T = teste; p = T.principal; Engine.max_fps = 60; r = p.get_node("Radio"); p.jogando = true; p.no_inicio = false; p.set_process(true)
	if op.size() and op[0] == "real": await _real(" ".join(op.slice(1))); return
	if op.size() and op[0] == "foto": await _foto(); return
	T.ok("o radio comeca desligado", not r.ligado and r.fluxo == null and r.estado == "")
	T.ok("o jogo nao traz emissoras", Radio.EMISSORAS.is_empty() and r.lista.is_empty(), r.lista); _tecla("radio"); T.ok("sem emissoras nao liga nem rebenta", not r.ligado)
	var l := Radio.ler_lista("# nota\nUm = http://a.pt/x?y=1\n\nsem endereco\nMau = ftp://b\n Dois= https://c.pt \n"); T.ok("lista do jogador", l.size() == 2 and l[0].url == "http://a.pt/x?y=1" and l[1].n == "Dois", l)
	_nivel()
	serv.listen(PORTA, "127.0.0.1"); fio.start(_servir); var b := "http://127.0.0.1:%d/" % PORTA
	r.lista = [{n = "Um", url = b + "um"}, {n = "Dois", url = b + "salto"}, {n = "Lista", url = b + "lista.m3u"}, {n = "Blocos", url = b + "blocos"}, {n = "AAC", url = b + "aac"}, {n = "Nada", url = b + "nada"}]
	_tecla("radio"); T.ok("a tecla O liga", r.ligado and r.estado == "A sintonizar…"); T.ok("comeca a tocar", await _ate(func(): return r.saida != null, 6)); await _espera(3)
	T.ok("ouve-se no canal do radio", _pico() > -40, "%.1f dB" % _pico()); T.ok("nome da musica com acentos", r.titulo == "Canção de teste", r.titulo); T.ok("toca sem falhas", r.saida.get_skips() == 0 and r.tocados > 44100 * 2, "%d falhas, %d amostras" % [r.saida.get_skips(), r.tocados])
	T.ok("mostra o nome no ecra", r.quadro.t > 0 or r.quadro.visible == false)
	p.cam.modo = 2; await _espera(1.2); var dentro := AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Radio")); p.cam.modo = 0; await _espera(1.2); T.ok("de fora do carro ouve-se um pouco mais baixo", absf(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Radio")) - dentro + .9) < .6, dentro)
	await _peso(); await _motor()
	var v := r.vol; _tecla("radio_menos"); T.ok("volume", r.vol < v, r.vol); _tecla("radio_mais")
	_tecla("radio_seg"); T.ok("J muda de emissora", r.qual == 1); T.ok("segue um reencaminhamento", await _ate(func(): return r.saida != null, 6))
	_tecla("radio_seg"); T.ok("abre uma lista .m3u", await _ate(func(): return r.saida != null, 6))
	_tecla("radio_seg"); T.ok("emissao enviada em blocos", await _ate(func(): return r.saida != null, 6), r.estado)
	_tecla("radio_seg"); await _ate(func(): return r.tentativas > 0, 6); T.ok("AAC: avisa em vez de fazer barulho", r.estado == "Formato que o jogo não toca" and r.saida == null, r.estado)
	_tecla("radio_seg"); await _ate(func(): return r.tentativas > 0, 6); T.ok("emissora em baixo: avisa", r.estado.contains("404"), r.estado)
	_tecla("radio_seg"); T.ok("da a volta a lista", r.qual == 0); await _ate(func(): return r.saida != null, 6); _tecla("radio_ant"); T.ok("U anda para tras", r.qual == 5); _tecla("radio_seg")
	await _ate(func(): return r.saida != null, 6); var n0 := ligacoes; corta = true; await _ate(func(): return r.tentativas > 0, 14); corta = false; T.ok("se a emissao cair volta a tentar sozinho", await _ate(func(): return r.saida != null and ligacoes > n0, 12), r.estado)
	for i in 12: _tecla("radio_seg"); await p.get_tree().process_frame
	T.ok("mudar depressa nao deixa ligacoes abertas", await _ate(func(): return r.velhos.is_empty(), 5), r.velhos.size())
	var ant: Carro = p.carro; r.ligar(false); r.ligar(true); p.carro_atual = ""; p.atualizar_carro(); await _espera(.5); T.ok("trocar de carro nao faz outro radio", p.carro != ant and p.find_children("Radio*", "", false, false).size() == 1 and r.ligado)
	p.gar.meus["ktm"] = p.gar._novo(); p.gar.atual = "ktm"; p.atualizar_carro(); await _espera(.3); T.ok("na moto cala-se", not r.ligado and r.saida == null); _tecla("radio"); T.ok("a moto nao tem radio", not r.ligado)
	fim = true; fio.wait_to_finish(); serv.stop()
func _real(so: String) -> void:
	r.lista = Radio.ler_lista(FileAccess.get_file_as_string(Radio.LISTA))
	for i in r.lista.size():
		if so != "" and r.lista[i].n != so: continue
		r.qual = i; r.ligar(false); r.ligar(true); var foi := await _ate(func(): return r.saida != null, 12); await _espera(6 if foi else 0)
		T.ok(r.lista[i].n, foi and _pico() > -60 and r.saida != null and r.saida.get_skips() == 0, "%s | %.1f dB | %d Hz | %s" % [r.estado, _pico(), r.fluxo.hz if r.fluxo else 0, r.titulo])
	r.ligar(false)
func _foto() -> void:
	p.jogar(); r.ligado = true; r.fluxo = Radio.Fluxo.new(); r.set_process(false); r.estado = "No ar"; r.titulo = "Banda de teste - Uma canção com um nome bastante comprido"; r.quadro.mostrar(); p._cam(0, true); p.carro.luz = 0
	await _espera(2); r.quadro.t = 60; r.quadro.queue_redraw(); RenderingServer.render_loop_enabled = true; for i in 4: await p.get_tree().process_frame
	await RenderingServer.frame_post_draw; p.get_viewport().get_texture().get_image().save_jpg("/tmp/radio.jpg", .92); r.fluxo = null; r.ligado = false; print("  OK    foto")
## as emissoras chegam com volumes muito diferentes: a mesma onda, baixa e alta, tem de sair quase igual
func _nivel() -> void:
	var sai := []
	for a in [.08, .2, .7]:
		var f := Radio.Fluxo.new(); var x := PackedVector2Array()
		for k in 12:
			x = PackedVector2Array(); x.resize(34560)
			for i in x.size(): x[i] = Vector2.ONE * a * sin(i * .05)
			x = f._nivelar(x)
		var m := 0.0
		for v in x: m = maxf(m, v.x)
		sai.append(snappedf(linear_to_db(m), .1))
	T.ok("emissoras baixas e altas ficam parecidas", absf(sai[2] - sai[0]) < 1 and absf(sai[2] - sai[1]) < 1, "%s dB" % [sai])
func _peso() -> void:
	var us := 0; var pior := 0
	for k in 300: await p.get_tree().process_frame; var t0 := Time.get_ticks_usec(); r._process(.016); var t := Time.get_ticks_usec() - t0; us += t; pior = maxi(pior, t)
	T.ok("custo por fotograma abaixo de 0,3 ms", us / 300 < 300, "media %.3f ms, pior %.3f ms" % [us / 300000.0, pior / 1000.0])
func _motor() -> void:
	var c: Carro = p.carro; T.manda = true; c.freeze = false; c.alvo_trav = 1; c.alvo_acel = 1; await _espera(1.5); var ns := ["Radio", "Carro"]; var cs := []
	for n in ns: var q := AudioEffectCapture.new(); q.buffer_length = 3; AudioServer.add_bus_effect(AudioServer.get_bus_index(n), q); cs.append(q)
	await _espera(2); var rpm: float = c.rpm; var db := []
	for j in 2:
		var x: PackedVector2Array = cs[j].get_buffer(cs[j].get_frames_available()); var i := AudioServer.get_bus_index(ns[j]); var e := 0.0
		for v in x: e += v.length_squared() / 2
		db.append(snappedf(10 * log(maxf(e / maxi(x.size(), 1), 1e-9)) / log(10) + AudioServer.get_bus_volume_db(i), .1)); AudioServer.remove_bus_effect(i, AudioServer.get_bus_effect_count(i) - 1)
	c.alvo_acel = 0; T.ok("o radio ouve-se com o motor a puxar", db[0] > db[1] - 2, "radio %.1f dB, motor %.1f dB a %d rpm" % [db[0], db[1], rpm])
func _tecla(a: String) -> void: var e := InputEventAction.new(); e.action = a; e.pressed = true; r._unhandled_input(e)
func _pico() -> float: return AudioServer.get_bus_peak_volume_left_db(AudioServer.get_bus_index("Radio"), 0)
func _espera(t: float) -> void: await p.get_tree().create_timer(t).timeout
func _ate(f: Callable, t: float) -> bool:
	var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < t * 1000:
		if f.call(): return true
		await p.get_tree().process_frame
	return false
## a emissora de brincar: um cliente de cada lista, todos no mesmo fio
func _servir() -> void:
	var mp3 := FileAccess.get_file_as_bytes("res://testes/radio_teste.bin"); var cl := []; var b := "http://127.0.0.1:%d/um" % PORTA; var txt := "StreamTitle='Canção de teste';".to_utf8_buffer(); txt.resize(48)
	while not fim:
		if serv.is_connection_available(): cl.append({s = serv.take_connection(), q = "", i = 0, t = 0}); ligacoes += 1
		for c in cl.duplicate():
			var s: StreamPeerTCP = c.s; s.poll()
			if s.get_status() != StreamPeerTCP.STATUS_CONNECTED: cl.erase(c); continue
			if c.t == 0:
				if s.get_available_bytes(): c.q += s.get_utf8_string(s.get_available_bytes())
				if not c.q.contains("\r\n\r\n"): continue
				var u: String = c.q.get_slice(" ", 1); var x := "HTTP/1.0 200 OK\r\nContent-Type: audio/mpeg\r\nicy-metaint: 4000\r\n\r\n"
				if u == "/salto": x = "HTTP/1.0 302 Found\r\nLocation: /um\r\n\r\n"
				if u == "/lista.m3u": x = "HTTP/1.0 200 OK\r\nContent-Type: audio/x-mpegurl\r\n\r\n#EXTM3U\n" + b + "\n"
				if u == "/blocos": x = "HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\nContent-Type: audio/mpeg\r\n\r\n"; c.blocos = true
				if u == "/aac": x = "HTTP/1.0 200 OK\r\nContent-Type: audio/aacp\r\n\r\n"
				if u == "/nada": x = "HTTP/1.0 404 Not Found\r\n\r\n"
				s.put_data(x.to_utf8_buffer()); c.t = Time.get_ticks_msec() - 3000      # comeca com 3 s de avanco, como as emissoras a serio
				if not u in ["/um", "/blocos"]: OS.delay_msec(30); s.disconnect_from_host(); cl.erase(c)
				continue
			if corta: s.disconnect_from_host(); cl.erase(c); continue
			while c.i * 4000 < (Time.get_ticks_msec() - c.t) * 8:      # 64 kbit/s
				var o := PackedByteArray(); for k in 4000: o.append(mp3[(c.i * 4000 + k) % mp3.size()])
				if c.has("blocos"): o = ("%x\r\n" % o.size()).to_ascii_buffer() + o + "\r\n".to_ascii_buffer()
				elif c.i % 5 == 0: o.append(3); o.append_array(txt)
				else: o.append(0)
				if s.put_data(o) != OK: break
				c.i += 1
		OS.delay_msec(10)
