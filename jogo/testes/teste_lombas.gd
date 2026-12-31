extends RefCounted
## lombas: as duas lombas da Rua de Sao Tiago, em Lobao. Mede a altura (terreno mais pedra) na faixa de rodagem e passa nelas nos dois sentidos a 20, 30, 50 e 80 km/h
const LOMBAS := {"n.o 2010": Vector2(-1818.7, 2563.2), "n.o 1764": Vector2(-2038.8, 2668.0)}
func correr(t, _op) -> void:
	var p = t.principal; var c: Carro = p.carro; var m: Mundo = p.mundo; p.transito.ligar(false); p.jogar(); c.auto = true
	for nome in LOMBAS:
		var o: Vector2 = LOMBAS[nome]; var e := m.estrada_proxima(Vector3(o.x, m.altura(o.x, o.y), o.y)); var d: Vector3 = Vector3(e.dir.x, 0, e.dir.z).normalized(); var lado := Vector3(-d.z, 0, d.x); var alt := []
		for w in [-1.6, 0.0, 1.6]:       # altura acima da linha entre 5 m antes e 5 m depois
			var topo := 0.0; var q: Vector3 = Vector3(e.p.x, 0, e.p.z) + lado * w; var a: Vector3 = q - d * 5; var b: Vector3 = q + d * 5; var ha := m.altura(a.x, a.z); var hb := m.altura(b.x, b.z)
			for k in 41: var r: Vector3 = a.lerp(b, k / 40.0); topo = maxf(topo, m.altura(r.x, r.z) + Lombas.em(r.x, r.z) - lerpf(ha, hb, k / 40.0))
			alt.append(snappedf(topo * 100, .1))
		t.ok("%s: entre 18 e 24 cm em toda a largura" % nome, alt.min() > 18 and alt.max() < 24, "%s cm" % str(alt))
		for sen in [1, -1]:
			for kmh in [20, 30, 50, 80]:
				var g: Vector3 = d * sen; var ini: Vector3 = Vector3(e.p.x, 0, e.p.z) - g * 45; var fim: Vector3 = Vector3(e.p.x, 0, e.p.z) + g * 45; var i0 := m.estrada_proxima(Vector3(ini.x, m.altura(ini.x, ini.z), ini.z)); var i1 := m.estrada_proxima(Vector3(fim.x, m.altura(fim.x, fim.z), fim.z)); var rt: PackedVector3Array = p.trab.rede.tracar(i0.p, i1.p)
				if rt.size() < 3: t.ok("%s: caminho" % nome, false); continue
				var prc := CarroIA.medir(rt, 3.0, PackedFloat32Array([kmh / 3.6]), 3.0); var u: Vector3 = (prc.pts[1] - prc.pts[0]).normalized(); c.reparar(); c.repor(prc.pts[0] + Vector3(0, .3, 0), atan2(-u.x, -u.z)); await t._carregado(prc.pts[0]); await t.passos(90); c.linear_velocity = u * kmh / 3.6
				var s := 0.0; var tp := 0.0; var na := 0.0; var fora := 0.0; var ar := 0; var vp := 0.0; var ab0: int = p.efeitos.abanos
				while s < prc.acum[-1] - 12 and tp < 40:
					s = t._piloto(c, prc, s, 1.0); await t.passos(1); tp += 1 / 120.0; var q := c.global_position; var dist := Vector2(q.x - e.p.x, q.z - e.p.z).length()
					if tp < .7: continue
					if dist < 6: na = maxf(na, absf(c.acel_g.y)); vp = maxf(vp, c.vel)
					elif dist > 12: fora = maxf(fora, absf(c.acel_g.y))
					ar += int(c.rodas.all(func(r): return not r.toca))
				t.ok("%s, sentido %d a %d km/h: sente-se e passa sem estragos" % [nome, sen, kmh], s >= prc.acum[-1] - 12 and na > (.18 if kmh == 20 else .22) and na > fora * 1.4 and p.efeitos.abanos - ab0 == 2 and na < 2.5 and ar < 30 and c.dano < .01 and c.global_transform.basis.y.y > .9, "%.2f g na lomba a %.0f km/h, %.2f g no resto, %d passos no ar, dano %.2f, %d abanos" % [na, vp * 3.6, fora, ar, c.dano, p.efeitos.abanos - ab0])
