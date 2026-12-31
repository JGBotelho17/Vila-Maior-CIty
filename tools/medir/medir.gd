extends Node
# Medicao das paragens: abre o ultimo jogo gravado (numa copia), fica parado e desliga uma coisa de cada vez.
const DUR := 40.0
var p; var f: FileAccess; var fase := ""; var lim := 40.0; var ult := 0; var ant := {}; var tempos := PackedFloat32Array(); var longas := 0; var cpu_max := 0.0; var fila: Array = []; var ligado := false
const M := {draw = Performance.PIPELINE_COMPILATIONS_DRAW, mesh = Performance.PIPELINE_COMPILATIONS_MESH, surf = Performance.PIPELINE_COMPILATIONS_SURFACE, spec = Performance.PIPELINE_COMPILATIONS_SPECIALIZATION, canvas = Performance.PIPELINE_COMPILATIONS_CANVAS, buf = Performance.RENDER_BUFFER_MEM_USED, tex = Performance.RENDER_TEXTURE_MEM_USED, nos = Performance.OBJECT_NODE_COUNT, rec = Performance.OBJECT_RESOURCE_COUNT, obj = Performance.OBJECT_COUNT, chamadas = Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME, tri = Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME}
func diz(t: String) -> void: f.store_line("%.2f %s" % [Time.get_ticks_msec() / 1000.0, t]); f.flush()
func _ready() -> void:
	process_priority = 1000; f = FileAccess.open("user://medicao.txt", FileAccess.WRITE); diz("versao %s, %s, %s" % [ProjectSettings.get_setting("application/config/version"), RenderingServer.get_current_rendering_driver_name(), RenderingServer.get_video_adapter_name()])
	while get_tree().current_scene == null: await get_tree().process_frame
	p = get_tree().current_scene; var t0 := Time.get_ticks_msec()
	while p.carrega == null or p.menus == null or p.carrega.visible or not p.no_inicio: await get_tree().process_frame
	diz("menu pronto em %.1f s" % ((Time.get_ticks_msec() - t0) / 1000.0)); await get_tree().create_timer(3).timeout
	var qual := 0; var q := 0
	for i in range(1, 6): var j: Dictionary = p.ler_espaco(i) if FileAccess.file_exists(p.JOGO % i) else {}; if int(j.get("quando", 0)) > q: q = int(j.quando); qual = i
	if qual: await p.carregar(qual)
	else: p.jogar()
	if not p.jogando: p.jogar()
	diz("jogo %d, carro %s em %s, qualidade %s escala %s transito %s, modo da janela %d, %s" % [qual, p.gar.atual, p.carro.global_position.round(), p.d.qualidade, p.d.escala, p.d.get("transito"), DisplayServer.window_get_mode(), DisplayServer.window_get_size()])
	await get_tree().create_timer(6).timeout; ligado = true
	var v := get_viewport(); var modo := v.scaling_3d_mode
	await medir("normal")
	if FileAccess.file_exists("user://primeira.txt"):      # so primeiras aberturas: o carro gravado, o S2000 aberto e uma mota, sem desligar nada
		await medir("normal 2"); await outro("s2000"); if p.carro.capota: p.carro.capota.por(true)
		await medir("S2000 aberto"); await outro("ktm"); await medir("mota KTM"); await medir("mota KTM 2"); diz("FIM"); f.close(); get_tree().quit(); return
	p.hud.visible = false; await medir("sem mostradores"); p.hud.visible = true
	p.transito.process_mode = Node.PROCESS_MODE_DISABLED; p.transito.visible = false; await medir("sem transito"); p.transito.process_mode = Node.PROCESS_MODE_INHERIT; p.transito.visible = true
	v.scaling_3d_mode = Viewport.SCALING_3D_MODE_BILINEAR; await medir("sem FSR"); v.scaling_3d_mode = modo
	p.sol.shadow_enabled = false; await medir("sem sombras"); p.sol.shadow_enabled = true
	if p.get("achados"): p.achados.process_mode = Node.PROCESS_MODE_DISABLED; await medir("sem achados"); p.achados.process_mode = Node.PROCESS_MODE_INHERIT
	await medir("normal outra vez")
	diz("FIM"); f.close(); get_tree().quit()
func outro(id: String) -> void:
	if not p.gar.meus.has(id): p.gar.meus[id] = p.gar._novo()
	p.gar.atual = id; p.atualizar_carro(); await get_tree().create_timer(3).timeout; p.carro.freeze = false; diz("carro %s" % p.gar.atual)
func medir(n: String) -> void:
	await get_tree().create_timer(1.5).timeout; tempos.clear(); longas = 0; cpu_max = 0; fase = n; await get_tree().create_timer(DUR).timeout; fase = ""
	var s := tempos.duplicate(); s.sort(); if s.is_empty(): return
	diz("FASE %-18s imagens %d, mediana %.1f, 99%% %.1f, pior %.1f ms, acima de 40 ms: %d, preparar maximo %.1f" % [n, s.size(), s[s.size() / 2], s[int(s.size() * .99)], s[-1], longas, cpu_max])
func _process(_dt: float) -> void:
	var u := Time.get_ticks_usec(); var ms := (u - ult) / 1000.0; ult = u
	if not ligado: return
	var v := get_viewport().get_viewport_rid(); var vis := RenderingServer.viewport_get_measured_render_time_cpu(v); var pre := RenderingServer.get_frame_setup_time_cpu(); var gpu := RenderingServer.viewport_get_measured_render_time_gpu(v)
	var ag := {}; for k in M: ag[k] = Performance.get_monitor(M[k])
	for q in fila.duplicate():
		q[1] -= 1; q[2].append("%.1f+%.1f/%.1f" % [pre, vis, gpu])
		if q[1] <= 0: diz("  paragem %s | inicio+desenho/placa a seguir: %s" % [q[0], " ".join(q[2])]); fila.erase(q)
	if fase != "":
		tempos.append(ms); cpu_max = maxf(cpu_max, pre + vis)
		if ms > lim and longas < 200:
			longas += 1; var d := []; for k in M: if ant.size() and ag[k] != ant[k]: d.append("%s%+d" % [k, ag[k] - ant[k]])
			fila.append(["%.0f ms (%s) mudou: %s" % [ms, fase, " ".join(d)], 4, []])
	ant = ag
