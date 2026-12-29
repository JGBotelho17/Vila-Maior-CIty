extends RefCounted
## Mota: godot --headless --path jogo --fixed-fps 120 -- --teste=mota [modelo pista mundo jogo]; com ecra: filme, custo, garagem   (usa sempre a KTM)
var t; var p; var c: Carro; var f: MotaFisica; var m: Mundo
const DT := 1.0 / 120.0
func correr(tt, op: PackedStringArray) -> void:
	t = tt; p = t.principal; p.gar.atual = "ktm"
	if OS.has_environment("MAXIMO"): p.gar.meus.ktm.merge({motor = 3, travoes = 3, suspensao = 3, pneus = 3, centralina = 3, nitro = 3}, true)      # com tudo o que a oficina vende
	p.atualizar_carro(); c = p.carro; f = c.mota.fis; m = p.mundo; await t.passos(50); p.jogar()
	for k in (op if op.size() else PackedStringArray(["modelo", "pista", "mundo", "jogo"])): await call(k)
func _espera(n: int) -> void: await t.passos(n)
func graus(x: float) -> float: return rad_to_deg(x)

## ---- o modelo: cada roda gira em volta do seu eixo, as maos estao nos punhos
func modelo() -> void:
	print("Modelo")
	for n in ["roda_f", "roda_t"]:
		var mi: MeshInstance3D = c.mota.get(n); var pior := 0.0; var larg := Vector2(9, -9); var k := -1
		for i in mi.mesh.get_surface_count(): if mi.mesh.surface_get_material(i).resource_name == "ktm_Tyres": k = i
		var vs: PackedVector3Array = mi.mesh.surface_get_arrays(k)[Mesh.ARRAY_VERTEX]; var ext := PackedFloat32Array(); ext.resize(36); var meio := PackedFloat32Array(); meio.resize(36); meio.fill(-9); var baixo := meio.duplicate(); baixo.fill(9)
		for v in vs: var a := int((atan2(v.y, v.z) + PI) / TAU * 35.99); ext[a] = maxf(ext[a], Vector2(v.y, v.z).length()); meio[a] = maxf(meio[a], v.x); baixo[a] = minf(baixo[a], v.x)
		var es := Array(ext); var ms := range(36).map(func(i): return (meio[i] + baixo[i]) * .5); pior = es.max() - es.min()
		t.ok("%s redonda e centrada" % n, pior < .012, "%.1f mm entre o maior e o menor raio" % (pior * 1000)); t.ok("%s nao abana de lado" % n, ms.max() - ms.min() < .006, "%.1f mm" % ((ms.max() - ms.min()) * 1000))

func _telemetria(n: int, faz: Callable) -> Dictionary:
	var r := {inc = [], gui = [], y = [], vira = [], arfa = [], v = [], ar = 0, comp = [], pos = []}
	for k in n:
		faz.call(k * DT); await t.get_tree().physics_frame
		r.inc.append(f.inclina); r.gui.append(f.guina); r.y.append(c.global_position.y); r.vira.append(f.vira); r.arfa.append(f.arfa); r.v.append(c.vel); r.comp.append([f.frente.comp, f.tras.comp]); r.ar += int(not f.frente.toca or not f.tras.toca); r.pos.append(c.global_position)
	return r
static func amplitude(a: Array) -> float: return a.max() - a.min()
## tremor: maior mudanca de sentido entre passos seguidos (segunda diferenca)
static func tremor(a: Array) -> float:
	var x := 0.0
	for i in range(2, a.size()): x = maxf(x, absf(a[i] - 2 * a[i - 1] + a[i - 2]))
	return x
func _lanca(v: float) -> void:
	c.repor(Vector3(0, 500.02, 1500), 0); c.alvo_acel = 0; c.alvo_trav = 0; c.mao = 0; c.mota.pede_empinar = false; await _espera(60); c.linear_velocity = Vector3(0, 0, -v); c.mudanca = 1
	while c.mudanca < 6 and v / float(c.d.raio) * 60 / TAU * c.d.final * c.d.caixa[c.mudanca - 1] > 8000: c.mudanca += 1
	await _espera(30)
func _segura(v: float) -> void: c.alvo_acel = clampf((v - c.vel) * .4 + .12, 0, 1)

func pista() -> void:
	print("Pista plana"); var alt := m.alt.duplicate(); m.alt.fill(500.0); var sup := m.sup.duplicate(); m.sup.fill(1); m.process_mode = Node.PROCESS_MODE_DISABLED
	for b in m.blocos.values(): if b.perto: m._perto(b, false)
	c.repor(Vector3(0, 500.35, 1500), 0); c.alvo_trav = .35; await _espera(240)
	var r: Dictionary = await _telemetria(240, func(_k): c.guiar(0, DT, false)); t.ok("parada nao treme", amplitude(r.inc) < .002 and amplitude(r.y) < .001 and amplitude(r.vira) < .002, "inclina %.3f graus, altura %.2f mm" % [graus(amplitude(r.inc)), amplitude(r.y) * 1000]); t.ok("rodas assentes a altura do modelo", absf(f.frente.comp - .1) < .012 and absf(f.tras.comp - .1) < .012, "%.3f e %.3f m" % [f.frente.comp, f.tras.comp])
	for v in [2.0, 8.0, 38.0]:
		await _lanca(v); await _telemetria(240, func(_k): _segura(v); c.guiar(0, DT, false)); var x0 := c.global_position.x; r = await _telemetria(360, func(_k): _segura(v); c.guiar(0, DT, false))
		t.ok("a direito a %d km/h nao abana" % (v * 3.6), amplitude(r.inc) < .004 and amplitude(r.vira) < .004 and tremor(r.y) < .0004, "inclina %.3f graus, guiador %.3f graus, desvio %.3f m" % [graus(amplitude(r.inc)), graus(amplitude(r.vira)), c.global_position.x - x0])
	for v in [4.0, 8.0, 14.0, 22.0, 33.0]:
		await _lanca(v); var pos0 := c.global_position; r = await _telemetria(420, func(_k): _segura(v); c.guiar(1.0, DT, false)); var fim: Array = r.inc.slice(300); var inc := graus(fim.max()); var g: float = r.gui[-1]; var raio := c.vel / maxf(g, .001)
		var teoria := graus(atan(c.vel * g / 9.81)); var passa: float = graus(r.inc.max()) - inc; var ate := 0; while ate < r.inc.size() and r.inc[ate] < r.inc[-1] * .9: ate += 1
		t.ok("curva a %d km/h" % (v * 3.6), absf(graus(r.inc[-1]) - teoria) < 2.5 and passa < 2.0 and tremor(r.inc) < .002 and amplitude(fim) < .03 and r.ar == 0, "inclina %.0f graus (equilibrio %.0f), raio %.1f m, 90%% em %.2f s, passa %.1f graus, no ar %d" % [graus(r.inc[-1]), teoria, raio, ate * DT, passa, r.ar])
		r = await _telemetria(200, func(_k): _segura(v); c.guiar(0.0, DT, false)); var s := 0; while s < 199 and absf(r.inc[s]) > .05: s += 1
		t.ok("  e endireita-se", s * DT < 1.4 and absf(r.inc[-1]) < .02 and r.inc.min() > -.05, "em %.2f s" % (s * DT))
	await _lanca(16.0); r = await _telemetria(720, func(k): _segura(16.0); c.guiar(1.0 if fmod(k, 2.0) < 1.0 else -1.0, DT, false)); t.ok("ziguezague a 58 km/h", r.inc.max() > .35 and r.inc.min() < -.35 and tremor(r.inc) < .003 and c.global_basis.y.y > .5 and r.ar < 5, "de %.0f a %.0f graus, no ar %d" % [graus(r.inc.min()), graus(r.inc.max()), r.ar])
	await _lanca(27.8); var o := c.global_position; r = await _telemetria(600, func(_k): c.alvo_trav = 1.0; c.guiar(0, DT, false)); t.ok("travagem 100-0", c.vel < .2 and o.distance_to(c.global_position) < 52 and r.arfa.min() > -.30, "%.1f m, frente baixa %.1f graus" % [o.distance_to(c.global_position), -graus(r.arfa.min())]); c.alvo_trav = 0
	await _lanca(16.0); await _telemetria(200, func(_k): _segura(16.0); c.guiar(1, DT, false)); r = await _telemetria(360, func(_k): c.alvo_acel = 0; c.alvo_trav = 1.0; c.guiar(1, DT, false)); t.ok("travar a fundo a meio da curva", c.global_basis.y.y > .9 and tremor(r.inc) < .003, "acaba a %.0f graus" % graus(f.inclina)); c.alvo_trav = 0
	await _lanca(5.0); r = await _telemetria(500, func(_k): c.alvo_acel = 1.0; c.mota.pede_empinar = true; c.guiar(0, DT, false)); t.ok("empina e segura", graus(r.arfa.max()) > 25 and graus(r.arfa.max()) < 62, "ate %.0f graus" % graus(r.arfa.max())); r = await _telemetria(240, func(_k): c.alvo_acel = .2; c.mota.pede_empinar = false; c.guiar(0, DT, false)); t.ok("  e volta a pousar", f.frente.toca and absf(f.arfa) < .08, "%.1f graus" % graus(f.arfa))
	await _lanca(0.0); r = await _telemetria(400, func(_k): c.alvo_acel = 1.0; c.guiar(0, DT, false)); t.ok("arranque a fundo sem levantar demais", graus(r.arfa.max()) < 14, "%.1f graus, %.0f km/h aos 3,3 s" % [graus(r.arfa.max()), c.vel * 3.6])
	await _lanca(14.0); r = await _telemetria(150, func(_k): c.alvo_acel = 0; c.mao = 1.0; c.guiar(.8, DT, false)); var b: float = graus(absf(c.beta)); c.mao = 0; r = await _telemetria(240, func(_k): _segura(8.0); c.guiar(0, DT, false)); t.ok("travao de tras solta a traseira e recompoe-se", b > 4 and absf(c.beta) < .06 and c.global_basis.y.y > .97, "deriva %.0f graus" % b)
	c.repor(Vector3(0, 500.02, 0), 0); await _espera(60); r = await _telemetria(240, func(_k): c.mudanca = -1; c.alvo_acel = .8; c.guiar(1, DT, false)); t.ok("anda para tras devagar", c.vel < -.8 and c.vel > -2.2, "%.1f m/s" % c.vel); c.mudanca = 1; c.alvo_acel = 0
	for q in [[Vector3(6, 0, 0), Vector3(0, 0, 4)], [Vector3(-9, 3, 4), Vector3(3, 5, -6)], [Vector3(0, 6, 9), Vector3(-7, 0, 0)]]:      # pancadas: a mota fica de pe
		await _lanca(14.0); c.linear_velocity += q[0]; c.angular_velocity = q[1]; r = await _telemetria(360, func(_k): c.guiar(0, DT, false)); t.ok("levanta-se depois de uma pancada", c.global_basis.y.y > .97 and f.frente.toca and f.tras.toca and absf(c.global_position.y - 500) < .1, "altura %.2f, inclinou ate %.0f graus" % [c.global_position.y - 500, graus(maxf(r.inc.max(), -r.inc.min()))])
	c.repor(Vector3(0, 512.0, 0), 0); c.linear_velocity = Vector3(0, 0, -15); r = await _telemetria(480, func(_k): c.guiar(0, DT, false)); t.ok("queda de 12 m nao atravessa o chao", r.y.min() > 499.7 and c.global_basis.y.y > .97, "minimo %.2f m" % (r.y.min() - 500))
	for i in range(0, m.nz): for j in range(0, m.n): m.alt[i * m.n + j] = 500 + .10 * maxf(0, 1 - absf(fmod(i, 12) - 6) / 1.0)      # lombas de 10 cm a cada 24 m
	for v in [6.0, 14.0]: await _lanca(v); r = await _telemetria(500, func(_k): _segura(v); c.guiar(0, DT, false)); t.ok("lombas a %d km/h" % (v * 3.6), c.global_basis.y.y > .95 and r.y.max() < 500.9 and amplitude(r.gui.slice(200)) < .02, "sobe %.2f m, arfa %.0f graus, roda para o lado %.2f graus/s, passos no ar %d" % [r.y.max() - 500, graus(amplitude(r.arfa)), graus(amplitude(r.gui.slice(200))), r.ar])
	m.sup.fill(3); m.alt.fill(500.0); await _lanca(12.0); r = await _telemetria(420, func(_k): _segura(12.0); c.guiar(1, DT, false)); t.ok("curva em terra", graus(r.inc[-1]) > 20 and graus(r.inc[-1]) < 46 and amplitude(r.inc.slice(300)) < .08, "%.0f graus, raio %.0f m" % [graus(r.inc[-1]), c.vel / maxf(r.gui[-1], .01)])
	for i in range(0, m.nz): for j in range(0, m.n): m.alt[i * m.n + j] = 500 + (m.nz - i) * 2 * .30      # 30% a subir para -z
	m.sup.fill(1); c.repor(Vector3(0, m.altura(0, 1500) + .1, 1500), 0); c.alvo_trav = .35; c.alvo_acel = 0; await _espera(240); var y0 := c.global_position; await _espera(240); t.ok("parada numa subida de 30%", y0.distance_to(c.global_position) < .05, "desceu %.3f m" % y0.distance_to(c.global_position)); c.alvo_trav = 0; r = await _telemetria(480, func(_k): c.alvo_acel = 1; c.guiar(0, DT, false)); t.ok("arranca numa subida de 30%", c.vel > 8 and absf(f.arfa - atan(.3)) < .25, "%.0f km/h aos 4 s" % (c.vel * 3.6))
	m.alt = alt; m.sup = sup; m.process_mode = Node.PROCESS_MODE_INHERIT; c.alvo_acel = 0

## ---- nas ruas do mapa: percursos do GPS a conduzir, e pancadas em muros, casas e transito
func mundo() -> void:
	print("Nas ruas"); t.olha = 3.0; p.transito.ligar(false); var V := func(x: float, z: float) -> Vector3: return Vector3(x, m.altura(x, z), z)
	for q in [["Avenida do Padrao ate a Rua do Marzido", V.call(-1746, 80), V.call(-1790, -700)], ["Vila Maior ate Lobao", V.call(-1746, 80), V.call(-1900, 2600)], ["Canedo", V.call(170, -100), V.call(-300, 420)]]:
		var rt: PackedVector3Array = p.trab.rede.tracar(q[1], q[2]); var prc := CarroIA.medir(rt, 5.0, PackedFloat32Array([25.0]), 3.0); var d: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); await t._carregado(prc.pts[0]); c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-d.x, -d.z)); await _espera(120)
		var s := 2.0; var n := 0; var ant := [0.0, 0.0]; var tr := []; var g := []; var ar := 0; var fundo := 9.0; var mx := 0.0; var par := 0; var vm := 0.0; var pe := 1.0; var onde := ""; c.reparar()
		while s < prc.acum[-1] - 15 and n < 36000 and par < 600:
			s = t._piloto(c, prc, s, .9); await t.get_tree().physics_frame; n += 1; var x := f.inclina; tr.append(absf(x - 2 * ant[0] + ant[1])); ant = [x, ant[0]]; g.append(absf(c.acel_g.y)); ar += int(not f.frente.toca and not f.tras.toca); vm = maxf(vm, c.vel); par = par + 1 if c.vel < .5 else 0
			fundo = minf(fundo, c.global_position.y - m.altura(c.global_position.x, c.global_position.z)); mx = maxf(mx, absf(x)); pe = minf(pe, c.global_basis.y.y); if c.dano > 0 and onde == "": onde = " em %s a %.0f km/h, a %.1f m do eixo, contra %s" % [c.global_position.round(), c.vel * 3.6, m.estrada_proxima(c.global_position, 90).get("d", 99.0), c.get_colliding_bodies().map(func(z): return str(z.get_parent().name) + "/" + str(z.name))]
		tr.sort(); g.sort(); t.ok(q[0], s >= prc.acum[-1] - 15 and c.dano < .01 and fundo > -.25 and pe > .5 and tr[int(tr.size() * .99)] < .002 and g[int(g.size() * .99)] < 1.5, "%.1f km, media %.0f e maxima %.0f km/h, inclina ate %.0f graus, tremor %.4f, solavancos %.2f g, no ar %.1f%%, dano %.2f%s" % [s / 1000, s / n * 120 * 3.6, vm * 3.6, graus(mx), tr[int(tr.size() * .99)], g[int(g.size() * .99)], 100.0 * ar / n, c.dano, onde])
	await muros()
func muros() -> void:
	print("Contra muros e casas"); p.transito.ligar(false); seed(int(OS.get_environment("SEMENTE")) if OS.has_environment("SEMENTE") else 4); var lances := 0; var bateu := 0; var deitada := 0; var enterrada := 0; var presa := 0; var pior := ""; var repostas := 0
	for o in [Vector2(-1746, 80), Vector2(170, -100), Vector2(-1900, 2600)]:
		await t._carregado(Vector3(o.x, m.altura(o.x, o.y), o.y))
		for k in 14:
			var a: Vector2 = o + Vector2(randf_range(-150, 150), randf_range(-150, 150)); var e := m.estrada_proxima(Vector3(a.x, m.altura(a.x, a.y), a.y), 90); if e.is_empty(): continue
			c.reparar(); var d: Vector3 = e.dir.rotated(Vector3.UP, randf_range(.5, 1.6) * (1 if randf() < .5 else -1)); var v: float = [8.0, 17.0, 28.0][k % 3]; c.repor(e.p + Vector3(0, .1, 0), atan2(-d.x, -d.z)); await _espera(20); c.linear_velocity = d * v; lances += 1; var fundo := 9.0
			for i in 300: c.alvo_acel = .6 if i < 60 else 0.0; c.alvo_trav = 0.0 if i < 60 else 1.0; c.guiar(0, DT, false); await _espera(1); var y := c.global_position.y - m.altura(c.global_position.x, c.global_position.z); fundo = minf(fundo, y)
			bateu += int(c.dano > 0); var de := c.global_basis.y.y > .85 or absf(f.inclina) < .12
			if not de: deitada += 1; pior += "\n     deitada em %s: inclina %.0f, arfa %.0f graus, chao %.0f graus, toca %s %s, encosta %s" % [c.global_position.snapped(Vector3.ONE * .1), graus(f.inclina), graus(f.arfa), graus(acos(m.normal(c.global_position.x, c.global_position.z).y)), f.frente.toca, f.tras.toca, c.get_contact_count()]
			if fundo < -.3: enterrada += 1; pior += " %.2f m abaixo em %s" % [fundo, c.global_position.round()]
			var p0 := c.global_position; var saiu := false      # sair dali como quem joga: um pouco para tras e outra vez em frente, a virar
			for z in 4:
				for i in 240: c.mudanca = -1; c.alvo_trav = 0; c.alvo_acel = 1; c.guiar(1 if z % 2 else -1, DT, false); await _espera(1)
				c.mudanca = 1
				for i in 150: c.alvo_acel = .5; c.guiar(-1 if z % 2 else 1, DT, false); await _espera(1)
				if p0.distance_to(c.global_position) > 2.5: saiu = true; break
			c.alvo_acel = 0; if not saiu: presa += 1; pior += "\n     presa em %s: andou %.1f m, inclina %.0f, arfa %.0f, chao %.0f graus, sup %d, encosta %d, bateu a %.0f km/h" % [c.global_position.snapped(Vector3.ONE * .1), p0.distance_to(c.global_position), graus(f.inclina), graus(f.arfa), graus(acos(m.normal(c.global_position.x, c.global_position.z).y)), f.tras.sup, c.get_contact_count(), v * 3.6]
			p._repor_estrada(); await _espera(90); var est := m.estrada_proxima(c.global_position, 90); repostas += int(c.global_basis.y.y > .97 and f.frente.toca and f.tras.toca and est.d < 5 and absf(c.vel) < 1.0)
	t.ok("fica de pe depois de bater", deitada == 0 and bateu > 10, "%d lancamentos, %d pancadas%s" % [lances, bateu, pior]); t.ok("nunca atravessa o chao", enterrada == 0); t.ok("consegue sempre sair de onde bateu", presa <= 1, "%d presas" % presa); t.ok("a tecla de repor deixa-a de pe na estrada", repostas == lances, "%d de %d" % [repostas, lances])
	p.transito.ligar(true)

## ---- jogar com ela: teclas e comando a serio, gasolina, gravar, trocar de carro
func _tecla(k: Key, v: bool) -> void: var e := InputEventKey.new(); e.physical_keycode = k; e.keycode = k; e.pressed = v; Input.parse_input_event(e)
func _eixo(a: JoyAxis, v: float) -> void: var e := InputEventJoypadMotion.new(); e.axis = a; e.axis_value = v; Input.parse_input_event(e)
func _botao(b: JoyButton, v: bool) -> void: var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = v; Input.parse_input_event(e)
func _reta() -> void: var q: Array = m.info.partida; c.repor(Vector3(q[0], q[1] + .1, q[2]), q[3]); c.auto = true; await _espera(60)
func jogo() -> void:
	print("A jogar"); await t._carregado(Vector3(m.info.partida[0], m.info.partida[1], m.info.partida[2])); p.transito.ligar(false); p.jogar(); t.manda = false; await _reta()
	_tecla(KEY_W, true); await _espera(130); var v := c.vel; t.ok("teclado: acelera", v > 6, "%.0f km/h" % (v * 3.6)); _tecla(KEY_D, true); await _espera(40); var i1 := f.inclina; _tecla(KEY_D, false); _tecla(KEY_A, true); await _espera(70); t.ok("teclado: D deita para a direita e A para a esquerda", i1 > .1 and f.inclina < -.05, "%.0f e %.0f graus" % [graus(i1), graus(f.inclina)]); _tecla(KEY_A, false); _tecla(KEY_W, false); _tecla(KEY_S, true); await _espera(200); _tecla(KEY_S, false); t.ok("teclado: S trava", absf(c.vel) < 2.5, "%.1f km/h" % (c.vel * 3.6))
	await _reta(); _tecla(KEY_W, true); _tecla(KEY_X, true); var top := 0.0
	for i in 260: await _espera(1); top = maxf(top, f.arfa)
	t.ok("teclado: X empina", graus(top) > 20, "%.0f graus" % graus(top)); _tecla(KEY_X, false); _tecla(KEY_W, false); await _espera(200)
	await _reta(); _eixo(JOY_AXIS_TRIGGER_RIGHT, .7); await _espera(130); v = c.vel; _eixo(JOY_AXIS_LEFT_X, .5); await _espera(50); i1 = f.inclina; _eixo(JOY_AXIS_LEFT_X, 1.0); await _espera(50); var i2 := f.inclina; t.ok("comando: gatilho acelera e o manipulo doseia a curva", v > 5 and i1 > .04 and i2 > i1 + .08, "%.0f km/h, meio manipulo %.0f graus, todo %.0f" % [v * 3.6, graus(i1), graus(i2)]); _eixo(JOY_AXIS_LEFT_X, 0.0); _eixo(JOY_AXIS_TRIGGER_RIGHT, 0.0); _eixo(JOY_AXIS_TRIGGER_LEFT, 1.0); await _espera(150); _eixo(JOY_AXIS_TRIGGER_LEFT, 0.0); t.ok("comando: gatilho esquerdo trava", absf(c.vel) < 2.5, "%.1f km/h" % (c.vel * 3.6))
	_tecla(KEY_L, true); _tecla(KEY_L, false); await _espera(20); await t.get_tree().process_frame; t.ok("luzes", c.luz == 1 and c.farois[0].light_energy > 0 and c.mats.luz_medios.emission_energy_multiplier > 1 and c.mats.luz_presenca.emission_energy_multiplier > 1, "farol %.0f" % c.farois[0].light_energy); c.luz = 0
	for k in 4: p._cam(k, true); await _espera(6); await t.get_tree().process_frame; await t.get_tree().process_frame; t.ok("camara %d" % k, f.arfa < .3 and p.cam.global_position.distance_to(c.global_position) < 9 and p.cam.global_position.y > m.altura(p.cam.global_position.x, p.cam.global_position.z) + .3 and c.mota.piloto.visible == (k < 2) and not p.vidro_esp.visible, "a %.1f m" % p.cam.global_position.distance_to(c.global_position))
	p._cam(0, true); t.manda = true
	# gasolina: gasta, acaba e volta a encher
	await _reta(); c.comb = c.d.deposito; var c0 := c.comb; _lanca_aqui(12.0); for i in 600: c.alvo_acel = .5; c.guiar(0, DT, false); await _espera(1)
	t.ok("gasta gasolina", c.comb < c0 and c.gasto > 0, "%.3f L em 5 s; deposito de %.0f L" % [c0 - c.comb, c.d.deposito]); await _reta(); c.comb = 0; for i in 240: c.alvo_acel = 1; c.guiar(0, DT, false); await _espera(1)
	t.ok("sem gasolina nao anda", c.vel < 1.0, "%.1f m/s" % c.vel); c.alvo_acel = 0; c.comb = 4.5
	# gravar e abrir outra vez, com a mota deitada numa curva
	await _reta(); _lanca_aqui(12.0); for i in 90: c.guiar(1, DT, false); await _espera(1)
	var j: Dictionary = p.estado(); var F := FileAccess.open(p.JOGO % 3, FileAccess.WRITE); F.store_string(JSON.stringify(j)); F.close(); p.gar.atual = "canidio"; p.atualizar_carro(); await _espera(30); t.ok("troca para um carro", p.carro.mota == null and p.carro.rodas.size() == 4)
	p.jogar(); await p.carregar(3); await _espera(120); c = p.carro; f = c.mota.fis if c.mota else null; t.ok("abre o jogo com a mota", c.mota != null and absf(c.global_basis.y.y) > .97 and absf(c.comb - j.comb) < .05 and Vector2(c.global_position.x - j.p[0], c.global_position.z - j.p[2]).length() < 1.5 and f.frente.toca, "comb %.2f de %.2f, a %.2f m" % [c.comb, j.comb, Vector2(c.global_position.x - j.p[0], c.global_position.z - j.p[2]).length()])
	# jogos antigos: sem mota ganham-na, sem perder nada; a garagem cheia continua cheia
	var ga := Garagem.new(); ga.ler({xp = 900, meus = {canidio = {cor = 0}, golf = {motor = 2, cor = 3}, mini = {}}, atual = "golf", base = 3}); t.ok("jogo antigo ganha a mota sem perder lugares", ga.meus.has("ktm") and ga.atual == "golf" and int(ga.meus.golf.motor) == 2 and ga.lugares() - ga.meus.size() == 0, "%d lugares, %d veiculos" % [ga.lugares(), ga.meus.size()])
	var g2 := Garagem.new(); g2.ler(JSON.parse_string(JSON.stringify(ga.guardar()))); t.ok("gravar e ler duas vezes nao acrescenta lugares", g2.lugares() == ga.lugares() and g2.meus.size() == ga.meus.size()); g2.ler({}); t.ok("jogo novo comeca com o carro e a mota", g2.atual == Garagem.INICIAL and g2.meus.size() == 2, g2.meus.keys())
	DirAccess.remove_absolute(p.JOGO % 3); p.transito.ligar(true)
func _lanca_aqui(v: float) -> void: c.linear_velocity = -c.global_basis.z * v; c.mudanca = 2
## imagens de uma volta na rua, para ver ou fazer um video: FILME="x1,z1,x2,z2,metros de avanco,segundos,camaras,hora,passos por imagem". Camaras, separadas por +: 0 a 3 sao as do jogo; frente, lado e tras acompanham a mota.
## Guarda em /tmp/filme_CAMARA/. Com SEM_3D=1 so desenha as imagens que guarda. HUD=1 mostra o painel
func filme() -> void:
	var a := OS.get_environment("FILME").split(","); var V := func(x: float, z: float) -> Vector3: return Vector3(x, m.altura(x, z), z)
	p.transito.ligar(false); p.hora = float(a[7]); t.olha = 3.0; p.carrega.visible = false; p.hud.modulate.a = float(OS.has_environment("HUD")); c.luz = 1 if p.hora > 19.5 or p.hora < 7 else 0
	var prc := CarroIA.medir(p.trab.rede.tracar(V.call(float(a[0]), float(a[1])), V.call(float(a[2]), float(a[3]))), 5.0, PackedFloat32Array([25.0]), 3.0); var s := float(a[4]); var i0: int = prc.acum.bsearch(s); var d: Vector3 = (prc.pts[i0 + 1] - prc.pts[i0]).normalized(); await t._carregado(prc.pts[i0]); c.repor(prc.pts[i0] + Vector3(0, .1, 0), atan2(-d.x, -d.z)); await _espera(60); if s > 5: c.linear_velocity = d * float(prc.vel[i0]) * .8; c.mudanca = 2
	var cams := a[6].split("+"); var cam := Camera3D.new(); p.add_child(cam); cam.fov = 42; var rumo := -c.global_basis.z; var k := 0; var i := 0; var pi := int(a[8])
	for n in cams: DirAccess.make_dir_recursive_absolute("/tmp/filme_%s" % n)
	if cams[0].is_valid_int(): p._cam(int(cams[0]), true)
	while k < int(float(a[5]) * 120) and s < prc.acum[-1] - 10:
		s = t._piloto(c, prc, s, .92); await t.get_tree().process_frame; k += 1; var fr := -c.global_basis.z; fr.y = 0; rumo = rumo.lerp(fr.normalized(), .03).normalized(); if k % pi: continue
		for n in cams if DisplayServer.get_name() != "headless" else PackedStringArray():
			(p.cam if n.is_valid_int() else cam).make_current()
			if n.is_valid_int() and cams.size() > 1: p._cam(int(n), true)
			if not n.is_valid_int(): var ld := rumo.cross(Vector3.UP); var o: Vector3 = {frente = rumo * 5.2 + ld * 1.0, lado = ld * 5.0 + rumo * 1.2, tras = -rumo * 4.2}[n] + Vector3(0, .95, 0); var pos := c.get_global_transform_interpolated().origin; cam.global_position = pos + o; cam.global_position.y = maxf(cam.global_position.y, m.altura(cam.global_position.x, cam.global_position.z) + .4); cam.look_at(pos + Vector3(0, .85, 0))
			t.get_viewport().disable_3d = false; await RenderingServer.frame_post_draw; k += 1; if cams.size() > 1: await RenderingServer.frame_post_draw; k += 1      # a primeira imagem ainda e a da camara anterior
			t.get_viewport().get_texture().get_image().save_jpg("/tmp/filme_%s/%04d.jpg" % [n, i], .92); t.get_viewport().disable_3d = true
		print("%d s %.0f %s v %.0f inc %.0f arfa %.0f" % [i, s, c.global_position.round(), c.vel * 3.6, graus(f.inclina), graus(f.arfa)]); i += 1
## com ecra: a mota na garagem, em /tmp/mota_garagem_*.jpg
func garagem() -> void:
	p.d.qualidade = 1; p.trab.dinheiro = 5000; p.gar.meus = {canidio = p.gar._novo(), golf = p.gar._novo(), ktm = p.gar._novo()}; t.get_viewport().disable_3d = false; var g: Dictionary = p.trab.missoes.garagens[0]; var l: Vector3 = g.paragens[0].p; await t._carregado(l); c.repor(l + Vector3(0, .1, 0), g.r); await _espera(8); p.abrir_local(g)
	for a in ["carros", "jantes"]:
		p.menus.aba = a; p.menus.mostrar("garagem"); if a == "jantes": p.menus._ver_jante(1, 0)
		for k in 14: await RenderingServer.frame_post_draw
		t.get_viewport().get_texture().get_image().save_jpg("/tmp/mota_garagem_%s.jpg" % a, .92)
## com ecra: quanto custa desenhar a mota, ao lado de dois carros, no mesmo sitio e com a mesma camara
func custo() -> void:
	p.transito.ligar(false); await _reta(); await t._carregado(c.global_position)
	for id in ["canidio", "leon", "ktm", "canidio", "ktm"]:
		p.gar.atual = id; p.atualizar_carro(); t.get_viewport().disable_3d = true; await t.passos(60); t.get_viewport().disable_3d = false; for k in 4: await RenderingServer.frame_post_draw
		var q := []; for k in 7: var u := Time.get_ticks_usec(); await RenderingServer.frame_post_draw; q.append((Time.get_ticks_usec() - u) / 1000.0)
		q.sort(); print("CUSTO %s: %.0f ms por imagem, %.2f Mtri, %d chamadas, %d MB de video" % [id, q[3], Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME), Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576])
