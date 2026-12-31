class_name FichaPausa extends Control
## Canto direito dos menus: na pausa, como vai o jogo (dia, dinheiro, nivel, carro, percurso); em todos, as teclas em baixo.
## So se desenha quando o menu muda de pagina.
const LARG := 460.0
var p; var pagina := ""
func _init() -> void: mouse_filter = MOUSE_FILTER_IGNORE
func por(q: String) -> void: pagina = q; queue_redraw()
func _tx(q: Vector2, t: String, s: int, cor := Color.WHITE, peso := 1, dir := false, larg := -1.0) -> void:
	var f := Tema.letra(peso); if dir: q.x -= f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x
	draw_string(f, q, t, HORIZONTAL_ALIGNMENT_LEFT, larg, s, cor)
func _draw() -> void:
	if p == null or pagina == "" or pagina == "garagem": return
	_teclas(); if pagina == "raiz" and not p.menus.inicio: _estado()
func _teclas() -> void:
	var x := size.x - 40; var y := size.y - 66
	for k in [["Esc", "Voltar"], ["Enter", "Escolher"], ["↑ ↓", "Mudar"]]:
		if k[0] == "Esc" and pagina == "raiz" and p.menus.inicio: continue
		_tx(Vector2(x, y), k[1], 18, Tema.SUAVE, 1, true); x -= Tema.letra(1).get_string_size(k[1], HORIZONTAL_ALIGNMENT_LEFT, -1, 18).x + 10; var w := maxf(Tema.letra(2).get_string_size(k[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x + 16, 30)
		draw_style_box(Tema.caixa(Color(Tema.NOITE, .8), 4, 0), Rect2(x - w, y - 20, w, 27)); _tx(Vector2(x - 8 - (w - 16 - Tema.letra(2).get_string_size(k[0], HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x) * .5, y - 1), k[0], 16, Color.WHITE, 2, true); x -= w + 26
func _estado() -> void:
	var tr: Trabalhos = p.trab; var c: Carro = p.carro; var ls := [["Carro", Garagem.ficha(p.gar.atual).n], ["Distância feita", "%.0f km" % (c.dist / 1000)], ["Combustível", "%.0f L" % c.comb], ["Danos", "%d %%" % roundi(clampf(c.dano, 0, 1) * 100)]]
	if tr.ativo.size(): ls.append(["Em curso", tr.ativo.titulo])
	elif tr.destino != Vector3.INF: ls.append(["Destino", tr.destino_nome])
	var sr := 0.0 if p.rua.text != "" else -26.0; var h := 214.0 + sr + ls.size() * 40      # numa rua sem nome a linha da rua desaparece
	var o := Vector2(size.x - LARG - 40, 64); draw_style_box(Tema.caixa(Color(Tema.NOITE, .84), 4, 0), Rect2(o, Vector2(LARG, h))); draw_style_box(Tema.faixa(0, 0), Rect2(o, Vector2(LARG, 5))); o.x += 28; var W := LARG - 56
	_tx(o + Vector2(0, 62), "%02d:%02d" % [int(p.hora), int(fmod(p.hora, 1) * 60)], 46, Color.WHITE, 2); _tx(o + Vector2(W, 62), "Dia %d" % tr.dia, 24, Tema.SUAVE, 1, true)
	_tx(o + Vector2(0, 92), p.rua.text, 19, Tema.SUAVE, 0, false, W); o.y += sr; _tx(o + Vector2(0, 142), Trabalhos.eur(tr.dinheiro), 38, Color(.62, .96, .68), 2); _tx(o + Vector2(W, 142), "Nível %d" % p.gar.nivel(), 24, Color.WHITE, 2, true)
	draw_rect(Rect2(o + Vector2(0, 160), Vector2(W, 6)), Color(1, 1, 1, .16)); draw_rect(Rect2(o + Vector2(0, 160), Vector2(W * clampf(p.gar.progresso(), 0, 1), 6)), Tema.REALCE); var y := 206.0
	for l in ls:
		var t: String = l[1]
		while t.length() > 4 and Tema.letra(1).get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 20).x > W - 130: t = t.trim_suffix("…").left(-1) + "…"
		_tx(o + Vector2(0, y), l[0], 19, Tema.SUAVE, 0); _tx(o + Vector2(W, y), t, 20, Color.WHITE, 1, true); y += 40
