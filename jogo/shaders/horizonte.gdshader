shader_type spatial;
render_mode cull_back;
uniform sampler2D h_longe : filter_linear, repeat_disable;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform vec4 zonas[8]; uniform int quantas = 0;      // o quadrado e as faixas do mapa detalhado: canto e canto oposto
// metros ate ao limite do mapa: negativo la dentro
float fora(vec2 p) { float m = 1e6; for (int i = 0; i < quantas; i++) { vec2 d = max(zonas[i].xy - p, p - zonas[i].zw); m = min(m, max(d.x, d.y)); } return m; }
uniform float raio = 1400.0;      // ate aqui, a volta da camara, ha blocos detalhados
varying vec3 w; varying vec3 cam;
float h(vec2 p) { return texture(h_longe, ((p + 12000.0) / 125.0 + 0.5) / 193.0).r; }
void vertex() {
	w = VERTEX; cam = CAMERA_POSITION_WORLD; w.y = h(w.xz) - 6.0 - 14.0 * (1.0 - smoothstep(-248.0, 52.0, fora(w.xz))); VERTEX.y = w.y;
	vec2 e = vec2(125.0, 0.0); NORMAL = normalize(vec3(h(w.xz - e.xy) - h(w.xz + e.xy), 250.0, h(w.xz - e.yx) - h(w.xz + e.yx)));
}
void fragment() {
	if (fora(w.xz) < -8.0 && length(w.xz - cam.xz) < raio) discard;
	vec3 r = texture(ruido, w.xz / 2100.0).rgb, r2 = texture(ruido, w.xz / 420.0).rgb;
	vec3 a = mix(vec3(0.026, 0.040, 0.016), vec3(0.085, 0.095, 0.042), smoothstep(0.52, 0.62, r.r * 0.6 + r2.g * 0.4));
	a = mix(a, vec3(0.30, 0.22, 0.18), step(0.80, r2.b) * smoothstep(0.55, 0.7, r.g)); ALBEDO = a * (0.7 + 0.6 * r2.r); ROUGHNESS = 1.0; SPECULAR = 0.1;
}
