class_name Lombas extends RefCounted
## Lombas de pedra: a parte de cima, abaulada e curta. O terreno sao triangulos de 2 m e o carro le-o em media, por isso uma lomba feita so no terreno (tools/lobao_centro.py) passa
## por uma subida suave. Esta altura soma-se a do terreno, sem media, por baixo de cada roda: sente-se a pancada de cada eixo. Desenha-se aqui a mesma forma, por cima das lajes do mapa.
const LISTA := [      # centro, direcao da pedra (de berma a berma) e meia largura
	[Vector2(-1818.75, 2563.65), Vector2(.7951, .6064), 5.2],
	[Vector2(-2038.85, 2667.95), Vector2(.3534, .9355), 3.4]]
const ALTO := .08; const MEIA := .75      # altura a somar e metade do comprimento, em metros

## quanto a pedra sobe acima do terreno neste ponto
static func em(x: float, z: float) -> float:
	for l in LISTA:
		var dx: float = x - l[0].x; var dz: float = z - l[0].y
		if absf(dx) > 7 or absf(dz) > 7: continue
		var u := absf(dz * l[1].x - dx * l[1].y)
		if u < MEIA: return perfil(u) * clampf((float(l[2]) - absf(dx * l[1].x + dz * l[1].y)) / .4, 0, 1)
	return 0.0
static func perfil(u: float) -> float: var c := cos(u / MEIA * PI * .5); return ALTO * c * c

static func desenhar(m: Mundo) -> void:
	for l in LISTA:
		if not m.no_mapa(l[0].x, l[0].y, 10): continue
		var t: Vector2 = l[1]; var w: float = l[2]; var nn := Vector2(-t.y, t.x); var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var k := ceili(w / .6)
		for i in range(-k, k):
			for j in 12:       # duas fiadas de lajes com juntas escuras, como as do mapa
				var u0 := -MEIA + MEIA * j / 6.0; var u1 := u0 + MEIA / 6.0; var e: float = [.60, .55, .57, .52][posmod(i * 3 + (1 if j > 5 else -1), 4)]
				for q in [[i * .6, i * .6 + .58, e], [i * .6 + .58, i * .6 + .6, .30]]:
					var f: float = q[2] * (.6 if j == 5 else 1.0); st.set_color(Color(f, f * .985, f * .94, 0)); var p := []
					for s in [[q[0], u0], [q[1], u0], [q[1], u1], [q[0], u1]]:
						var a: float = clampf(s[0], -w, w); var c: Vector2 = l[0] + t * a + nn * float(s[1]); p.append(Vector3(c.x - l[0].x, m.altura(c.x, c.y) + .045 + em(c.x, c.y), c.y - l[0].y))
					var nm: Vector3 = (p[2] - p[0]).cross(p[1] - p[0])
					if nm.length() < .00001: continue
					nm = nm.normalized(); var ordem := [0, 1, 2, 0, 2, 3]
					if nm.y < 0: nm = -nm; ordem = [0, 2, 1, 0, 3, 2]
					for o in ordem: st.set_normal(nm); st.add_vertex(p[o])
		var mi := MeshInstance3D.new(); mi.mesh = st.commit(); mi.material_override = m.mats.detalhe; mi.position = Vector3(l[0].x, 0, l[0].y); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.visibility_range_end = 300; m.add_child(mi)
