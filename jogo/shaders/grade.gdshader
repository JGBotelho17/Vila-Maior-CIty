shader_type spatial;
render_mode cull_disabled;
void fragment() {
	if (COLOR.a < 0.75) {      // rede em losangos: ao longe passa a um veu, em vez de cintilar
		vec2 q = vec2(UV.x + UV.y, UV.x - UV.y) / 0.085; vec2 g = abs(fract(q) - 0.5); float f = max(fwidth(q.x), fwidth(q.y)); float e = 0.045 + f * 0.30;
		float v = f > 0.55 ? step(fract(52.98 * fract(dot(floor(FRAGCOORD.xy), vec2(0.0671, 0.00584)))), 0.26) : max(step(0.5 - e, g.x), step(0.5 - e, g.y));
		if (v < 0.5) discard; ALBEDO = pow(COLOR.rgb, vec3(2.2)); ROUGHNESS = 0.6; METALLIC = 0.2; NORMAL = normalize(NORMAL);
	} else { float w = max(fwidth(UV.x) * 0.7, 0.0); float b = step(abs(fract(UV.x / 0.12) - 0.5) * 0.12, 0.010 + w * 0.35) + step(0.94, UV.y) + step(UV.y, 0.07) * step(0.03, UV.y); if (b < 0.5) discard; ALBEDO = pow(COLOR.rgb, vec3(2.2)); ROUGHNESS = 0.5; METALLIC = 0.4;
	}
}
