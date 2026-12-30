class_name Paisagem extends Control
## Ecra de carregamento: fim de tarde em Vila Maior, desenhado pelo jogo (sem imagens). Desenha-se uma vez e fica parado, para nao gastar nada enquanto o mapa entra.
var barra := ProgressBar.new()
func _init() -> void:
	set_anchors_and_offsets_preset(PRESET_FULL_RECT); var cx := VBoxContainer.new(); add_child(cx); cx.add_theme_constant_override("separation", 6); cx.add_child(Tema.titulo("VILA MAIOR CITY", 92)); cx.add_child(Tema.rot("A carregar Vila Maior…", 24, true)); barra.custom_minimum_size = Vector2(760, 8); barra.show_percentage = false; barra.add_theme_stylebox_override("background", Tema.caixa(Color(1, 1, 1, .18), 0, 0)); barra.add_theme_stylebox_override("fill", Tema.faixa(0, 0)); cx.add_child(barra)
	cx.add_child(Tema.rot("A primeira vez que abres uma versão nova pode demorar um ou dois minutos.", 17, false, Tema.SUAVE)); cx.anchor_top = 1; cx.anchor_bottom = 1; cx.offset_left = 96; cx.offset_right = 856; cx.offset_top = -270; cx.offset_bottom = -64; cx.grow_vertical = GROW_DIRECTION_BEGIN
## mancha com a borda alisada
func _pol(v: Array, cor: Color) -> void: draw_colored_polygon(PackedVector2Array(v), cor); draw_polyline(PackedVector2Array(v + v.slice(0, 2)), cor, 1.5, true)
## faixa de monte: ondas somadas, sempre iguais
func _monte(y: float, alt: float, f: float, cor: Color) -> void:
	var v := PackedVector2Array([Vector2(0, size.y)]); var n := 80
	for i in n + 1: var x := size.x * i / n; var u := x / size.y * f; v.append(Vector2(x, y - alt * (.55 * sin(u + f) + .3 * sin(u * 2.3 + 1.7) + .15 * sin(u * 5.1))))
	draw_polyline(v.slice(1), cor, 1.5, true); v.append(size); draw_colored_polygon(v, cor)
func _casa(x: float, y: float, w: float, h: float, u: float, cor: Color, luz: bool) -> void:
	draw_rect(Rect2(x, y - h, w, h + 40 * u), cor); _pol([Vector2(x - 8 * u, y - h), Vector2(x + w * .5, y - h - 34 * u), Vector2(x + w + 8 * u, y - h)], cor); draw_rect(Rect2(x + w * .72, y - h - 34 * u, 9 * u, 26 * u), cor)
	if luz: for k in 2: draw_rect(Rect2(x + w * (.22 + .36 * k), y - h * .72, 13 * u, 17 * u), Color(1, .80, .48, .9))
func _pinheiro(x: float, y: float, h: float, cor: Color) -> void:
	draw_rect(Rect2(x - h * .018, y - h, h * .036, h), cor); for k in 3: draw_circle(Vector2(x + (k - 1) * h * .15, y - h * (.93 + .07 * (k % 2))), h * .16, cor, true, -1, true)
func _draw() -> void:
	var W := size.x; var H := size.y; var u := H / 1080.0; var hz := H * .60; var ceu := [[0.0, Color(.10, .05, .22)], [.34, Color(.38, .11, .40)], [.62, Color(.86, .25, .47)], [.84, Color(1, .52, .38)], [1.0, Color(1, .76, .48)]]
	for i in 4: var y0: float = hz * ceu[i][0]; var y1: float = hz * ceu[i + 1][0]; draw_polygon(PackedVector2Array([Vector2(0, y0), Vector2(W, y0), Vector2(W, y1), Vector2(0, y1)]), PackedColorArray([ceu[i][1], ceu[i][1], ceu[i + 1][1], ceu[i + 1][1]]))
	draw_rect(Rect2(0, hz, W, H - hz), ceu[4][1]); var s := Vector2(W * .66, H * .46); for k in 5: draw_circle(s, (290 - k * 34) * u, Color(1, .74, .46, .07), true, -1, true)
	draw_circle(s, 128 * u, Color(1, .87, .62), true, -1, true)
	for n in [[.10, .20, 300, 9], [.17, .225, 210, 7], [.42, .13, 260, 8], [.78, .24, 340, 9], [.86, .265, 220, 6], [.55, .33, 280, 6]]: var q := Vector2(W * n[0], H * n[1]); draw_line(q, q + Vector2(n[2] * u, 0), Color(1, .62, .60, .30), n[3] * u, true)
	_monte(H * .60, 46 * u, 2.1, Color(.78, .27, .46)); _monte(H * .655, 40 * u, 3.0, Color(.50, .15, .39)); var e := Color(.27, .08, .28)
	# a aldeia: igreja com torre e casas
	var b := H * .73; var ix := W * .60; draw_rect(Rect2(ix, b - 150 * u, 150 * u, 190 * u), e); _pol([Vector2(ix - 8 * u, b - 150 * u), Vector2(ix + 75 * u, b - 214 * u), Vector2(ix + 158 * u, b - 150 * u)], e); var tx := ix - 58 * u; draw_rect(Rect2(tx, b - 268 * u, 62 * u, 310 * u), e); _pol([Vector2(tx - 6 * u, b - 268 * u), Vector2(tx + 31 * u, b - 340 * u), Vector2(tx + 68 * u, b - 268 * u)], e)
	draw_line(Vector2(tx + 31 * u, b - 372 * u), Vector2(tx + 31 * u, b - 336 * u), e, 4 * u); draw_line(Vector2(tx + 20 * u, b - 360 * u), Vector2(tx + 42 * u, b - 360 * u), e, 4 * u); draw_rect(Rect2(tx + 20 * u, b - 246 * u, 22 * u, 34 * u), Color(1, .72, .46)); draw_circle(Vector2(tx + 31 * u, b - 246 * u), 11 * u, Color(1, .72, .46), true, -1, true)
	for c in [[.03, 120, 66], [.11, 96, 84], [.19, 140, 60], [.29, 104, 78], [.38, 130, 70], [.47, 110, 92], [.71, 128, 74], [.79, 100, 98], [.87, 146, 66], [.955, 110, 84]]: _casa(W * c[0], b + 8 * u, c[1] * u, c[2] * u, u, e, int(c[2]) % 4 != 0)
	_monte(H * .755, 16 * u, 2.6, Color(.17, .055, .21)); for q in [[.245, 210], [.262, 170], [.915, 300], [.94, 250], [.90, 220]]: _pinheiro(W * q[0], H * .79, q[1] * u, Color(.17, .055, .21))
	var n := Color(.085, .035, .125); draw_rect(Rect2(0, H * .80, W, H * .2), n); _monte(H * .80, 7 * u, 1.3, n)
	# postes e fios
	var a := Vector2.INF
	for k in 5:
		var q := Vector2(W * (.02 + k * .245), H * (.555 - .012 * k)); draw_line(q, Vector2(q.x, H * .80), n, 8 * u, true); draw_line(q + Vector2(-34, 20) * u, q + Vector2(34, 20) * u, n, 6 * u, true)
		if a != Vector2.INF:
			for l in [-30, 30]: draw_polyline(PackedVector2Array(range(25).map(func(i): return a.lerp(q, i / 24.0) + Vector2(l * u, 20 * u + (170 + l * 1.6) * u * (i / 24.0) * (1 - i / 24.0)))), n, 2.2 * u, true)
		a = q
	draw_rect(Rect2(0, H * .862, W, H * .14), Color(.135, .058, .185)); draw_line(Vector2(0, H * .862), Vector2(W, H * .862), Color(.62, .22, .42, .55), 2 * u, true)
	_carro(Vector2(W * .77, H * .885), 1.28 * u)
## o carro, de lado, a contraluz
func _carro(o: Vector2, u: float) -> void:
	var c := Color(.035, .012, .06); var v := PackedVector2Array(); for q in [[-196, 0], [-200, -46], [-188, -66], [-152, -74], [-104, -118], [-84, -124], [38, -124], [62, -117], [118, -72], [178, -58], [198, -44], [202, 0]]: v.append(o + Vector2(q[0], q[1]) * u)
	draw_colored_polygon(v, c); v.append(v[0]); draw_polyline(v.slice(2, 11), Color(1, .52, .50), 3 * u, true)
	for q in [[[-134, -76], [-96, -112], [-32, -112], [-32, -76]], [[-20, -76], [-20, -112], [36, -112], [52, -106], [92, -76]]]: draw_colored_polygon(PackedVector2Array(q.map(func(x): return o + Vector2(x[0], x[1]) * u)), Color(.62, .22, .42))
	for x in [-124, 124]: draw_circle(o + Vector2(x, 0) * u, 40 * u, c, true, -1, true); draw_circle(o + Vector2(x, 0) * u, 24 * u, Color(.40, .20, .42), true, -1, true); draw_circle(o + Vector2(x, 0) * u, 9 * u, c, true, -1, true)
	draw_rect(Rect2(o + Vector2(186, -48) * u, Vector2(16, 13) * u), Color(1, .90, .66)); draw_rect(Rect2(o + Vector2(-201, -50) * u, Vector2(9, 18) * u), Color(1, .22, .30)); draw_colored_polygon(PackedVector2Array([o + Vector2(202, -46) * u, o + Vector2(520, -84) * u, o + Vector2(520, 34) * u, o + Vector2(202, -34) * u]), Color(1, .86, .60, .12))
