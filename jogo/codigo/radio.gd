class_name Radio extends Node
## Radio do carro: ouve emissoras pela internet, em direto, sem gravar nada. O liga e desliga, J e U mudam de emissora, Page Up e Page Down mexem no volume.
## E criado por som.gd, uma vez so, e nao precisa de ligacoes noutros ficheiros. Para o retirar do jogo: apagar este ficheiro e o teste, e a linha dele em Som.preparar().
## O jogo so guarda o nome e o endereco de cada emissora; o que cada uma permite esta em docs/LICENCAS.md. O jogador pode juntar as que quiser no ficheiro user://radios.txt.
## So toca MP3, que e o que o Godot sabe ler; AAC e HLS nao.
const EMISSORAS := [
	{n = "Rádio Clube da Feira", url = "https://centova.radio.com.pt/proxy/544?mp=/stream"},
	{n = "Rádio Sintonia Feirense", url = "https://radios2.justweb.pt/8084/stream"},
	{n = "Rádio Nova Era", url = "https://centova.radio.com.pt/proxy/478?mp=/stream"},
	{n = "Rádio Nova", url = "https://centova.radio.com.pt/proxy/528?mp=/stream"},
	{n = "Orbital", url = "https://centova.radio.com.pt/proxy/401?mp=/stream"},
	{n = "Rádio Amália", url = "https://centova.radio.com.pt/proxy/496?mp=/stream"},
	{n = "Marginal", url = "https://centova.radio.com.pt/proxy/499?mp=/stream"},
	{n = "Rádio Voz da Ria", url = "https://centova.radio.com.pt/proxy/541?mp=/stream"},
	{n = "RUC, Universidade de Coimbra", url = "https://stream.ruc.pt/high"},
	{n = "RUM, Universitária do Minho", url = "https://centova.radio.com.pt/proxy/558?mp=/stream"},
	{n = "RUA FM, Algarve", url = "https://centova.radio.com.pt/proxy/037?mp=/stream"},
	{n = "Futura, Rádio de Autor", url = "https://s4.radio.co/s7e7b6c165/listen"},
	{n = "Radio Metal On", url = "https://radiometalon.com/listen/radio_metal_on_the_heavy/radio.mp3"}]
const SEM_NOME := ["unknown - unknown", "unknown", "-", "realname"]      # o que algumas emissoras mandam em vez do nome da musica
const LISTA := "user://radios.txt"; const DEF := "user://radio.cfg"
const AJUDA := "# Emissoras do rádio do carro. Uma por linha: Nome = endereço\n# O endereço é o da emissão em direto e tem de ser em MP3.\n# Exemplo (tira o # do início para a usares):\n# A minha rádio = https://exemplo.pt/radio.mp3\n"
const TECLAS := {radio = KEY_O, radio_seg = KEY_J, radio_ant = KEY_U, radio_mais = KEY_PAGEUP, radio_menos = KEY_PAGEDOWN}
const BAIXA := 5.0      # dB que o motor e a rua descem com o radio a tocar no maximo, para se ouvir a musica a conduzir
const ANTES := 1.5      # segundos guardados antes de comecar a tocar
var p; var lista: Array = []; var qual := 0; var ligado := false; var vol := .8
var fluxo: Fluxo; var velhos: Array = []; var leitor: AudioStreamPlayer; var saida: AudioStreamGeneratorPlayback; var resto := PackedVector2Array(); var _pos := 0
var estado := ""; var titulo := ""; var tentativas := 0; var _espera := 0.0; var _seco := 0.0; var _db := -80.0; var _corte := 20000.0; var _desce := 0.0; var _outros: Array = []; var quadro: Quadro; var tocados := 0

func preparar(principal) -> void:
	p = principal; var i := AudioServer.get_bus_index("Radio")
	if i < 0: i = AudioServer.bus_count; AudioServer.add_bus(i); AudioServer.set_bus_name(i, "Radio"); AudioServer.set_bus_send(i, "Master"); var f := AudioEffectLowPassFilter.new(); f.cutoff_hz = 20000; f.resonance = .5; AudioServer.add_bus_effect(i, f); var l := AudioEffectHardLimiter.new(); l.ceiling_db = -1.0; AudioServer.add_bus_effect(i, l)
	Som.canais()
	for n in ["Carro", "Rua"]: var q := AudioEffectAmplify.new(); AudioServer.add_bus_effect(AudioServer.get_bus_index(n), q); _outros.append(q)
	AudioServer.set_bus_volume_db(i, -80); leitor = AudioStreamPlayer.new(); leitor.bus = "Radio"; add_child(leitor)
	for k in TECLAS: if not InputMap.has_action(k): InputMap.add_action(k); var e := InputEventKey.new(); e.physical_keycode = TECLAS[k]; InputMap.action_add_event(k, e)
	lista = EMISSORAS.duplicate(true)
	if not p.teste: _ler()
	quadro = Quadro.new(); quadro.r = self; p.hud.add_child(quadro)
func _ler() -> void:
	if FileAccess.file_exists(LISTA): lista.append_array(ler_lista(FileAccess.get_file_as_string(LISTA)))
	else: var f := FileAccess.open(LISTA, FileAccess.WRITE); if f: f.store_string(AJUDA)
	var cf := ConfigFile.new(); if cf.load(DEF) != OK: return
	vol = clampf(float(cf.get_value("r", "vol", vol)), 0, 1); var n := String(cf.get_value("r", "nome", ""))
	for i in lista.size(): if lista[i].n == n: qual = i
func _guardar() -> void:
	if p.teste: return
	var cf := ConfigFile.new(); cf.set_value("r", "vol", vol); cf.set_value("r", "nome", lista[qual].n if lista.size() else ""); cf.save(DEF)
static func ler_lista(t: String) -> Array:
	var l := []
	for s in t.split("\n"):
		s = s.strip_edges().trim_prefix("\ufeff"); var i := s.find("="); if s.begins_with("#") or i < 1: continue
		var u := s.substr(i + 1).strip_edges(); if u.begins_with("http://") or u.begins_with("https://"): l.append({n = s.left(i).strip_edges(), url = u})
	return l

# ------------------------------------------------------------------ comandos
func _unhandled_input(e: InputEvent) -> void:
	if p == null or not p.jogando or p.carrega.visible or e.is_echo(): return
	if e.is_action_pressed("radio"): ligar(not ligado)
	if e.is_action_pressed("radio_seg"): mudar(1)
	if e.is_action_pressed("radio_ant"): mudar(-1)
	if e.is_action_pressed("radio_mais"): volume(.1)
	if e.is_action_pressed("radio_menos"): volume(-.1)
func ha_radio() -> bool: return p.carro != null and String(p.carro.d.get("som", "")) != "ktm"
func ligar(v: bool) -> void:
	if v and not ha_radio(): p.dizer("A moto não tem rádio"); return
	if v and lista.is_empty(): p.dizer("Ainda não há emissoras no rádio"); return
	ligado = v; tentativas = 0; _parar(); quadro.mostrar()
	if v: _sintonizar()
	else: estado = "Desligado"
func mudar(n: int) -> void:
	if not ligado: ligar(true); return
	qual = posmod(qual + n, lista.size()); tentativas = 0; _parar(); _sintonizar(); _guardar(); quadro.mostrar()
func volume(x: float) -> void:
	if not ligado: return
	vol = clampf(snappedf(vol + x, .1), 0, 1); _guardar(); quadro.mostrar()
func _sintonizar() -> void: estado = "A sintonizar…"; titulo = ""; _seco = 0; fluxo = Fluxo.new(); fluxo.abrir(lista[qual].url)
func _parar() -> void:
	leitor.stop(); leitor.stream = null; saida = null; resto = PackedVector2Array(); _pos = 0; titulo = ""; _espera = 0
	if fluxo: fluxo.fim = true; velhos.append(fluxo); fluxo = null
func _exit_tree() -> void:
	_parar(); for f in velhos: f.fio.wait_to_finish()
	velhos.clear()

# ------------------------------------------------------------------ ciclo
var _junta := 0.0
func _process(_dt: float) -> void:
	if p == null: return
	var dt: float = p.dt_real
	for f in velhos.duplicate(): if not f.fio.is_alive(): f.fio.wait_to_finish(); velhos.erase(f)
	if ligado and (p.no_inicio or not ha_radio()): ligar(false)      # no menu inicial e na moto nao ha radio
	_junta += dt; if _junta > .03: _mistura(_junta); _junta = 0
	if not ligado: return
	if fluxo == null:
		_espera -= dt; if _espera <= 0: _sintonizar()
		return
	if saida == null:
		if fluxo.segundos() >= ANTES: var g := AudioStreamGenerator.new(); g.mix_rate = fluxo.hz; g.buffer_length = 1.0; leitor.stream = g; leitor.play(); saida = leitor.get_stream_playback(); estado = "No ar"; tentativas = 0; quadro.mostrar(); print("Radio: ", lista[qual].n, ": no ar, ", fluxo.hz, " Hz")
		elif not fluxo.fio.is_alive(): _falhou(fluxo.erro); return
	if saida == null: return
	var livre := saida.get_frames_available()
	while livre > 0:
		if _pos >= resto.size(): resto = fluxo.tirar(); _pos = 0
		if resto.is_empty(): break
		var n := mini(livre, resto.size() - _pos); saida.push_buffer(resto.slice(_pos, _pos + n)); _pos += n; livre -= n; tocados += n
	if fluxo.titulo() != titulo: titulo = fluxo.titulo(); quadro.mostrar()
	_seco = _seco + dt if resto.is_empty() else 0.0
	if _seco > 1.0 and not fluxo.fio.is_alive() or _seco > 12: _falhou(fluxo.erro)
## volta a tentar sozinho, cada vez com mais espaco; ao fim de cinco desiste ate se mexer no radio
func _falhou(q: String) -> void:
	print("Radio: ", lista[qual].n, ": ", q); _parar(); tentativas += 1; estado = q if q != "" else "Sem sinal"; _espera = 2.0 * pow(2, tentativas) if tentativas < 5 else INF; quadro.mostrar()
## dentro do carro ouve-se limpo; de fora um pouco mais baixo e abafado. Em pausa baixa, como os outros sons
func _mistura(dt: float) -> void:
	var dentro: bool = p.cam.modo == 2; var a := vol * (1.0 if dentro else .9) * (1.0 if p.jogando else .3); var k := 1 - exp(-dt / .2)
	var db := lerpf(_db, linear_to_db(maxf(a, .0001)) if saida else -80.0, k); var ct := lerpf(_corte, 20000.0 if dentro else 11000.0, k)
	var ds := lerpf(_desce, BAIXA * vol if saida and p.jogando else 0.0, k)
	if absf(db - _db) < .02 and absf(ct - _corte) < 5 and absf(ds - _desce) < .02: return
	_db = db; _corte = ct; _desce = ds; var i := AudioServer.get_bus_index("Radio"); AudioServer.lock(); AudioServer.set_bus_volume_db(i, db); (AudioServer.get_bus_effect(i, 0) as AudioEffectFilter).cutoff_hz = ct
	for q in _outros: q.volume_db = -ds
	AudioServer.unlock()

# ------------------------------------------------------------------ emissao
## Le a emissao e descodifica-a num fio a parte. So faz contas: quem toca e o fio principal.
class Fluxo extends RefCounted:
	const BR1 := [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320]; const BR2 := [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]
	const ANTERIORES := 12      # um bocado de MP3 precisa dos anteriores para soar bem: descodificam-se outra vez e deitam-se fora
	const NIVEL := -10.0      # dB: umas emissoras mandam o som muito mais baixo do que outras; aqui ficam todas perto deste nivel
	const NOVOS := 30; const CHEIO := 8.0
	var fio := Thread.new(); var fim := false; var erro := ""; var hz := 0; var _tr := Mutex.new(); var _pcm: Array = []; var _n := 0; var _tit := ""
	var _b := PackedByteArray(); var _q: Array = []; var _novos := 0; var _am := 0; var _lixo := 0; var _ganho := NAN
	func abrir(url: String) -> void: fio.start(_correr.bind(url))
	func segundos() -> float: _tr.lock(); var s := float(_n) / hz if hz else 0.0; _tr.unlock(); return s
	func titulo() -> String: _tr.lock(); var s := _tit; _tr.unlock(); return s
	func tirar() -> PackedVector2Array:
		_tr.lock(); var x: PackedVector2Array = _pcm.pop_front() if _pcm.size() else PackedVector2Array(); _n -= x.size(); _tr.unlock(); return x
	func _correr(url: String) -> void:
		for salto in 6:
			var s := _ouvir(url)
			if s == "" or fim: return
			url = s
		erro = "Endereço sem emissão"
	## devolve outro endereco se for preciso ir a outro lado (reencaminhamento ou lista .m3u/.pls)
	func _ouvir(url: String) -> String:
		var tls := url.begins_with("https://"); var r := url.get_slice("://", 1); var i := r.find("/"); var srv := r if i < 0 else r.left(i); var cam := "/" if i < 0 else r.substr(i); var porta := 443 if tls else 80
		var j := srv.rfind(":"); if j > 0: porta = int(srv.substr(j + 1)); srv = srv.left(j)
		var h := Ligacao.new(); h.dono = self; var q := h.pedir(srv, porta, tls, "GET %s HTTP/1.0\r\nHost: %s\r\nUser-Agent: RealWorldDrive\r\nAccept: audio/mpeg, */*;q=0.5\r\nIcy-MetaData: 1\r\nConnection: close\r\n\r\n" % [cam, r if i < 0 else r.left(i)])
		if q != "": erro = q; return ""
		var c := h.cab; var cod := h.codigo; var tipo := String(c.get("content-type", "")).to_lower()
		if cod in [301, 302, 303, 307, 308] and c.has("location"): var u := String(c.location); return u if u.begins_with("http") else url.get_slice("://", 0) + "://" + r.left(i if i >= 0 else r.length()) + u
		if cod != 200: erro = "A emissora recusou (%d)" % cod; return ""
		if "mpegurl" in tipo or "scpls" in tipo: return _lista(h)
		if "aac" in tipo or "ogg" in tipo or "html" in tipo or "mp4" in tipo: erro = "Formato que o jogo não toca"; return ""
		_corpo(h, int(c.get("icy-metaint", "0"))); return ""
	func _lista(h: Ligacao) -> String:
		var b := PackedByteArray(); var t := Time.get_ticks_msec()
		while not fim and h.aberta() and b.size() < 65536 and Time.get_ticks_msec() - t < 5000: b.append_array(h.ler()); OS.delay_msec(5)
		var s := b.get_string_from_utf8(); if "#EXT-X" in s: erro = "Formato que o jogo não toca"; return ""
		for l in s.split("\n"): var u := l.strip_edges(); var k := u.find("http"); if k >= 0 and not u.begins_with("#"): return u.substr(k)
		erro = "Endereço sem emissão"; return ""
	func _corpo(h: Ligacao, cada: int) -> void:
		var falta := cada; var meta := PackedByteArray(); var pede := -1; var ult := Time.get_ticks_msec()      # pede: bytes de texto a espera; -1 = estamos no som
		while not fim and h.aberta():
			if segundos() > CHEIO: OS.delay_msec(50); ult = Time.get_ticks_msec(); continue
			var x := h.ler()
			if x.is_empty():
				if Time.get_ticks_msec() - ult > 15000: break
				OS.delay_msec(10); continue
			ult = Time.get_ticks_msec()
			if cada <= 0: _b.append_array(x)
			else:
				var i := 0
				while i < x.size():
					if pede < 0 and falta > 0: var n := mini(falta, x.size() - i); _b.append_array(x.slice(i, i + n)); i += n; falta -= n
					elif pede < 0:
						pede = x[i] * 16; i += 1; meta.clear()
						if pede == 0: pede = -1; falta = cada
					else:
						var n := mini(pede, x.size() - i); meta.append_array(x.slice(i, i + n)); i += n; pede -= n
						if pede == 0: _titulo(meta); pede = -1; falta = cada
			_quadros(); if erro: return
		if not fim and erro == "": erro = "Sem sinal"
	func _titulo(m: PackedByteArray) -> void:
		while m.size() and m[-1] == 0: m.resize(m.size() - 1)
		var s := m.get_string_from_utf8() if utf8(m) else latin(m); var i := s.find("StreamTitle='"); if i < 0: return
		var f := s.find("';", i); s = s.substr(i + 13, (f if f >= 0 else s.length()) - i - 13).strip_edges().strip_escapes().left(120); if s.to_lower() in SEM_NOME: s = ""
		_tr.lock(); _tit = s; _tr.unlock()
	static func latin(m: PackedByteArray) -> String:
		var s := ""
		for b in m: s += String.chr(b)
		return s
	static func utf8(m: PackedByteArray) -> bool:
		var k := 0
		for b in m:
			if k > 0:
				if b & 0xC0 != 0x80: return false
				k -= 1
			elif b >= 0xF0: k = 3
			elif b >= 0xE0: k = 2
			elif b >= 0xC0: k = 1
			elif b >= 0x80: return false
		return k == 0
	## [tamanho em bytes, hz, amostras] de um quadro de MP3, ou vazio
	static func quadro(b: PackedByteArray, i: int) -> Array:
		if b[i] != 0xFF or b[i + 1] & 0xE6 != 0xE2: return []      # sincronismo e camada III
		var v := b[i + 1] >> 3 & 3; var br := b[i + 2] >> 4; var sr := b[i + 2] >> 2 & 3; if v == 1 or br in [0, 15] or sr == 3: return []
		var f: int = [44100, 48000, 32000][sr] / (1 if v == 3 else 2 if v == 2 else 4); var kb: int = BR1[br] if v == 3 else BR2[br]
		return [(144000 if v == 3 else 72000) * kb / f + (b[i + 2] >> 1 & 1), f, 1152 if v == 3 else 576]
	func _quadros() -> void:
		var i := 0
		while i + 4 <= _b.size():
			var q := quadro(_b, i); if q.is_empty() or hz and q[1] != hz: i += 1; _lixo += 1; continue
			var s: int = i + q[0]; if s + 4 > _b.size(): break
			if _q.is_empty() and quadro(_b, s).is_empty(): i += 1; _lixo += 1; continue      # coincidencia: o quadro seguinte nao bate certo
			if hz == 0: hz = q[1]; _am = q[2]
			_q.append(_b.slice(i, s)); _novos += 1; i = s; _lixo = 0
			if _novos >= NOVOS: _descodificar()
		_b = _b.slice(i); if _lixo > 200000: erro = "Formato que o jogo não toca"
	func _descodificar() -> void:
		var d := PackedByteArray(); for q in _q: d.append_array(q)
		var s := AudioStreamMP3.load_from_buffer(d); var pb: AudioStreamPlayback = s.instantiate_playback() if s else null
		if pb:
			pb.start(0); var tudo := roundi(s.get_length() * hz); var x := pb.mix_audio(AudioServer.get_mix_rate() / float(hz) * (1 + 1e-7), tudo); var n := mini(_novos * _am, x.size())
			x = _nivelar(x.slice(x.size() - n)); _tr.lock(); _pcm.append(x); _n += n; _tr.unlock()
		_q = _q.slice(maxi(_q.size() - ANTERIORES, 0)); _novos = 0
	## acerta o volume devagar, para nao se ouvir a mexer. Nos silencios fica como esta, senao subia o ruido
	func _nivelar(x: PackedVector2Array) -> PackedVector2Array:
		var e := 0.0; var k := 0
		for i in range(0, x.size(), 7): e += x[i].length_squared(); k += 1
		if k == 0: return x
		var db := 10 * log(maxf(e / k / 2, 1e-9)) / log(10); var ant := _ganho; var quer := clampf(NIVEL - db, -10, 16)
		if db > -42: _ganho = quer if is_nan(ant) else ant + clampf(quer - ant, -2.0, .7)
		if is_nan(_ganho): return x
		var a := db_to_linear(_ganho if is_nan(ant) else ant); var d := (db_to_linear(_ganho) - a) / x.size()
		for i in x.size(): x[i] *= a + d * i
		return x

# ------------------------------------------------------------------ ligacao
## Pedido HTTP simples. O HTTPClient do Godot nao serve: da por vazia uma resposta sem tamanho nem "Connection: close", que e como muitas emissoras respondem.
class Ligacao extends RefCounted:
	const PRAZO := 10000
	var dono: Fluxo; var tcp := StreamPeerTCP.new(); var tls: StreamPeerTLS; var s: StreamPeer; var cab := {}; var codigo := 0; var _b := PackedByteArray(); var _blocos := false; var _falta := 0; var _acabou := false
	func pedir(srv: String, porta: int, seguro: bool, texto: String) -> String:
		var t := Time.get_ticks_msec(); var ip := ""
		for tipo in [IP.TYPE_IPV4, IP.TYPE_IPV6]:
			var k := IP.resolve_hostname_queue_item(srv, tipo); if k < 0: continue
			while _anda(t) and IP.get_resolve_item_status(k) == IP.RESOLVER_STATUS_WAITING: OS.delay_msec(10)
			if IP.get_resolve_item_status(k) == IP.RESOLVER_STATUS_DONE: ip = IP.get_resolve_item_address(k)
			IP.erase_resolve_item(k); if ip != "": break
		if ip == "": return "Sem ligação à internet"
		if tcp.connect_to_host(ip, porta) != OK: return "Sem ligação à emissora"
		while _anda(t) and tcp.get_status() == StreamPeerTCP.STATUS_CONNECTING: tcp.poll(); OS.delay_msec(5)
		if tcp.get_status() != StreamPeerTCP.STATUS_CONNECTED: return "Sem ligação à emissora"
		tcp.set_no_delay(true); s = tcp
		if seguro:
			tls = StreamPeerTLS.new(); if tls.connect_to_stream(tcp, srv) != OK: return "Sem ligação à emissora"
			while _anda(t) and tls.get_status() == StreamPeerTLS.STATUS_HANDSHAKING: tls.poll(); OS.delay_msec(5)
			if tls.get_status() != StreamPeerTLS.STATUS_CONNECTED: return "Sem ligação à emissora"
			s = tls
		s.put_data(texto.to_utf8_buffer()); var f := -1
		while _anda(t) and f < 0 and _b.size() < 65536:
			var n := _b.size(); _encher(); f = _fim_cab(maxi(n - 3, 0))
			if f < 0 and _acabou: break
			if f < 0: OS.delay_msec(10)
		if f < 0: return "A emissora não respondeu"
		var l := _b.slice(0, f).get_string_from_ascii().split("\r\n"); codigo = int(l[0].get_slice(" ", 1)); _b = _b.slice(f + 4)
		for x in l.slice(1): var i := x.find(":"); if i > 0: cab[x.left(i).to_lower()] = x.substr(i + 1).strip_edges()
		_blocos = String(cab.get("transfer-encoding", "")).to_lower() == "chunked"; return ""
	func _fim_cab(i: int) -> int:
		while true:
			i = _b.find(13, i); if i < 0 or i + 3 >= _b.size(): return -1
			if _b[i + 1] == 10 and _b[i + 2] == 13 and _b[i + 3] == 10: return i
			i += 1
		return -1
	func _anda(t: int) -> bool: return not dono.fim and Time.get_ticks_msec() - t < PRAZO
	func _encher() -> void:
		if tls: tls.poll()
		else: tcp.poll()
		var n := s.get_available_bytes(); if n > 0: var x: Array = s.get_partial_data(mini(n, 65536)); if x[0] == OK: _b.append_array(x[1])
		if n <= 0 and (tls.get_status() != StreamPeerTLS.STATUS_CONNECTED if tls else tcp.get_status() != StreamPeerTCP.STATUS_CONNECTED): _acabou = true
	func aberta() -> bool: return not _acabou or _b.size() > 0 and not _blocos
	func ler() -> PackedByteArray:
		_encher(); var x := _b
		if not _blocos: _b = PackedByteArray(); return x
		x = PackedByteArray()      # resposta em blocos: tamanho em hexadecimal, dados, fim de linha
		while _b.size():
			if _falta > 2: var n := mini(_falta - 2, _b.size()); x.append_array(_b.slice(0, n)); _b = _b.slice(n); _falta -= n
			elif _falta > 0: _falta -= 1; _b = _b.slice(1)
			else:
				var f := _b.find(10); if f < 0: break
				_falta = _b.slice(0, f).get_string_from_ascii().get_slice(";", 0).strip_edges().hex_to_int() + 2; _b = _b.slice(f + 1)
				if _falta == 2: _acabou = true; _b = PackedByteArray()
		return x

# ------------------------------------------------------------------ ecra
class Quadro extends Control:
	var r: Radio; var t := 0.0
	func _ready() -> void: mouse_filter = MOUSE_FILTER_IGNORE; position = Vector2(20, 264); size = Vector2(390, 104); visible = false
	func mostrar() -> void: t = 5.0; visible = true; queue_redraw()
	func _process(_d: float) -> void:
		if not visible: return
		t -= r.p.dt_real; modulate.a = clampf(t * 2, 0, 1); if t <= 0: visible = false
	func _cabe(s: String, f: Font, tam: int, w: float) -> String:
		if f.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x <= w: return s
		while s.length() > 1 and f.get_string_size(s + "…", HORIZONTAL_ALIGNMENT_LEFT, -1, tam).x > w: s = s.left(-1)
		return s.strip_edges() + "…"
	func _draw() -> void:
		var on := r.ligado; draw_style_box(Tema.caixa(Painel.CAIXA, 14, 0), Rect2(Vector2.ZERO, size)); var c := Vector2(38, 44); var cor := Tema.REALCE if on else Tema.SUAVE
		draw_line(c + Vector2(-8, -12), c + Vector2(12, -24), cor, 2.5, true); draw_rect(Rect2(c - Vector2(19, 12), Vector2(38, 26)), cor, false, 2.5); draw_circle(c + Vector2(-8, 1), 6, cor, false, 2.5, true); for y in [-4, 2, 8]: draw_line(c + Vector2(4, y), c + Vector2(14, y), cor, 2, true)
		var n: String = r.lista[r.qual].n if r.lista.size() else "Rádio"; draw_string(Tema.letra(2), Vector2(72, 36), _cabe(n, Tema.letra(2), 23, 250), HORIZONTAL_ALIGNMENT_LEFT, -1, 23)
		draw_string(Tema.letra(1), Vector2(330, 34), "%d/%d" % [r.qual + 1, r.lista.size()], HORIZONTAL_ALIGNMENT_RIGHT, 44, 17, Tema.SUAVE)
		draw_string(Tema.letra(1), Vector2(72, 60), _cabe(r.titulo if r.titulo != "" and on else r.estado, Tema.letra(1), 19, 300), HORIZONTAL_ALIGNMENT_LEFT, -1, 19, Color(1, 1, 1, .85))
		draw_string(Tema.letra(1), Vector2(72, 88), "O liga   J e U mudam" if not on else "O desliga   J e U mudam", HORIZONTAL_ALIGNMENT_LEFT, -1, 16, Tema.SUAVE)
		for i in 10: draw_rect(Rect2(278 + i * 9.6, 86 - i * 1.2, 6, 4 + i * 1.2), cor if on and i < roundi(r.vol * 10) else Color(1, 1, 1, .16))
