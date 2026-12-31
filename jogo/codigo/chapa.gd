class_name Chapa extends Node3D
## Chapa de matricula portuguesa: a imagem vazia (faixa azul, estrelas, P e moldura) vem de tools/build_matricula.py e as letras escrevem-se por cima.
## O telemovel desenha a mesma chapa com desenhar(), para se ver antes de guardar.
const TAM := Vector2(.52, .11); const ZONA := Rect2(.058, .012, .448, .086)      # em metros, a contar do canto de cima a esquerda: onde cabem as letras
const ALTO := .112      # tamanho da letra
const TINTA := Color(.025, .025, .03)
static var _mat: StandardMaterial3D; static var _malha: QuadMesh
var letras := Label3D.new(); var escala := 1.0

static func imagem() -> Texture2D: return load("res://texturas/matricula.png")
static func texto(t: String) -> String: return t.replace("-", "·")
static func _cabe(t: String, larg: float, tam: float) -> float: return minf(1.0, larg / maxf(Tema.letra(1).get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 96).x * tam / 96.0, .0001))
## centro da face da chapa no modelo, virado para fora, e a largura que ele lhe da
static func nova(centro: Vector3, fora: Vector3, larg: float) -> Chapa:
	if _mat == null:
		_mat = StandardMaterial3D.new(); _mat.albedo_texture = imagem(); _mat.albedo_color = Color(.86, .86, .86); _mat.roughness = .45; _mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR; _mat.alpha_scissor_threshold = .5; _mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		_malha = QuadMesh.new(); _malha.size = TAM
	var c := Chapa.new(); var x := Vector3.UP.cross(fora).normalized(); c.escala = larg / TAM.x; c.transform = Transform3D(Basis(x, fora.cross(x), fora).scaled_local(Vector3.ONE * c.escala), centro + fora * .002)
	var m := MeshInstance3D.new(); m.mesh = _malha; m.material_override = _mat; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; c.add_child(m)
	var l := c.letras; l.font = Tema.letra(1); l.font_size = 96; l.outline_size = 0; l.modulate = TINTA; l.shaded = true; l.double_sided = false; l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; l.position = Vector3(ZONA.get_center().x - TAM.x * .5, TAM.y * .5 - ZONA.get_center().y, .0015); c.add_child(l); return c
func escrever(t: String) -> void: letras.text = texto(t); letras.pixel_size = ALTO / 96.0 * _cabe(letras.text, ZONA.size.x, ALTO)
func largura() -> float: return letras.font.get_string_size(letras.text, HORIZONTAL_ALIGNMENT_LEFT, -1, 96).x * letras.pixel_size
## a mesma chapa num ecra, com a largura de r
static func desenhar(c: CanvasItem, r: Rect2, t: String) -> void:
	var k := r.size.x / TAM.x; c.draw_texture_rect(imagem(), Rect2(r.position, TAM * k), false); t = texto(t); var f := Tema.letra(1); var s := int(ALTO * k * _cabe(t, ZONA.size.x, ALTO)); var o := r.position + ZONA.get_center() * k
	c.draw_string(f, Vector2(o.x - f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, s).x * .5, o.y + (f.get_ascent(s) - f.get_descent(s)) * .5), t, HORIZONTAL_ALIGNMENT_LEFT, -1, s, TINTA)
