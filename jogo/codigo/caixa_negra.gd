class_name CaixaNegra extends Node
## Grava no registo do jogo (user://logs) onde esta o carro e o que o jogo esta a fazer, para se perceber a causa se fechar ou bloquear.
## Um fio a parte vigia o jogo: ao fim de 4 s sem um fotograma escreve a fase em que ficou; ao fim de 12 s a conduzir,
## guarda o jogo e abre outra vez no mesmo sitio, para nao ser preciso fecha-lo a mao.
const LIMITE := 4000; const REABRE := 12000; const RETOMA := "user://retoma.json"
## a parte do jogo que esta a correr. Cada mudanca soma o tempo da parte anterior, para se saber em que se gastou uma imagem demorada
static var fase := "a abrir":
	set(v): var u := Time.get_ticks_usec(); gasto[fase] = gasto.get(fase, 0) + u - _desde; _desde = u; fase = v
static var gasto := {}; static var _desde := 0
## tempos por parte desde a ultima chamada, do maior para o menor, em ms
static func partes() -> Array:
	fase = fase; var l := []; for k in gasto: l.append([gasto[k] / 1000.0, k])
	gasto.clear(); l.sort_custom(func(a, b): return a[0] > b[0]); return l
var p; var fio := Thread.new(); var parar := false; var batida := 0; var resumo := ""; var t := 0.0; var avisado := false; var seguro := false; var onde := {}; var espaco := 1; var desenhos := 0

func preparar(principal) -> void:
	p = principal; process_mode = Node.PROCESS_MODE_ALWAYS; batida = Time.get_ticks_msec(); print("Jogo %s, %s, %d fios, %s %s" % [ProjectSettings.get_setting("application/config/version"), OS.get_processor_name(), OS.get_processor_count(), RenderingServer.get_current_rendering_driver_name(), RenderingServer.get_video_adapter_api_version()]); print("Ecra: %s a %.0f Hz, sincronizado %s" % [DisplayServer.window_get_size(), DisplayServer.screen_get_refresh_rate(), DisplayServer.window_get_vsync_mode() != DisplayServer.VSYNC_DISABLED]); fio.start(_vigiar)
	RenderingServer.frame_pre_draw.connect(func(): fase = "desenhar a imagem"); RenderingServer.frame_post_draw.connect(func(): fase = "entre imagens"; desenhos += 1)
	get_tree().physics_frame.connect(func(): fase = "fisica")
func _process(_dt: float) -> void:
	_soluços(); var agora := Time.get_ticks_msec(); t -= (agora - batida) / 1000.0; batida = agora; seguro = p != null and p.jogando and not p.carrega.visible and p.teste == null
	if t > 0 or p == null or p.carro == null: return
	t = 2.0; if seguro: onde = p.estado(); espaco = p.espaco
	var c: Carro = p.carro; var o := c.global_position
	resumo = "%s em (%.0f, %.0f, %.0f) a %.0f km/h, dano %.2f, hora %.1f, camara %d, %d FPS, memoria %d MB, video %d MB, zonas %d + %d a preparar, prova %s, materiais %d, limite %d, placa %.1f ms%s" % [p.gar.atual, o.x, o.y, o.z, c.vel * 3.6, c.dano, p.hora, p.cam.modo, Engine.get_frames_per_second(), OS.get_static_memory_usage() / 1048576, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576, p.mundo.blocos.size(), p.mundo.pedidos.size(), p.trab.fase, Aquecer.contas(), Engine.max_fps, RenderingServer.viewport_get_measured_render_time_gpu(p.get_viewport().get_viewport_rid()), _resumo_soluços()]
	print("%.0f s: %s" % [Time.get_ticks_msec() / 1000.0, resumo])
## a imagem mais demorada de cada 2 s e a parte do jogo que a demorou: diz de onde vem um soluco sem ser preciso o PC de quem o sentiu
var _ult := 0; var _media := 8.0; var _pior := 0.0; var _de := ""; var _longas := 0; var _paragens: Array = []; var _segue := 0
func _soluços() -> void:
	if p == null or p.teste: return      # os testes leem partes() por sua conta
	var u := Time.get_ticks_usec(); var ms := (u - _ult) / 1000.0; _ult = u
	if not seguro: gasto.clear(); return
	var v: RID = p.get_viewport().get_viewport_rid(); var gpu := RenderingServer.viewport_get_measured_render_time_gpu(v); var cpu := RenderingServer.viewport_get_measured_render_time_cpu(v) + RenderingServer.get_frame_setup_time_cpu()
	if _segue > 0: _segue -= 1; var q: Array = _paragens[-1]; q[2] = maxf(q[2], cpu); q[3] = maxf(q[3], gpu)      # as medidas do desenho chegam umas imagens depois
	if ms > _media * 1.8: _longas += 1
	if ms > 25 and _paragens.size() < 6: _paragens.append([u / 1e6, ms, cpu, gpu]); _segue = 4
	if ms > _pior: _pior = ms; _de = ", ".join(partes().slice(0, 3).map(func(x): return "%s %.1f" % [x[1], x[0]]))
	else: gasto.clear()
	_media = lerpf(_media, ms, .02)
## Em algumas primeiras aberturas (0.36 e 0.38, em DirectX 12) o desenho prende 50 a 170 ms no processador, cerca de uma vez por segundo, ate com o carro parado, e passa ao reabrir. Resolvido com threaded_cull_minimum_instances em project.godot; isto fica para se saber se voltar.
## Junta a l as paragens dessas e devolve quantas houve no ultimo minuto. Ver docs/notas/conducao.md
var _presas: Array = []; var _avisou := false
static func presas(novas: Array, l: Array) -> int:
	for q in novas: if q[1] > 50 and q[2] > q[1] * .5 and q[3] < q[1] * .4: l.append(q[0])
	while l.size() and l[0] < l[-1] - 60: l.pop_front()
	return l.size()
## 'preparar' e o tempo do processador a montar o desenho e 'placa' o da placa grafica nesse desenho. Se os dois forem curtos numa paragem longa, o jogo esteve a espera do Windows ou de outro programa
func _resumo_soluços() -> String:
	if not _avisou and presas(_paragens, _presas) >= 8 and p.trab.fase == "":
		_avisou = true; print("Paragens seguidas a preparar o desenho, %.0f s depois de abrir" % (Time.get_ticks_msec() / 1000.0)); p.dizer("O jogo está a encravar. Costuma passar se o fechares e abrires outra vez", 8.0)
	var r := ", pior imagem %.1f ms (%s), %d demoradas" % [_pior, _de, _longas] if _pior > 0 else ""; _pior = 0; _longas = 0
	if _paragens.size(): r += ", paragens " + " | ".join(_paragens.map(func(q): return "%.2f s: %.0f ms, preparar %.1f, placa %.1f" % q)); _paragens = []; _segue = 0
	return r
func _vigiar() -> void:
	var ult := -1; var voltas := 0      # conta voltas, e nao o relogio: assim o PC a acordar da suspensao nao parece uma paragem
	while not parar:
		OS.delay_msec(250); voltas = voltas + 1 if batida == ult else 0; ult = batida; var d := voltas * 250
		if d >= REABRE and seguro and onde.size(): _reabrir()
		if d > LIMITE and not avisado: avisado = true; printerr("BLOQUEIO: sem fotogramas ha %d ms, fase '%s'. Ultimo estado: %s" % [d, fase, resumo]); _sondar()
		elif d < 1000 and avisado: avisado = false; printerr("O jogo voltou a andar, fase '%s'" % fase)
## o que ainda responde quando a imagem para: serve para separar a placa grafica, o som e as tarefas em paralelo
func _sondar() -> void:
	var a := desenhos; var id := WorkerThreadPool.add_task(func(): pass, true); OS.delay_msec(1000)
	printerr("Sondagem: tarefas em paralelo %s, som ha %.2f s, imagens desenhadas %d (+%d), fase '%s'" % ["respondem" if WorkerThreadPool.is_task_completed(id) else "PARADAS", AudioServer.get_time_since_last_mix(), desenhos, desenhos - a, fase])
func _reabrir() -> void:
	seguro = false; var f := FileAccess.open(p.JOGO % espaco, FileAccess.WRITE); f.store_string(JSON.stringify(onde)); f.close()
	var antes := 0; if FileAccess.file_exists(RETOMA): var j = JSON.parse_string(FileAccess.get_file_as_string(RETOMA)); if j is Dictionary: antes = int(j.get("vezes", 0)) if Time.get_unix_time_from_system() - float(j.get("quando", 0)) < 180 else 0
	if antes >= 2: printerr("Ja reabriu %d vezes seguidas: nao volta a tentar" % antes); return
	f = FileAccess.open(RETOMA, FileAccess.WRITE); f.store_string(JSON.stringify({espaco = espaco, vezes = antes + 1, quando = Time.get_unix_time_from_system()})); f.close()
	var troca := OS.has_feature("windows") and RenderingServer.get_current_rendering_driver_name() == "vulkan" and usar_dx12(true)
	printerr("O jogo nao voltou: guardado e aberto de novo%s" % (", em DirectX 12" if troca else "")); OS.create_instance(PackedStringArray((["--rendering-driver", "d3d12"] if troca else []) + ["--", "--retoma"])); OS.delay_msec(300)
	if OS.has_feature("windows"): var x := Thread.new(); x.start(func(): OS.crash("Paragem do jogo: relatorio para ver onde ficou preso")); OS.delay_msec(10000)      # o Windows guarda onde estava cada fio em CrashDumps; se demorar, fecha-se na mesma
	OS.kill(OS.get_process_id())
## As paragens foram sempre com o Vulkan: o relatorio de 27/12 mostra o fio principal preso dentro do nvoglv64.dll, da NVIDIA. Por isso o jogo abre em DirectX 12 (project.godot).
## Quem quiser o Vulkan muda nas Definicoes: o motor le este ficheiro ao lado do .exe antes de abrir a janela
static func ficheiro_dx12() -> String: return OS.get_executable_path().get_base_dir().path_join("override.cfg")
static func tem_dx12(f := ficheiro_dx12()) -> bool: return not FileAccess.get_file_as_string(f).contains('"vulkan"')
static func usar_dx12(sim: bool, f := ficheiro_dx12()) -> bool:
	var a := FileAccess.open(f, FileAccess.WRITE); if a == null: return false
	a.store_string("[rendering]\nrendering_device/driver.windows=\"%s\"\n" % ("d3d12" if sim else "vulkan")); a.close(); return true
static func retomar() -> int:
	if not FileAccess.file_exists(RETOMA): return 0
	var j = JSON.parse_string(FileAccess.get_file_as_string(RETOMA)); return int(j.get("espaco", 0)) if j is Dictionary else 0
func _notification(q: int) -> void:
	if q == NOTIFICATION_WM_CLOSE_REQUEST: print("Pedido para fechar a janela")
func _exit_tree() -> void:
	print("Jogo fechado normalmente"); parar = true
	if fio.is_started(): fio.wait_to_finish()
