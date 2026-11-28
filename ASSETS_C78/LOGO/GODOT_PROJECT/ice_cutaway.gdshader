shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;

uniform sampler2D opening_mask : filter_linear, repeat_disable;
uniform float view_size;
uniform float route_strength = 1.0;
uniform bool cast_shadows = false;
varying vec3 ice_position;

void vertex() {
	ice_position = VERTEX;
}

vec3 acoustic_wedges(vec3 ice, vec2 p, vec2 center, vec2 size, float shear) {
	vec2 local = p - center;
	local.x -= local.y * shear;
	vec2 uv = local / size + 0.5;
	vec2 edge = abs(2.0 * uv - 1.0);
	float panel = 1.0 - smoothstep(0.94, 1.0, max(edge.x, edge.y));
	vec2 grid = uv * vec2(5.0, 6.0);
	vec2 cell = fract(grid);
	vec2 seam = 1.0 - smoothstep(vec2(0.03), vec2(0.10), min(cell, 1.0 - cell));
	float crosswise = mod(floor(grid.x) + floor(grid.y), 2.0);
	float wedge = mix(cell.x, cell.y, crosswise);
	float light = mix(1.14, 0.70, smoothstep(0.42, 0.58, wedge));
	light *= 1.0 - 0.22 * max(seam.x, seam.y);
	return mix(ice, ice * light, panel * 0.80);
}

void fragment() {
	vec2 section = vec2(ice_position.x, -ice_position.y) / view_size + vec2(0.5);
	float opening = texture(opening_mask, section).r;
	if (route_strength == 1.0 && opening > 0.5 && ice_position.z > 0.0) {
		discard;
	}
	float ceiling = texture(opening_mask, section - vec2(0.0, 0.007)).r;
	float bevel = max(0.0, ceiling - opening);
	vec3 ice = mix(COLOR.rgb, vec3(0.92, 0.98, 0.91), bevel * 0.24 * route_strength);
	if (cast_shadows) {
		if (ice_position.z > 0.0) {
			vec2 pixel = section * 500.0;
			ice = acoustic_wedges(ice, pixel, vec2(280.0, 173.0), vec2(35.0, 43.0), 0.36);
			ice = acoustic_wedges(ice, pixel, vec2(171.0, 326.0), vec2(46.0, 51.0), 0.20);
		}
		float shadow = texture(opening_mask, section - vec2(0.008, 0.011)).r;
		float penumbra = texture(opening_mask, section - vec2(0.011, 0.016)).r;
		float shade = max(0.0, 0.65 * shadow + 0.35 * penumbra - opening);
		ice *= mix(vec3(1.0), vec3(0.62, 0.72, 0.80), shade);
	}
	vec3 wall = mix(ice, vec3(0.13, 0.24, 0.26), 0.54 + 0.16 * (1.0 - ceiling));
	if (cast_shadows) {
		float recess = smoothstep(0.05, 2.0, -ice_position.z);
		wall *= mix(vec3(1.0), vec3(0.48, 0.63, 0.72), recess);
	}
	ALBEDO = mix(ice, wall, opening * route_strength);
}
