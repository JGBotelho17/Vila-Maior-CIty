extends RefCounted
## Telemovel e missoes de dealer: --teste=missoes dealer_lista|dealer|dealer_gnr|dealer_gravar|telemovel|telemovel_fotos   (as fotos precisam de ecra e vao para /tmp/tele_*.png)
var m; var t; var p; var tr: Trabalhos; var e: Entregas; var f: Telemovel
func _init(missoes) -> void: m = missoes; t = m.t; p = m.p; p.d.multas = false; tr = m.tr; e = tr.entregas; f = tr.tele
func _ofertas(dia := 1) -> void:
	tr.dia = dia; tr.novo_dia(); e.pedir_ofertas()
	while e.a_gerar: await t.get_tree().process_frame
func _tecla(k: int) -> void: var v := InputEventKey.new(); v.physical_keycode = k; v.keycode = k; v.pressed = true; f.tecla(v)
func _espera(seg: float) -> void:
	var u := Time.get_ticks_msec()
	while Time.get_ticks_msec() - u < seg * 1000: await t.get_tree().process_frame
func _botao(b: int) -> void: var v := InputEventJoypadButton.new(); v.button_index = b; v.pressed = true; f.tecla(v)
func _escolher(txt: String) -> bool:
	f._refazer(); var l := f._escolhas()
	for i in l.size(): if l[i].t == txt: f._usar(i); return true
	return false
## aceita pelo telemovel, como o jogador: abre, entra no Dealer, escolhe a oferta e aceita
func _aceitar(tipo: String) -> bool:
	tr.resultado = {}; e.feitas = []; e.confianca = Entregas.MAX_CONF; f.fechar_ja(); _tecla(KEY_TAB); if not f.aberto: return false
	_tecla(KEY_ENTER); if f.pagina != "dealer": return false
	return _escolher(Entregas.missao(tipo).n) and f.pagina == "oferta" and _escolher("Aceitar") and tr.ativo.get("tipo") == tipo and not f.aberto

func lista() -> void:
	var mau := []; var km := {}; var pior := 0
	for d in range(1, 21):
		tr.dia = d; tr.novo_dia(); e.pedir_ofertas()
		while e.a_gerar: var u := Time.get_ticks_usec(); await t.get_tree().process_frame; pior = maxi(pior, Time.get_ticks_usec() - u)
		if e.ofertas.size() != Entregas.MISSOES.size(): mau.append([d, e.ofertas.size()])
		for o in e.ofertas:
			km.get_or_add(o.tipo, []).append(o.dist / 1000)
			for i in range(1, o.paragens.size()): if tr.rede.tracar(o.paragens[i - 1].p, o.paragens[i].p)[-1].distance_to(o.paragens[i].p) > 2: mau.append([d, o.tipo, i])
	t.ok("20 dias com as quatro entregas, todas com caminho", mau.is_empty(), mau); print("   pior imagem a preparar as ofertas: %.0f ms" % (pior / 1000.0))
	for k in km: print("   %s: %.1f a %.1f km" % [k, km[k].min(), km[k].max()])
	for q in Entregas.PONTOS: var o := e._na_estrada(Vector3(q.p.x, p.mundo.altura(q.p.x, q.p.y), q.p.y)); t.ok("ponto de recolha na rua: " + q.nome, o.size() > 0 and Vector2(o.p.x, o.p.z).distance_to(q.p) < 12, "%s, a %.1f m, %.1f m de largura" % [o.get("rua"), Vector2(o.p.x, o.p.z).distance_to(q.p) if o.size() else -1.0, o.get("larg", 0)])
	await _ofertas(); var a: Array = e.ofertas.map(func(o): return o.paragens.map(func(x): return x.p)); await _ofertas(2); await _ofertas(); t.ok("o mesmo dia da as mesmas ofertas", a == e.ofertas.map(func(o): return o.paragens.map(func(x): return x.p)))
	for o in e.ofertas: print("   %s | %s | %.1f km, %d s, %d €" % [o.titulo, " > ".join(PackedStringArray(o.paragens.map(func(q): return q.nome))), o.dist / 1000, o.tempo, o.pag])

## as quatro entregas, conduzidas do principio ao fim sem GNR; depois falhar pelo tempo e desistir
func jogar(tipos := ["rapida", "ronda", "quente", "volta"]) -> void:
	await _ofertas(); e.forcar = 0; p.hora = 11.0
	for q in tipos:
		p.carro.reparar(); p.carro.comb = p.carro.d.deposito; var o: Dictionary = e.ofertas.filter(func(x): return x.tipo == q)[0]; await m._ir(o.paragens[0].p + Vector3(60, 0, 60)); t.ok("aceitar pelo telemovel: " + o.titulo, _aceitar(q)); var d0 := tr.dinheiro; e.confianca = 2; var seg := 0.0; var mais := 0
		t.ok("GPS para a recolha", tr.etapa == 0 and tr.destino == o.paragens[0].p and tr.rota.size() > 1); await t.passos(240); t.ok("o tempo so conta com a encomenda", tr.resta == float(o.tempo) or tr.etapa > 0)
		while tr.ativo.size():
			var et := tr.etapa; var s: float = await m._conduz(.8); if et > 0: seg += s
			if tr.ativo.size() and tr.etapa == et: break
			mais += 1
		t.ok(o.titulo + " entregue", mais == o.paragens.size() and tr.dinheiro - d0 == tr.resultado.get("total", -1) and tr.resultado.get("total", 0) > 0 and e.confianca == 3 and o.id in e.feitas, "%.1f km em %.0f s de %.0f, +%d €, %d voltas a estrada" % [o.dist / 1000, seg, o.tempo, tr.dinheiro - d0, m.voltas]); tr.resultado = {}
func tempo() -> void:
	await _ofertas(); e.forcar = 0; var o: Dictionary = e.ofertas[0]; await m._ir(o.paragens[0].p); _aceitar("rapida"); await t.passos(5); t.ok("recolha feita", tr.etapa == 1); e.confianca = 2; tr.resta = -30.0; await m._ir(o.paragens[1].p); await t.passos(10)
	t.ok("chegar 30 s atrasado custa 30 por cento", absf(tr.resultado.get("total", 0) - o.pag * .7) < o.pag * .04, [tr.resultado.get("total"), o.pag]); await m._ir(o.paragens[0].p); _aceitar("rapida"); await t.passos(5); e.confianca = 2; var d0 := tr.dinheiro; tr.resta = -59.5; await t.passos(120)
	t.ok("falhar: o cliente vai-se embora", tr.ativo.is_empty() and tr.resultado.get("titulo") == "O cliente foi-se embora" and tr.dinheiro == d0 and e.confianca == 1 and tr.destino == Vector3.INF)
	await m._ir(o.paragens[0].p + Vector3(60, 0, 60)); _aceitar("ronda"); e.confianca = 2; tr.desistir(); t.ok("desistir antes da recolha nao custa nada", tr.ativo.is_empty() and e.confianca == 2 and not f.aberto)
	var r: Dictionary = e.ofertas.filter(func(x): return x.tipo == "ronda")[0]; _aceitar("ronda"); await m._ir(r.paragens[0].p); await t.passos(5); e.confianca = 2; _tecla(KEY_TAB); f.ir("dealer"); _escolher("Desistir da entrega"); t.ok("desistir pede confirmacao", tr.ativo.size() > 0 and f.confirma); _escolher("Carrega outra vez para desistir"); t.ok("desistir com a encomenda custa confianca", tr.ativo.is_empty() and e.confianca == 1 and not f.aberto and e._cliente_no == null); e.confianca = 0; t.ok("sem confianca nao ha encomenda quente", e.impede(e.ofertas[2]) != "" and not e.aceitar(e.ofertas[2])); tr.resultado = {}

## a GNR aparece, quem para e apanhado; quem a despista continua e recebe mais
func gnr() -> void:
	await _ofertas(); var g := tr.missoes.perseguicao; p.hora = 11.0; var o: Dictionary = e.ofertas.filter(func(x): return x.tipo == "quente")[0]; tr.dinheiro = 3000; e.forcar = -1; await m._ir(o.paragens[0].p); _aceitar("quente"); await t.passos(5); t.ok("encomenda quente: GNR decidida", int(tr.ativo.gnr) == 1)
	await _ate_gnr(); t.ok("a GNR aparece a caminho do cliente", g.carros.size() == 2 and tr.ativo.size() > 0, g.carros.map(func(q): return "%.0f m" % q.global_position.distance_to(p.carro.global_position))); var r0 := tr.resta; p.carro.alvo_acel = 0; p.carro.alvo_trav = 1; e.confianca = 3; var n := 0
	while g.ativa() and n < 120 * 60: await t.passos(1); n += 1
	t.ok("parado: apanhado, com multa e sem encomenda", tr.resultado.get("titulo") == "Apanhado pela GNR" and tr.dinheiro == 2760 and tr.ativo.is_empty() and e.confianca == 2 and p.transito.ligado, "%.0f s, %d €" % [n / 120.0, tr.dinheiro]); t.ok("o tempo para durante a fuga", r0 > 0)
	var esc := false; var tent := 0
	while not esc and tent < 8:
		tent += 1; tr.resultado = {}; e.feitas = []; await m._ir(o.paragens[0].p); p.carro.reparar(); _aceitar("quente"); await t.passos(5); await _ate_gnr(); e.confianca = 3; esc = await _fugir()
	t.ok("foge a GNR a conduzir, sem ajuda", esc and not g.ativa(), "%d tentativas" % tent)
	if not esc: tr.desistir(); return      # sem fuga nao ha entrega para continuar
	t.ok("depois de despistar continua a entrega", tr.ativo.get("t") == "dealer" and tr.etapa == 1 and e.bonus > 0 and tr.destino == o.paragens[1].p and p.transito.ligado); var d0 := tr.dinheiro; var bo := e.bonus; p.carro.reparar(); await m._conduz(.8); t.ok("entrega com premio pela fuga", tr.resultado.get("total", 0) >= o.pag * .4 + bo and tr.dinheiro > d0 and tr.ativo.is_empty(), tr.resultado); tr.resultado = {}
	e.feitas = []; await m._ir(o.paragens[0].p); p.carro.reparar(); _aceitar("quente"); await t.passos(5); await _ate_gnr(); var et := tr.etapa; r0 = tr.resta; await m._ir(o.paragens[1].p); await t.passos(30); t.ok("com a GNR atras nao se entrega", g.ativa() and tr.etapa == et and tr.ativo.size() > 0 and tr.resta == r0); d0 = tr.dinheiro; tr.desistir(); await t.passos(30); t.ok("desistir a meio da fuga nao livra da GNR", g.ativa() and tr.ativo.is_empty()); p.carro.alvo_acel = 0; p.carro.alvo_trav = 1; n = 0
	while g.ativa() and n < 120 * 90: await t.passos(1); n += 1
	t.ok("mas a fuga acaba e o transito volta", not g.ativa() and p.transito.ligado, "%s, %d €" % [tr.resultado.get("titulo", "despistou"), tr.dinheiro - d0]); tr.resultado = {}
## conta em quantas de 12 fugas o condutor automatico escapa: para comparar versoes, nao entra na bateria
func fugas() -> void:
	await _ofertas(); p.hora = 11.0; var o: Dictionary = e.ofertas.filter(func(x): return x.tipo == "quente")[0]; tr.dinheiro = 30000; e.forcar = 1; var bem := 0
	for i in 12:
		tr.resultado = {}; e.feitas = []; await m._ir(o.paragens[0].p); p.carro.reparar(); _aceitar("quente"); await t.passos(5); await _ate_gnr(); e.confianca = 3; var x: bool = await _fugir(); bem += int(x); print("   fuga %d: %s" % [i, "escapou" if x else "apanhado"]); if x: tr.desistir(); await t.passos(30)
	t.ok("fugas contadas", true, "%d de 12" % bem)
func _ate_gnr() -> void:
	var c: Carro = p.carro; var prc := CarroIA.medir(tr.rota if tr.rota.size() > 2 else tr.rede.tracar(c.global_position, tr.destino), 5.0, PackedFloat32Array([25.0]), 3.0); var d: Vector3 = (prc.pts[2] - prc.pts[0]).normalized(); c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-d.x, -d.z)); await t.passos(30); c.alvo_trav = 0; var s := 0.0; var n := 0
	while not tr.missoes.perseguicao.ativa() and n < 120 * 120 and tr.ativo.size() and prc.acum[-1] - s > 30: s = t._piloto(c, prc, s, .8); await t.passos(1); n += 1
func _fugir() -> bool:
	var g := tr.missoes.perseguicao; var c: Carro = p.carro; var n := 0; var s := 0.0; var k := 0; var pr := 0; var prc := {}; var alvos := ["Gião", "Vila Maior", "Canedinho", "Framil", "Corga de Lobão", "Póvoas"]
	while g.ativa() and n < 120 * 240:
		if prc.is_empty() or s > prc.acum[-1] - 40: var r: PackedVector3Array = tr.rede.tracar(c.global_position, tr.missoes._local(alvos[k % 6]).p); k += 1; if r.size() > 3 and Rede.comprimento(r) > 200: prc = CarroIA.medir(r, 6.2, PackedFloat32Array([55.0]), 5.0); s = 0.0
		if prc.is_empty(): await t.passos(1); continue
		s = t._piloto(c, prc, s, sqrt(c.d.aderencia / 1.04)); pr = pr + 1 if absf(c.vel) < 1 else 0; if pr > 240: p._repor_estrada(); pr = 0
		await t.passos(1); n += 1
	return tr.ativo.size() > 0

func _volta() -> void: var j = JSON.parse_string(JSON.stringify(p.estado())); tr.ler({}); tr.ler(j.trab, 4)
func gravar() -> void:
	await _ofertas(); e.forcar = 0; tr.dinheiro = 1234; var o: Dictionary = e.ofertas.filter(func(x): return x.tipo == "ronda")[0]; await m._ir(o.paragens[0].p + Vector3(60, 0, 60)); _aceitar("ronda"); _volta(); t.ok("carregar antes da recolha", tr.ativo.get("tipo") == "ronda" and tr.etapa == 0 and tr.destino.distance_to(o.paragens[0].p) < .1 and tr.dinheiro == 1234)
	await m._ir(o.paragens[0].p); await t.passos(5); await m._ir(o.paragens[1].p); await t.passos(5); e.confianca = 4; f.avisar("Teste", "Olá", {p = Vector3(1, 2, 3), nome = "x"}); await t.passos(60); var r0 := tr.resta; _volta(); t.ok("carregar a meio: mesma paragem, tempo e confianca", tr.etapa == 2 and absf(tr.resta - r0) < .1 and e.confianca == 4 and tr.ativo.paragens.size() == 4 and tr.destino.distance_to(o.paragens[2].p) < .1 and tr.rota.size() > 1, [tr.etapa, tr.resta]); t.ok("mensagens gravadas", f.mensagens[0].de == "Teste" and f.mensagens[0].p == Vector3(1, 2, 3))
	for i in [2, 3]: await m._ir(o.paragens[i].p); await t.passos(10)
	t.ok("a entrega carregada acaba bem", tr.ativo.is_empty() and tr.resultado.get("total", 0) == e.paga(o) and tr.dinheiro == 1234 + e.paga(o), tr.resultado.get("titulo")); _volta(); t.ok("entrega feita nao volta no mesmo dia", o.id in e.feitas); tr.resultado = {}
	await _ofertas(); e.forcar = 1; var q: Dictionary = e.ofertas.filter(func(x): return x.tipo == "quente")[0]; await m._ir(q.paragens[0].p); _aceitar("quente"); await t.passos(5); await _ate_gnr(); var g := tr.missoes.perseguicao; t.ok("GNR atras ao gravar", g.ativa()); _volta(); t.ok("ao carregar a GNR ainda nao esta", not g.ativa() and tr.ativo.size() > 0); await _ate_gnr(); t.ok("mas volta a aparecer", g.ativa()); tr.desistir(); g.parar(); e.forcar = -1
	tr.ler({dia = 3, dinheiro = 900}); t.ok("jogo antigo abre sem entregas nem mensagens", e.confianca == 0 and f.mensagens.is_empty() and tr.ativo.is_empty() and tr.dinheiro == 900)

func telemovel() -> void:
	await _ofertas(); await m._ir(tr.provas[0].paragens[0].p); tr.resultado = {}; var n0 := InputMap.action_get_events("acel").size(); _tecla(KEY_TAB); t.ok("Tab abre", f.aberto and f.corpo.visible and p.jogando and Engine.time_scale == 1.0); t.ok("as setas deixam de conduzir, W A S D nao", InputMap.action_get_events("acel").size() == n0 - 1 and InputMap.action_get_events("mao").size() == 1)
	await _espera(.7)
	t.ok("fica todo dentro do ecra", Rect2(Vector2.ZERO, f.size).encloses(Rect2(f.corpo.position, f.corpo.size)), [f.corpo.position, f.size]); t.ok("sai o velocimetro, fica o minimapa", not p.painel.visible and p.hud.get_node("mini").visible and p.hud.get_children().all(func(c): return not c is Velocimetro or not c.visible))
	var maus := []; for a in Telemovel.APPS: if not a[0] in ["mapa", "camara", "matricula"]: f.ir(a[0]); if f._linhas.is_empty(): maus.append(a[0])
	t.ok("todas as paginas tem conteudo", maus.is_empty(), maus); f.ir("casa"); f.sel = 0; for b in [JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_RIGHT]: _botao(b)
	t.ok("a cruz do comando anda pelas aplicacoes", f.sel == 5, f.sel); _botao(JOY_BUTTON_A); t.ok("A abre", f.pagina == "rede"); _botao(JOY_BUTTON_B); t.ok("B volta", f.pagina == "casa" and f.sel == 5); _botao(JOY_BUTTON_B); t.ok("B fecha", not f.aberto and InputMap.action_get_events("acel").size() == n0 and InputMap.action_get_events("mao").size() == 2)
	_botao(JOY_BUTTON_B); t.ok("B abre", f.aberto); _tecla(KEY_ESCAPE); t.ok("Esc fecha sem abrir a pausa", not f.aberto and p.jogando)
	await _espera(.7)
	t.ok("fechado volta tudo", not f.corpo.visible and p.painel.visible); _tecla(KEY_TAB); f.ir("locais"); f._usar(0); t.ok("um local marca o GPS e fecha", tr.destino != Vector3.INF and not f.aberto); _tecla(KEY_TAB); f.ir("contactos"); _escolher("Apagar o GPS"); t.ok("apagar o GPS", tr.destino == Vector3.INF)
	_tecla(KEY_TAB); f.ir("contactos"); f._usar(0); t.ok("chamada ao dealer", f.chamada.size() > 0); 
	await _espera(2.3)
	t.ok("a chamada abre as entregas", f.pagina == "dealer", f.pagina); p.pausa(); for i in 5: await t.get_tree().process_frame
	t.ok("a pausa fecha o telemovel", not f.aberto and InputMap.action_get_events("acel").size() == n0); p.jogar(); p._estado(true); f._foto = true; t.ok("nao abre quando nao deve", not f.pode_abrir()); f._foto = false

## imagens de cada pagina no tamanho de janela que se passar em TAM=2560x1440
func fotos() -> void:
	t.get_viewport().disable_3d = OS.has_environment("SEM3D"); var tam := OS.get_environment("TAM") if OS.has_environment("TAM") else "1920x1080"; var w := t.get_window() as Window; f._comando = OS.has_environment("COMANDO"); w.mode = Window.MODE_WINDOWED; w.borderless = true; w.size = Vector2i(int(tam.get_slice("x", 0)), int(tam.get_slice("x", 1))); p.hora = 18.6; tr.dinheiro = 2480; tr.novo_dia(); await _ofertas(); e.confianca = 2; await m._ir(tr.missoes._local("Vila Maior").p); f.movimentos = [["Trabalho concluído", 146, "17:52"], ["Pagamento", -38, "17:20"], ["Entrega rápida", 210, "16:41"]]; f.avisar("Pessoal da Noite", "Arranque em Lobão. Pago até 600 €. Apareces?"); f.avisar(Entregas.DEALER, "Tenho uma entrega para ti. Abre o telemóvel com Tab, ou B no comando.", {app = "dealer"})
	await m._zonas(); f.aviso[2] = 3.0; await _foto(tam, "aviso", false); _tecla(KEY_TAB); f._abre = .999
	for q in (OS.get_environment("SO").split(",") if OS.has_environment("SO") else ["casa", "dealer", "oferta", "mensagens", "contactos", "locais", "rede", "banco", "corridas", "matricula", "chamada", "curso"]):
		if q == "oferta": f.oferta = e.ofertas[1]
		if q == "chamada": f.chamada = {nome = "Corvo", o = "dealer", t = .4}
		if q == "curso": f.chamada = {}; e.aceitar(e.ofertas[1]); tr.etapa = 2; f.ir("dealer", 0)
		else: f.ir(q)
		await _foto(tam, q)
func _foto(tam: String, n: String, liga := true) -> void:
	f._ent = 1.0; f._linhas = f._linhas; for k in 3: await t.get_tree().process_frame
	RenderingServer.render_loop_enabled = true; for k in 4: await t.get_tree().process_frame; if f.aviso.size(): f.aviso[2] = 3.0
	await RenderingServer.frame_post_draw; t.get_viewport().get_texture().get_image().save_png("/tmp/tele_%s_%s.png" % [tam, n]); RenderingServer.render_loop_enabled = false; print("   imagem ", n)
## os quatro pontos de recolha (0 a 3), um cliente (4) e o telemovel aberto na rua (5), com ecra: SO=0,4 escolhe. Vao para /tmp/dealer_*.png
func sitios() -> void:
	t.get_viewport().disable_3d = true; p.hora = 11.0; p.mundo.raio = 400.0; await _ofertas()      # sem placa grafica cada imagem demora segundos: so se desenha o que se guarda
	for q in (OS.get_environment("SO").split(",") if OS.has_environment("SO") else ["0", "1", "2", "3", "4", "5"]):
		var i := int(q)
		if i < 4: var w: Vector2 = Entregas.PONTOS[i].p; var o := e._na_estrada(Vector3(w.x, p.mundo.altura(w.x, w.y), w.y)); await m._ir(o.p, o.dir); await t.passos(90); await _ver(q, e._cenas[i])
		else:
			e.forcar = 0; await m._ir(e.ofertas[0].paragens[0].p); _aceitar("rapida"); await t.passos(5); var c: Dictionary = e.ofertas[0].paragens[1]; await m._ir(c.p - c.dir * (14 if i == 4 else 60), c.dir)
			if i == 4: await _ver(q, e._cliente_no)
			else: _tecla(KEY_TAB); f._abre = .999; await m._zonas(); p.cam.passo(.1); await _imagem(q)
			tr.desistir()
func _ver(n: String, no: Node3D) -> void:
	p.jogando = false; p.hud.visible = false; await m._zonas(); var de: Vector3 = no.global_transform * Vector3(2.5, 0, 8.5); de.y = maxf(p.mundo.altura(de.x, de.z), no.global_position.y) + 2.0; m._olhar(de, no.global_position + Vector3.UP * .9); await _imagem(n); p.set_process(true); p.jogando = true; p.hud.visible = true
func _imagem(n: String) -> void:
	t.get_viewport().disable_3d = false; RenderingServer.render_loop_enabled = true; for k in 3: await t.get_tree().process_frame
	await RenderingServer.frame_post_draw; t.get_viewport().get_texture().get_image().save_png("/tmp/dealer_%s.png" % n); t.get_viewport().disable_3d = true; RenderingServer.render_loop_enabled = false; print("   imagem ", n)
## custo por quadro do telemovel, sem desenhar: fechado, aberto no ecra inicial e aberto na lista do dealer
func custo() -> void:
	await _ofertas(); await _aceitar("volta"); if f.aberto: _tecla(KEY_TAB)
	await _espera(1.0); var v := {}
	for volta in 4: for q in ["fechado", "casa", "dealer"]:
		if q != "fechado": if not f.aberto: _tecla(KEY_TAB)
		if q != "fechado": f.ir(q)
		await _espera(.8); var u := 0
		for i in 250:
			var a := Time.get_ticks_usec(); await t.get_tree().process_frame; u += Time.get_ticks_usec() - a
		v[q] = v.get(q, 0.0) + u / 1000000.0; if f.aberto: _tecla(KEY_TAB)
		await _espera(.6)
	print("PESO ", v); t.ok("o telemovel aberto custa menos de 1 ms", maxf(v.casa, v.dealer) - v.fechado < 1.0, v)
## matricula escolhida no telemovel: teclado, comando, rato, gravar e carregar, todos os carros
func _letra(l: String) -> void: var v := InputEventKey.new(); v.unicode = l.unicode_at(0); v.keycode = l.to_upper().unicode_at(0) as Key; v.physical_keycode = v.keycode; v.pressed = true; f.tecla(v)
func _eventos() -> int: return Array(InputMap.get_actions()).filter(func(k): return not String(k).begins_with("ui_")).reduce(func(a, k): return a + InputMap.action_get_events(k).size(), 0)
func matricula() -> void:
	var c0: String = p.gar.atual; await m._ir(tr.provas[0].paragens[0].p); tr.resultado = {}; var n0 := _eventos()
	t.ok("de origem", p.gar.matricula() == "VM-26-VM" and p.carro.chapas.size() > 0 and p.carro.chapas.all(func(l): return l.letras.text == "VM·26·VM"), p.carro.chapas.size())
	_tecla(KEY_TAB); f.sel = 0; for b in [JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_A]: _botao(b)
	t.ok("chega-se com a cruz e A", f.pagina == "matricula" and f.escrita == "VM26VM", f.pagina); t.ok("a escrever, o teclado nao conduz", ["acel", "trava", "esq", "dir", "mao"].all(func(k): return not InputMap.action_get_events(k).any(func(q): return q is InputEventKey)))
	for i in 6: _tecla(KEY_BACKSPACE)
	_tecla(KEY_ENTER); t.ok("vazia nao se guarda", f.pagina == "matricula"); f.sel = 38; _tecla(KEY_ENTER); t.ok("vazia nao muda nada", p.gar.matricula() == "VM-26-VM" and f.pagina == "matricula")
	for l in "ab-1 2mt": _letra(l)
	t.ok("M escreve, nao abre o mapa", f.escrita == "AB12MT" and p.jogando and f._escrita() == "AB-12-MT", f.escrita); _tecla(KEY_ENTER); t.ok("Enter guarda e muda no carro", p.gar.matricula() == "AB-12-MT" and p.carro.chapas.all(func(l): return l.letras.text == "AB·12·MT") and f.pagina == "casa")
	_tecla(KEY_TAB); t.ok("as teclas voltam todas", _eventos() == n0, [_eventos(), n0]); var j = JSON.parse_string(JSON.stringify(p.gar.guardar()))
	_tecla(KEY_TAB); f.ir("matricula"); for i in 6: _tecla(KEY_BACKSPACE)
	for l in "wwwwwwwwww": _letra(l)
	t.ok("no maximo 8", f.escrita.length() == 8); _tecla(KEY_ENTER); var l0: Chapa = p.carro.chapas[0]; t.ok("a mais larga cabe na chapa", l0.letras.text == "WWWWWWWW" and l0.largura() <= Chapa.ZONA.size.x + .001, l0.largura())
	f.ir("matricula"); for i in 8: _tecla(KEY_BACKSPACE)
	for l in "abc123": _letra(l)
	f.sel = 36; _botao(JOY_BUTTON_A); f.sel = 38; _botao(JOY_BUTTON_A); t.ok("sem tracos, com o comando", p.gar.matricula() == "ABC123", p.gar.matricula()); f.ir("matricula"); t.ok("lembra-se de que nao tem tracos", not f.tracos)
	var vistas := {}; for d in [KEY_DOWN, KEY_RIGHT]: f.sel = 0; for i in 10: vistas[f.sel] = true; _tecla(d)
	t.ok("as setas andam pelas teclas", vistas.size() >= 14, vistas.size()); var fora := range(39).filter(func(i): return not Rect2(Vector2.ZERO, f.JANELA.size).encloses(f._rect_tecla(i))); t.ok("as teclas cabem todas no ecra", fora.is_empty(), fora); await t.get_tree().process_frame; f._pagina(); f._abre = 1.0
	var z: Rect2 = f._zonas[10][0] if f._zonas.size() == 39 else Rect2(); var ev := InputEventMouseButton.new(); ev.button_index = MOUSE_BUTTON_LEFT; ev.pressed = true; ev.position = z.get_center(); f.escrita = ""; f._rato(ev); t.ok("o rato carrega nas teclas", f.escrita == "Q", f.escrita); f.fechar_ja(); t.ok("fechar a meio devolve as teclas e nao guarda", _eventos() == n0 and p.gar.matricula() == "ABC123")
	p.gar.ler(j); f.ler({}); t.ok("carregar outro jogo com o mesmo carro", p.carro.chapas[0].letras.text == "AB·12·MT", p.carro.chapas[0].letras.text)
	j.meus[c0].erase("matricula"); p.gar.ler(j); t.ok("jogo antigo abre com a de origem", p.gar.matricula() == "VM-26-VM"); for q in ["", "ab-12-cd", "A-B", "123456789", "AB 12", "AB-1-CDE"]: j.meus[c0].matricula = q; p.gar.ler(j); t.ok("estragada na gravacao: " + q, p.gar.matricula() == "VM-26-VM")
	var sem := []; for q in Garagem.CARROS:
		p.gar.meus[q.id] = p.gar._novo(); p.gar.atual = q.id; p.gar.por_matricula("TESTE" + str(sem.size())); p.atualizar_carro(); if q.id == c0: p.carro.por_matricula(p.gar.matricula())
		if p.carro.chapas.is_empty(): sem.append(q.id)
		elif p.carro.chapas.any(func(l): return l.letras.text != Chapa.texto(p.gar.matricula()) or absf(l.scale.x - 1) > .06 or l.transform.basis.z.z * l.position.z < .8): t.ok("matricula no carro " + q.id, false, [p.carro.chapas[0].letras.text, p.carro.chapas.map(func(l): return l.transform)])
	t.ok("todos tem matricula, menos a mota", sem == [Garagem.MOTA, "xf17"], sem); p.gar.atual = Garagem.MOTA; p.atualizar_carro(); _tecla(KEY_TAB); f.ir("matricula"); t.ok("na mota explica que nao ha", f._linhas.size() == 1 and not f._a_escrever() and _eventos() < n0 + 1); f.fechar_ja()
	p.gar.atual = c0; p.atualizar_carro(); p.gar.emprestar("clio"); p.atualizar_carro(); _tecla(KEY_TAB); f.ir("matricula"); t.ok("num carro emprestado nao se muda", not p.gar.por_matricula("X") and f._linhas.size() == 1); f.fechar_ja(); p.gar.devolver(); p.atualizar_carro()
## o carro visto de tras e de frente com a matricula mudada, com ecra. Vao para /tmp/matricula_*.png
func matricula_fotos() -> void:
	t.get_viewport().disable_3d = true; p.hora = 11.0; await m._ir(tr.missoes._local("Vila Maior").p); p.jogando = false; p.hud.visible = false
	var ids := OS.get_environment("SO").split(",") if OS.has_environment("SO") else PackedStringArray([p.gar.atual])
	for id in ids:
		if not p.gar.meus.has(id): p.gar.meus[id] = p.gar._novo()
		p.gar.atual = id; p.gar.por_matricula("12-AA-34"); p.atualizar_carro(); p.carro.por_matricula(p.gar.matricula()); p.carro.freeze = true; var g: Transform3D = p.carro.global_transform
		for l in p.carro.chapas.size(): var ch: Chapa = p.carro.chapas[l]; var s := signf(ch.position.z); m._olhar(g * (ch.position + Vector3(.45, .35, s * 1.9)), ch.global_position); await _imagem_mat("%s_%s" % [id, "tras" if s > 0 else "frente"])
func _imagem_mat(n: String) -> void:
	t.get_viewport().disable_3d = false; for k in 3: await RenderingServer.frame_post_draw
	t.get_viewport().get_texture().get_image().save_png("/tmp/matricula_%s.png" % n); t.get_viewport().disable_3d = true; print("   imagem ", n)
