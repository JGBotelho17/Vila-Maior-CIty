extends RefCounted
## ligacao SENTIDO KMH: percorre a Rua Cavadinhas e a Rua do Mosteiro, em Sandim, que passam numa faixa colada ao mapa. SENTIDO 0 ou 1; sem argumentos so mede o caminho, o chao e os limites
const DE := Vector2(-3309, -772); const ATE := Vector2(-3499, -1199); const EMENDA := -3584.0
func correr(t, op) -> void:
	var p = t.principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.jogar(); var a := Vector3(DE.x, m.altura(DE.x, DE.y), DE.y); var b := Vector3(ATE.x, m.altura(ATE.x, ATE.y), ATE.y); var volta: bool = op.size() > 0 and int(op[0]) == 1
	var rt: PackedVector3Array = p.trab.rede.tracar(b if volta else a, a if volta else b); var L := Rede.comprimento(rt); t.ok("o GPS vai pela ligacao", L > 700 and L < 850, "%.0f m" % L)
	if rt.size() < 3: return
	if op.is_empty(): _chao(t, m, rt); return
	var kmh := float(op[1]) if op.size() > 1 else 40.0; var prc := CarroIA.medir(rt, 5.0, PackedFloat32Array([kmh / 3.6]), 3.0); var d: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-d.x, -d.z)); await t._carregado(c.global_position); await t.passos(120); c.reparar()
	var s := 2.0; var dt := 1 / 120.0; var tp := 0.0; var par := 0.0; var salto := 0.0; var onde := Vector3.ZERO; var emenda := 0.0; var ar := 0; var n := 0; var vm := 0.0; var baixo := 0.0; var passou := false; var limite := false
	while s < prc.acum[-1] - 20 and par < 8 and tp < 400:
		s = t._piloto(c, prc, s, 1.0); await t.passos(1); tp += dt; par = par + dt if c.vel < .5 else 0.0; n += 1; vm = maxf(vm, c.vel); var o := c.global_position; passou = passou or o.x < EMENDA - 30; limite = limite or p.aviso.text == "Limite do mapa"
		if tp > 1: var g := absf(c.acel_g.y); ar += int(c.rodas.all(func(r): return not r.toca)); baixo = maxf(baixo, m.altura(o.x, o.z) - o.y); emenda = maxf(emenda, g) if absf(o.x - EMENDA) < 6 else emenda; if g > salto: salto = g; onde = o.round()
	var fim: bool = s >= prc.acum[-1] - 20; t.ok("chega ao fim", fim and passou, "%.0f de %.0f m em %.0f s, ate %.0f km/h, em %s" % [s, prc.acum[-1], tp, vm * 3.6, c.global_position.round()])
	t.ok("sem saltos", salto < 1.5 and emenda < 1.0 and ar < 12, "vertical max %.2f g em %s; na emenda %.2f g; %d de %d passos no ar" % [salto, onde, emenda, ar, n]); t.ok("nao cai, nao bate e nao da limite do mapa", baixo < .5 and c.dano < .01 and not limite, "%.2f m abaixo do chao, dano %.2f" % [baixo, c.dano])
func _chao(t, m: Mundo, rt: PackedVector3Array) -> void:
	var pior := 0.0; var onde := Vector3.ZERO; var degrau := 0.0; var od := Vector3.ZERO; var mau := 0; var inc := 0.0; var n := 0
	for i in rt.size() - 1:
		var k := maxi(1, int(rt[i].distance_to(rt[i + 1]) / .5)); var ant := INF; var cp := (rt[i + 1] - rt[i]); var lado := Vector3(-cp.z, 0, cp.x).normalized()
		for j in k + 1:
			var q := rt[i].lerp(rt[i + 1], float(j) / k)
			for w in [-1.6, 0.0, 1.6]:
				var e: Vector3 = q + lado * w; var h := m.altura(e.x, e.z); n += 1; mau += int(m.superficie(e.x, e.z) == 0)
				if w == 0.0:
					if absf(h - q.y) > pior: pior = absf(h - q.y); onde = q.round()
					if ant != INF: inc = maxf(inc, absf(h - ant) / (cp.length() / k)); if absf(h - ant) > degrau: degrau = absf(h - ant); od = q.round()
					ant = h
	t.ok("o chao acompanha a rua", pior < .35, "ate %.2f m em %s" % [pior, onde]); t.ok("sem degraus", degrau < .15, "%.2f m em meio metro em %s, inclinacao ate %.0f %%" % [degrau, od, inc * 100]); t.ok("piso de estrada", mau < n * .02, "%d de %d pontos fora" % [mau, n])
	for q in [Vector2(-3674, -1028), Vector2(-3620, -1115), Vector2(-3584, -936)]: t.ok("dentro do mapa %s" % q, m.no_mapa(q.x, q.y, 12) and m.estrada_proxima(Vector3(q.x, m.altura(q.x, q.y), q.y), 8).has("i"))
	t.ok("fora da faixa nao ha mapa", not m.no_mapa(-3700, -600, 0) and not m.no_mapa(-3700, -1400, 0) and not m.no_mapa(-3850, -1000, 0))
