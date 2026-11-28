shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;

uniform sampler2D opening_mask : filter_linear, repeat_disable;
uniform float view_size;
uniform float route_strength = 1.0;
uniform bool cast_shadows = false;
varying vec3 ice_position;
varying vec3 ice_normal;

void vertex() {
	ice_position = VERTEX;
	ice_normal = NORMAL;
}

vec3 acoustic_relief(vec3 ice, vec3 position, vec3 normal) {
	float flank = smoothstep(0.28, 0.82, abs(normal.x));
	float edge = smoothstep(0.45, 0.92, abs(position.x));
	float relief = flank * edge;
	float rib = fract(position.y * 11.5 + position.x * 1.8 + position.z * 0.65);
	float bevel = smoothstep(0.13, 0.42, rib) * (1.0 - smoothstep(0.42, 0.65, rib));
	float seam = smoothstep(0.72, 0.85, rib) * (1.0 - smoothstep(0.85, 1.0, rib));
	ice *= 1.0 - 0.12 * seam * relief;
	return mix(ice, vec3(0.89, 0.96, 0.94), 0.25 * bevel * relief);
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
			ice = acoustic_relief(ice, ice_position, normalize(ice_normal));
		}
		float shadow = texture(opening_mask, section - vec2(0.008, 0.011)).r;
		float penumbra = texture(opening_mask, section - vec2(0.011, 0.016)).r;
		float shade = max(0.0, 0.65 * shadow + 0.35 * penumbra - opening);
		ice *= mix(vec3(1.0), vec3(0.62, 0.72, 0.80), shade);
	}
	vec3 wall = mix(ice, vec3(0.13, 0.24, 0.26), 0.54 + 0.16 * (1.0 - ceiling));
	if (cast_shadows) {
		float recess = smoothstep(0.05, 2.0, -ice_position.z);
		wall = mix(wall, vec3(0.34, 0.51, 0.54), 0.38);
		wall *= mix(vec3(1.0), vec3(0.76, 0.85, 0.89), recess);
	}
	ALBEDO = mix(ice, wall, opening * route_strength);
}
