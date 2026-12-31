class_name Tema
## Aspeto comum dos menus: por do sol sobre roxo escuro. Tudo sai de cores e degrades feitos uma vez e guardados: sem desfoques nem imagens.
const SUAVE := Color(.79, .75, .86); const REALCE := Color(1, .33, .58); const SOL := Color(1, .66, .38); const NOITE := Color(.060, .036, .105); const TINTA := Color(.11, .02, .09)
static func fonte(negrito := false) -> Font: return letra(2 if negrito else 0)
## letra de todos os ecras (Barlow Semi Condensed): 0 normal, 1 meia, 2 negrito
static var _l: Array = []
static func letra(peso := 1) -> Font:
	if _l.is_empty(): _l = ["Medium", "SemiBold", "Bold"].map(func(n): return load("res://tipos/BarlowSemiCondensed-%s.ttf" % n))
	return _l[peso]
## a Barlow e mais estreita e baixa do que a letra antiga: os mesmos numeros dao letras um pouco maiores
static func tam(s: int) -> int: return roundi(s * 1.12)
static func rot(t: String, s: int, negrito := false, c := Color(.97, .95, .98)) -> Label: var l := Label.new(); l.text = t; l.add_theme_font_override("font", fonte(negrito)); l.add_theme_font_size_override("font_size", tam(s)); l.add_theme_color_override("font_color", c); l.add_theme_color_override("font_shadow_color", Color(0, 0, 0, .55)); return l
static func caixa(c: Color, raio := 6, margem := 14) -> StyleBoxFlat: var b := StyleBoxFlat.new(); b.bg_color = c; b.set_corner_radius_all(raio); b.set_content_margin_all(margem); return b
## degrade de cores; de: de onde para onde, em fracoes da imagem
static func degrade(cs: Array, ps: Array, de := Vector2.ZERO, ate := Vector2.RIGHT) -> GradientTexture2D: var g := GradientTexture2D.new(); g.gradient = Gradient.new(); g.gradient.colors = PackedColorArray(cs); g.gradient.offsets = PackedFloat32Array(ps); g.fill_from = de; g.fill_to = ate; g.width = 1024 if de.y == ate.y else 4; g.height = 4 if de.y == ate.y else 256; return g
## faixa cor-de-rosa a laranja: o que esta escolhido
static var _f := {}
static func faixa(luz := 0.0, margem := 11) -> StyleBoxTexture:
	var k := "%.2f %d" % [luz, margem]
	if not _f.has(k): var b := StyleBoxTexture.new(); b.texture = degrade([REALCE.lightened(luz) if luz >= 0 else REALCE.darkened(-luz), SOL.lightened(luz) if luz >= 0 else SOL.darkened(-luz)], [0, 1]); b.set_content_margin_all(margem); _f[k] = b
	return _f[k]
## titulo com o degrade na vertical, da altura da letra
static var _s: Shader
static func titulo(t: String, s: int) -> Label:
	if _s == null: _s = Shader.new(); _s.code = "shader_type canvas_item; uniform vec4 a : source_color; uniform vec4 b : source_color; uniform float h; varying float y; void vertex() { y = VERTEX.y / h; } void fragment() { COLOR.rgb = mix(a, b, smoothstep(.32, .86, y)).rgb; }"
	var l := rot(t, s, true); l.remove_theme_color_override("font_shadow_color"); var m := ShaderMaterial.new(); m.shader = _s; m.set_shader_parameter("a", Color(1, .80, .52)); m.set_shader_parameter("b", REALCE); m.set_shader_parameter("h", letra(2).get_height(tam(s))); l.material = m; return l
static func criar() -> Theme:
	var t := Theme.new(); t.default_font = letra(1); t.default_font_size = 20; var foco := caixa(Color(1, 1, 1, .06), 4, 11); foco.border_color = Color.WHITE; foco.set_border_width_all(2)
	for k in ["Button", "OptionButton"]:
		for e in [["normal", Color(.80, .66, 1, .085)], ["hover", Color(.86, .74, 1, .20)], ["disabled", Color(.80, .66, 1, .035)]]: t.set_stylebox(e[0], k, caixa(e[1], 4, 11))
		t.set_stylebox("pressed", k, faixa()); t.set_stylebox("hover_pressed", k, faixa(.12)); t.set_stylebox("focus", k, foco); t.set_color("font_disabled_color", k, Color(1, 1, 1, .3))
		for e in ["font_pressed_color", "font_hover_pressed_color"]: t.set_color(e, k, TINTA)
	# reguas e barras de rolar
	var trilho := caixa(Color(1, 1, 1, .16), 3, 0); trilho.content_margin_top = 3; trilho.content_margin_bottom = 3; t.set_stylebox("slider", "HSlider", trilho)
	for e in ["grabber_area", "grabber_area_highlight"]: var c := caixa(REALCE, 3, 0); c.content_margin_top = 3; c.content_margin_bottom = 3; t.set_stylebox(e, "HSlider", c)
	var bola := degrade([Color.WHITE, Color.WHITE, Color(1, 1, 1, 0)], [0, .86, 1], Vector2(.5, .5), Vector2(1, .5)); bola.fill = GradientTexture2D.FILL_RADIAL; bola.width = 22; bola.height = 22
	for e in ["grabber", "grabber_highlight"]: t.set_icon(e, "HSlider", bola)
	t.set_stylebox("scroll", "VScrollBar", caixa(Color(1, 1, 1, .06), 3, 3))
	for e in [["grabber", Color(1, 1, 1, .28)], ["grabber_highlight", Color(1, 1, 1, .45)], ["grabber_pressed", REALCE]]: t.set_stylebox(e[0], "VScrollBar", caixa(e[1], 3, 3))
	return t
