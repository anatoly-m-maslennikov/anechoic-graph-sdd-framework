extends Node3D

const BACKDROP = preload("res://wind_and_water.gdshader")
const CUTAWAY = preload("res://ice_cutaway.gdshader")
const VIEW_SIZE := 6.4
const SECTION_RESOLUTION := 1000
const SIDES := 15
const ICE_WIDTH := 0.876
const ICE_DEPTH := 2.0
const FIGURE_HEAD := Vector3(0, 0.35, 0)
const ICON_FIGURE_SCALE := 2.0
const FIGURE_SPACING := 0.29
const FOAM_DENSITY := 4
const STORM_BOTTOM := 126.0 + 500.0 / 3.0
const STORM_HEIGHT_SCALE := 0.8
const ROUTE_TOP := 1.79
const ROUTE_BOTTOM := -2.62
const ARCH_SEGMENTS := 20
const PRISM := [
	Color("#6654af"), Color("#3e6abb"), Color("#3baebf"), Color("#8ed8bb"),
	Color("#b3d98e"), Color("#dce27d"), Color("#f9d863"), Color("#f9c848"),
]
# Height, horizontal radius, depth radius, and horizontal center.
const PROFILE := [
	Vector4(1.92, 0.47, 0.22, 0.00),
	Vector4(1.62, 0.58, 0.43, 0.10),
	Vector4(1.11, 0.98, 0.70, -0.22),
	Vector4(0.55, 1.40, 0.92, -0.27),
	Vector4(0.00, 1.69, 1.11, -0.22),
	Vector4(-0.56, 1.80, 1.28, -0.08),
	Vector4(-1.18, 1.91, 1.37, 0.29),
	Vector4(-1.83, 1.47, 1.10, 0.39),
	Vector4(-2.40, 0.84, 0.64, 0.14),
	Vector4(-2.85, 0.055, 0.075, -0.05),
]

# Artwork coordinates and the slope of the waterline at each point.
const WATERLINE := [
	Vector3(0, 254, -0.45), Vector3(15, 241, 0.0),
	Vector3(31, 247, 0.75), Vector3(44, 252, 0.0),
	Vector3(57, 231, -2.40), Vector3(72, 210, -0.42),
	Vector3(83, 208, 0.0), Vector3(94, 212, 0.85),
	Vector3(106, 237, 0.96), Vector3(111, 241, 0.0),
	Vector3(121, 233, -0.40), Vector3(130, 232, 0.0),
	Vector3(149, 249, 0.76), Vector3(214, 259, 0.0),
	Vector3(324, 254, -0.15), Vector3(351, 248, -0.40),
	Vector3(364, 226, -0.88), Vector3(373, 224, 0.0),
	Vector3(387, 234, 0.85), Vector3(393, 237, 0.0),
	Vector3(404, 222, -2.06), Vector3(418, 202, -0.58),
	Vector3(430, 199, 0.0), Vector3(447, 203, 0.46),
	Vector3(467, 217, 0.79), Vector3(487, 236, 0.83),
	Vector3(500, 244, 0.50),
]

var ice_profile := PROFILE.duplicate()
@export var favicon_mode := false
@export var favicon_presentation := false
@export var storm_waves: Texture2D

func _ready() -> void:
	var arguments := OS.get_cmdline_user_args()
	var icon := favicon_mode or arguments.has("--icon")
	var figure_scale := ICON_FIGURE_SCALE if icon else 1.0
	if icon:
		ice_profile[0] = Vector4(1.92, 0.92, 0.46, 0.00)
		ice_profile[1] = Vector4(1.62, 0.96, 0.59, -0.04)
		for index in range(2, ice_profile.size() - 1):
			var section: Vector4 = ice_profile[index]
			section.y *= 1.34
			ice_profile[index] = section
	_build_view(figure_scale, icon)
	var ice := _build_ice(icon)
	ice.set_shader_parameter("opening_mask", _build_path(icon))
	ice.set_shader_parameter("route_strength", 0.16 if icon else 1.0)
	var figure_size := Vector3.ONE * figure_scale
	if favicon_presentation:
		figure_size = Vector3(1.08, 1.75, 1.0)
	for index in range(-1, 2):
		_build_summit_figure(figure_size, icon or favicon_presentation, index)
	if not favicon_presentation:
		_build_title(icon)
	var export_index := arguments.find("--render")
	if export_index >= 0:
		if export_index + 1 >= arguments.size():
			push_error("--render requires an output PNG path.")
			get_tree().quit(1)
		else:
			_save_png(arguments[export_index + 1])

func _build_view(figure_scale: float, icon: bool) -> void:
	var camera := Camera3D.new()
	camera.name = "ProfileCamera"
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = VIEW_SIZE
	camera.position = Vector3(0, 0, 12)
	add_child(camera)
	camera.look_at(Vector3.ZERO)
	camera.make_current()

	var background := QuadMesh.new()
	background.size = Vector2.ONE * (VIEW_SIZE + 0.02)
	var shader := ShaderMaterial.new()
	shader.shader = BACKDROP
	var figure_head := _summit() + FIGURE_HEAD * figure_scale
	var wind_origin := Vector2(figure_head.x, -figure_head.y) / VIEW_SIZE + Vector2(0.5, 0.5)
	shader.set_shader_parameter("wind_origin", wind_origin)
	shader.set_shader_parameter("show_technology", not icon)
	var waterline: Curve
	if storm_waves != null and not icon:
		var image := storm_waves.get_image()
		var height := 500.0 * image.get_height() / image.get_width() * STORM_HEIGHT_SCALE
		var layout := Vector2(STORM_BOTTOM - height, height)
		shader.set_shader_parameter("use_storm_texture", true)
		shader.set_shader_parameter("storm_waves", storm_waves)
		shader.set_shader_parameter("storm_layout", layout)
		var noise := FastNoiseLite.new()
		noise.seed = 341
		noise.frequency = 0.065
		var noise_map := ImageTexture.create_from_image(noise.get_seamless_image(128, 128))
		shader.set_shader_parameter("water_noise_map", noise_map)
		waterline = _trace_storm_crest(image, layout)
	else:
		waterline = _build_waterline()
	var profile_texture := CurveTexture.new()
	profile_texture.width = 512
	profile_texture.curve = waterline
	shader.set_shader_parameter("waterline", profile_texture)
	var panel := MeshInstance3D.new()
	panel.name = "AnalogSkyDigitalWater"
	panel.mesh = background
	panel.material_override = shader
	panel.position.z = -7.0
	add_child(panel)
	_build_water_text(icon, waterline)

func _build_waterline() -> Curve:
	var waterline := Curve.new()
	waterline.bake_resolution = 512
	for knot: Vector3 in WATERLINE:
		waterline.add_point(Vector2(knot.x, knot.y) / 500.0, knot.z, knot.z)
	return waterline

func _trace_storm_crest(image: Image, layout: Vector2) -> Curve:
	# Trace the solid wave, below the thinner spray, for the letter foam.
	var waterline := Curve.new()
	waterline.bake_resolution = 512
	var last_row := image.get_height() - 1
	for x in range(0, 501, 5):
		var column := roundi(float(x) * (image.get_width() - 1) / 500.0)
		var surface := 244.0
		for row in range(0, last_row - 14, 5):
			var first := image.get_pixel(column, row).a
			var second := image.get_pixel(column, row + 14).a
			if minf(first, second) >= 0.82:
				surface = layout.x + float(row) * layout.y / last_row
				break
		waterline.add_point(Vector2(x, surface) / 500.0, 0.0, 0.0,
			Curve.TANGENT_LINEAR, Curve.TANGENT_LINEAR)
	return waterline

func _build_water_text(icon: bool, waterline: Curve) -> void:
	var font := SystemFont.new()
	font.font_names = PackedStringArray(["Menlo", "DejaVu Sans Mono", "monospace"])
	_build_letter_foam(waterline, storm_waves != null and not icon)

	if icon:
		return

	_water_label(font, "def idea(): ...", Vector2(59, 286), 11, Color("#c7edba"))
	_water_label(font, "record Idea() {}", Vector2(59, 301), 11, Color("#c6e6f0"))
	_water_label(font, "let n: number\n    = 1;", Vector2(444, 294), 11, Color("#b4daf4"))
	_water_label(font, "int n = 1;", Vector2(59, 324), 11, Color("#9edccf"))
	_water_label(font, "let mut n = 1;", Vector2(446, 324), 11, Color("#9edccf"))
	_water_label(font, "MOV AX, 1\nADD AX, BX", Vector2(55, 350), 11, Color("#e1c78a"))
	_water_label(font, "DEC CX\nJNZ .loop", Vector2(446, 350), 11, Color("#e1c78a"))

func _build_letter_foam(waterline: Curve, textured: bool) -> void:
	var word_sets := [
		["an", "cho", "ic", "air", "sea", "ice", "go", "up"],
		["νε", "ρο", "μα", "ναι", "γη", "φως"],
		["мы", "да", "лёд", "мир", "эхо", "во", "ла"],
		["うみ", "なみ", "そら", "おと", "みず", "かぜ"],
		["في", "من", "ماء", "بحر", "صوت"],
		["जल", "मन", "नभ", "घर", "कल", "लय"],
	]
	var families := [
		["Avenir Next", "DejaVu Sans"], ["Georgia", "DejaVu Serif"],
		["Menlo", "DejaVu Sans Mono"], ["Hiragino Sans", "Noto Sans CJK JP"],
		["Geeza Pro", "Noto Sans Arabic"], ["Kohinoor Devanagari", "Noto Sans Devanagari"],
	]
	var fonts: Array[SystemFont] = []
	for names: Array in families:
		var font := SystemFont.new()
		font.font_names = PackedStringArray(names)
		font.font_weight = 700
		fonts.append(font)
	var foam_inks := [
		Color("#fffaf1"), Color("#edf8fb"), Color("#f6f4f9"),
	]
	var rng := RandomNumberGenerator.new()
	rng.seed = 259
	var word_count := 0
	for sample in range(146):
		var x := (500.0 / 146.0) * (sample + rng.randf_range(0.16, 0.84))
		var surface := waterline.sample_baked(x / 500.0) * 500.0
		var crest := 1.0 - smoothstep(203.0, 249.0, surface)
		var count := floori(lerpf(0.36, 3.20, crest) + rng.randf())
		var spread := 0.40 + 0.14 * sin(x * 0.049)
		spread += 0.09 * sin(x * 0.118 + 0.8)
		for index in range(count * FOAM_DENSITY):
			var spray := rng.randf() < crest * 0.19
			var depth := rng.randf_range(0.5, 11.0) + float(index) * (6.0 / FOAM_DENSITY)
			if spray:
				depth = -rng.randf_range(2.0, 15.0 + 8.0 * crest)
			elif textured:
				depth += float(index) * 0.62
			depth *= spread
			# Wind carries spray away from the leading edge.
			var jitter := rng.randf_range(-4.0, 4.0)
			var drift := jitter - absf(depth) * 0.58
			var size := rng.randi_range(4, 7) if spray else rng.randi_range(6, 11)
			var accent := index % FOAM_DENSITY == 0
			if textured:
				size = size + 3 if accent else maxi(5, size - 2)
			var ink: Color = foam_inks[rng.randi_range(0, foam_inks.size() - 1)]
			var fade := 1.0 - smoothstep(4.0, 25.0, absf(depth))
			ink.a = rng.randf_range(0.63, 0.98) * lerpf(0.56, 1.0, fade)
			if textured:
				ink.a = lerpf(0.55 if accent else 0.30, 1.0, ink.a)
			var script_index := rng.randi_range(0, word_sets.size() - 1)
			var words: Array = word_sets[script_index]
			var word: String = words[rng.randi_range(0, words.size() - 1)]
			var twist := 0.62 if spray else 0.24
			var tilt := rng.randf_range(-twist, twist)
			# Leave space for the wider text without reshuffling the foam.
			if (sample + index) % 8 != 0:
				continue
			word_count += 1
			var above_crest := word_count % 5 == 0
			var stack_row := floori(float(index) / FOAM_DENSITY)
			if above_crest:
				depth = -clampf(absf(depth), 4.0, 12.0)
			else:
				depth = 1.0 + 4.6 * stack_row + 0.34 * absf(depth)
			var letter_x := x + clampf(drift, -2.4, 2.4) + 1.5 * (stack_row % 2)
			var letter_surface := waterline.sample_baked(letter_x / 500.0)
			var slope := 250.0 * (
				waterline.sample_baked((letter_x + 1.0) / 500.0)
				- waterline.sample_baked((letter_x - 1.0) / 500.0))
			var pixel := Vector2(letter_x, letter_surface * 500.0 + depth)
			var letter := _water_label(fonts[script_index], word, pixel, size * 3, ink)
			letter.rotation.z = -atan(slope) + tilt
			letter.scale = Vector3.ONE * (1.125 / remap(jitter, -4.0, 4.0, 3.0, 5.0))
			letter.outline_size = 8 if above_crest else 5
			letter.outline_modulate = Color(0.09, 0.24, 0.25, ink.a * 0.90)
			letter.render_priority = 8 if above_crest else 6 - 2 * stack_row
			letter.outline_render_priority = letter.render_priority - 1

func _water_label(font: Font, copy: String, pixel: Vector2, size: int, ink: Color) -> Label3D:
	var label := Label3D.new()
	label.font = font
	label.font_size = size
	label.outline_size = 0
	label.pixel_size = VIEW_SIZE / 500.0
	label.modulate = ink
	label.text = copy
	label.position = Vector3(pixel.x - 250.0, 250.0 - pixel.y, 0.0) * label.pixel_size
	label.position.z = -6.9
	add_child(label)
	return label

func _build_ice(icon: bool) -> ShaderMaterial:
	var rings: Array[PackedVector3Array] = []
	var rng := RandomNumberGenerator.new()
	rng.seed = 893
	var depth_scale := 1.0 if icon else ICE_DEPTH
	for level in range(ice_profile.size()):
		var profile: Vector4 = ice_profile[level]
		var ring := PackedVector3Array()
		for side in range(SIDES):
			var angle := TAU * float(side) / SIDES
			var radial := 1.0 + rng.randf_range(-0.09, 0.09)
			var y := profile.x
			if not icon and level > 0 and level < ice_profile.size() - 1:
				angle += rng.randf_range(-0.14, 0.14)
				y += rng.randf_range(-0.12, 0.12)
			var x := (profile.w + sin(angle) * profile.y * radial) * ICE_WIDTH
			var z := cos(angle) * profile.z * radial
			if level == 0:
				y += 0.11 * z
			ring.append(Vector3(x, y, z * depth_scale))
		rings.append(ring)

	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for level in range(rings.size() - 1):
		var upper := rings[level]
		var lower := rings[level + 1]
		for side in range(SIDES):
			var next := (side + 1) % SIDES
			if not icon and (level * 7 + side * 3) % 5 < 2:
				_ice_face(surface, upper[side], lower[side], lower[next], rng.randf(), icon)
				_ice_face(surface, upper[side], lower[next], upper[next], rng.randf(), icon)
			else:
				_ice_face(surface, upper[side], lower[side], upper[next], rng.randf(), icon)
				_ice_face(surface, upper[next], lower[side], lower[next], rng.randf(), icon)
	for side in range(SIDES):
		_ice_face(surface, _summit(), rings[0][side], rings[0][(side + 1) % SIDES], rng.randf(), icon)
	var ice := _mesh("FacetedIceberg", surface, Color.WHITE)
	var material := ShaderMaterial.new()
	material.shader = CUTAWAY
	material.set_shader_parameter("view_size", VIEW_SIZE)
	material.set_shader_parameter("cast_shadows", not icon)
	ice.material_override = material
	return material

func _ice_face(surface: SurfaceTool, a: Vector3, b: Vector3, c: Vector3,
		variation: float, icon: bool) -> void:
	var middle := (a + b + c) / 3.0
	var normal := (c - a).cross(b - a).normalized()
	if normal.dot(Vector3(middle.x, 0, middle.z)) < 0.0:
		var swap := b
		b = c
		c = swap
		normal = -normal
	var reflection := clampf(normal.dot(Vector3(-0.46, 0.63, 0.63).normalized()) * 0.55 + 0.43, 0, 1)
	var band := clampf(inverse_lerp(-2.85, 1.92, middle.y + middle.x * 0.23), 0.0, 1.0)
	band *= PRISM.size() - 1
	var first := mini(int(band), PRISM.size() - 2)
	var color: Color = PRISM[first].lerp(PRISM[first + 1], band - first)
	var light := 0.12 + reflection * 0.46 + (variation - 0.5) * 0.24
	if icon:
		if middle.y < 0.0:
			light -= 0.20
	else:
		light = (reflection - 0.48) * 1.03 + (variation - 0.5) * 0.15
		if middle.y < 0.0:
			light -= 0.12
	color = color.lerp(Color("#f6f8ee"), light) if light >= 0.0 else color.darkened(-light)
	for point: Vector3 in [a, b, c]:
		surface.set_normal(normal)
		surface.set_color(color)
		surface.add_vertex(point)

func _build_path(icon: bool) -> ImageTexture:
	var depth_scale := 1.0 if icon else ICE_DEPTH
	var above := _route_sections(ROUTE_TOP, 0.0, 140, depth_scale)
	var underwater := _route_sections(0.0, ROUTE_BOTTOM, 200, depth_scale)
	assert(above[-1] == underwater[0])
	if not icon:
		_build_path_section(above, false)
		_build_path_section(underwater, true)
		_build_oceanarium(underwater)
	var mask := Image.create_empty(SECTION_RESOLUTION, SECTION_RESOLUTION, false, Image.FORMAT_R8)
	_cut_passage(mask, above)
	_cut_passage(mask, underwater)
	return ImageTexture.create_from_image(mask)

func _ramp_x(progress: float) -> float:
	const FIRST_TURN := 0.406
	const SECOND_TURN := 0.69
	const LEFT_EDGE := -1.34
	const RIGHT_EDGE := 1.72
	if progress < FIRST_TURN:
		var t := progress / FIRST_TURN
		# Start the ramp at a diagonal while easing into the first turn.
		var ease := smoothstep(0.0, 1.0, t) + 0.72 * t * (1.0 - t) * (1.0 - t)
		return lerpf(-0.18, LEFT_EDGE, ease)
	if progress < SECOND_TURN:
		return lerpf(LEFT_EDGE, RIGHT_EDGE, smoothstep(FIRST_TURN, SECOND_TURN, progress))
	return lerpf(RIGHT_EDGE, -0.36, smoothstep(SECOND_TURN, 1.0, progress))

func _route_sections(top: float, bottom: float, steps: int,
		depth_scale: float) -> Array[PackedVector3Array]:
	var sections: Array[PackedVector3Array] = []
	var depth := Vector3(1.0, 1.0, depth_scale)
	for index in range(steps + 1):
		var y := lerpf(top, bottom, float(index) / steps)
		var progress := inverse_lerp(ROUTE_TOP, ROUTE_BOTTOM, y)
		var target_x := _ramp_x(progress)
		var headroom := _route_headroom(y)
		var floor_profile := _ellipse_at(y)
		var roof_profile := _ellipse_at(y + headroom)
		var phase := asin(clampf((target_x - floor_profile.z) / floor_profile.x, -0.99, 0.99))
		var heading := Vector3(sin(phase), 0, cos(phase))
		var floor_spoke := heading * Vector3(floor_profile.x, 0, floor_profile.y)
		var roof_spoke := heading * Vector3(roof_profile.x, 0, roof_profile.y)
		var taper := floor_spoke.length() - roof_spoke.length()
		var roof_weight := smoothstep(-0.13, 0.13, taper)
		var spoke := floor_spoke.lerp(roof_spoke, roof_weight)
		var center := Vector3(lerpf(floor_profile.z, roof_profile.z, roof_weight), y, 0)
		var direction := spoke.normalized()
		var outer := center + spoke - direction * minf(0.08, spoke.length() * 0.33)
		var inner := outer - direction * minf(0.27, spoke.length() * 0.47)
		var guard := outer + Vector3.UP * minf(0.15, headroom)
		sections.append(PackedVector3Array([inner * depth, outer * depth, guard * depth]))
	return sections

func _route_headroom(y: float) -> float:
	var headroom := lerpf(0.24, 0.32, smoothstep(0.0, 0.32, -y))
	return minf(headroom, PROFILE[0].x - y - 0.025)

# Ellipse radii and horizontal center, in the same coordinates as the ice.
func _ellipse_at(y: float) -> Vector3:
	for i in range(ice_profile.size() - 1):
		var top: Vector4 = ice_profile[i]
		var bottom: Vector4 = ice_profile[i + 1]
		if y >= bottom.x:
			var before: Vector4 = ice_profile[maxi(i - 1, 0)]
			var after: Vector4 = ice_profile[mini(i + 2, ice_profile.size() - 1)]
			var span := top.x - bottom.x
			var start := Vector3(top.y, top.z, top.w)
			var end := Vector3(bottom.y, bottom.z, bottom.w)
			var lead := Vector3(before.y, before.z, before.w)
			var follow := Vector3(after.y, after.z, after.w)
			var section := start.cubic_interpolate_in_time(
				end, lead, follow, (top.x - y) / span, span, top.x - before.x, top.x - after.x
			)
			return section * Vector3(ICE_WIDTH, 1.0, ICE_WIDTH)
	assert(false, "The route must remain inside the height of the ice.")
	return Vector3.ZERO

func _build_path_section(sections: Array[PackedVector3Array], submerged: bool) -> void:
	var track := SurfaceTool.new()
	var guardrail := SurfaceTool.new()
	for surface: SurfaceTool in [track, guardrail]:
		surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var handrail := PackedVector3Array()
	var distance_since_post := 1.0
	for index in range(sections.size()):
		var inner := sections[index][0]
		var outer := sections[index][1]
		var guard := sections[index][2]
		if index > 0:
			var previous := sections[index - 1]
			_quad(track, previous[0], previous[1], outer, inner)
			_quad(track, previous[1], previous[1] + Vector3.DOWN * 0.067, outer + Vector3.DOWN * 0.067, outer)
			distance_since_post += outer.distance_to(previous[1])
		handrail.append(guard)
		if distance_since_post >= 0.49 or index == sections.size() - 1:
			_route_tube(guardrail, PackedVector3Array([outer, guard]), 0.010)
			distance_since_post = 0.0
	_route_tube(guardrail, handrail, 0.018)
	_mesh("OceanariumWalkway" if submerged else "Walkway", track, Color("#76b9b5"))
	_mesh("OceanariumGuardrail" if submerged else "Guardrail", guardrail, Color("#e3f4e5"))

# A single profile cut follows the floor and ceiling of the interior route.
func _cut_passage(mask: Image, sections: Array[PackedVector3Array]) -> void:
	var previous := PackedVector2Array()
	for index in range(sections.size()):
		var inner := sections[index][0]
		var outer := sections[index][1]
		var slice := PackedVector2Array()
		var ceiling := _route_headroom(outer.y)
		var floor_clearance := 0.083
		var center := Vector2((inner.x + outer.x) * 0.5, -outer.y - (ceiling - floor_clearance) * 0.5)
		var radius := Vector2(absf(inner.x - outer.x) * 0.5 + 0.054, (ceiling + floor_clearance) * 0.5)
		for side in range(16):
			var edge := center + Vector2.from_angle(float(side) * TAU / 16.0) * radius
			var point := edge / VIEW_SIZE + Vector2(0.5, 0.5)
			slice.append(point * SECTION_RESOLUTION)
		if not previous.is_empty():
			_fill_passage_mask(mask, Geometry2D.convex_hull(previous + slice))
		previous = slice

func _fill_passage_mask(mask: Image, polygon: PackedVector2Array) -> void:
	var bounds := Rect2(polygon[0], Vector2.ZERO)
	for point: Vector2 in polygon:
		bounds = bounds.expand(point)
	var first_row := maxi(0, floori(bounds.position.y))
	var last_row := mini(mask.get_height(), ceili(bounds.end.y))
	for y in range(first_row, last_row):
		var sample := y + 0.5
		var left := float(mask.get_width())
		var right := 0.0
		for i in range(polygon.size()):
			var a := polygon[i]
			var b := polygon[(i + 1) % polygon.size()]
			if sample < minf(a.y, b.y) or sample >= maxf(a.y, b.y):
				continue
			var x := lerpf(a.x, b.x, (sample - a.y) / (b.y - a.y))
			left = minf(left, x)
			right = maxf(right, x)
		var first := maxi(0, ceili(left - 0.5))
		var last := mini(mask.get_width(), ceili(right - 0.5))
		if last > first:
			mask.fill_rect(Rect2i(first, y, last - first, 1), Color.WHITE)

func _build_oceanarium(sections: Array[PackedVector3Array]) -> void:
	var glass := SurfaceTool.new()
	glass.begin(Mesh.PRIMITIVE_TRIANGLES)
	var previous := PackedVector3Array()
	for index in range(sections.size()):
		var inner := sections[index][0]
		var outer := sections[index][1]
		var center := (inner + outer) / 2.0
		var half_width := (outer - inner) * 0.57
		var height := 0.273 * smoothstep(0.0, 0.46, -center.y)
		var arch := PackedVector3Array()
		for point in range(ARCH_SEGMENTS + 1):
			var angle := PI * float(point) / ARCH_SEGMENTS
			arch.append(center + half_width * cos(angle) + Vector3.UP * height * sin(angle))
		if index > 0:
			for point in range(ARCH_SEGMENTS):
				_quad(glass, previous[point], previous[point + 1], arch[point + 1], arch[point])
		previous = arch
	var canopy := _mesh("OceanariumGlass", glass, Color(0.60, 0.88, 0.94, 0.10))
	var material := canopy.material_override as StandardMaterial3D
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.cull_mode = BaseMaterial3D.CULL_BACK

func _route_tube(surface: SurfaceTool, points: PackedVector3Array, radius: float) -> void:
	const SIDES_AROUND_TUBE := 10
	var previous := PackedVector3Array()
	var basis := Vector3.ZERO
	for index in range(points.size()):
		var before := points[maxi(index - 1, 0)]
		var after := points[mini(index + 1, points.size() - 1)]
		var tangent := (after - before).normalized()
		if index == 0:
			var reference := Vector3.RIGHT if absf(tangent.x) < 0.9 else Vector3.UP
			basis = tangent.cross(reference).normalized()
		else:
			basis = (basis - tangent * basis.dot(tangent)).normalized()
		var u := basis * radius
		var v := tangent.cross(u)
		var ring := PackedVector3Array()
		for side in range(SIDES_AROUND_TUBE):
			var angle := TAU * float(side) / SIDES_AROUND_TUBE
			ring.append(points[index] + u * cos(angle) + v * sin(angle))
		if index > 0:
			for side in range(SIDES_AROUND_TUBE):
				var next := (side + 1) % SIDES_AROUND_TUBE
				_quad(surface, previous[side], previous[next], ring[next], ring[side])
		previous = ring

func _summit() -> Vector3:
	return Vector3(PROFILE[0].w * ICE_WIDTH, PROFILE[0].x, 0.0)

func _build_summit_figure(figure_size: Vector3, bold_outline: bool, index: int) -> void:
	var figure := Node3D.new()
	figure.name = ["LeftFigure", "CenterFigure", "RightFigure"][index + 1]
	figure.position = _summit() + Vector3.RIGHT * index * FIGURE_SPACING * figure_size.x
	figure.scale = figure_size
	add_child(figure)

	var outline := SurfaceTool.new()
	var boots := SurfaceTool.new()
	var jacket := SurfaceTool.new()
	for surface: SurfaceTool in [outline, boots, jacket]:
		surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var stroke := 0.021 if bold_outline else 0.010
	var outline_color := Color("#365954") if bold_outline else Color("#5b7779")
	var head_outline_scale := 1.34 if bold_outline else 1.18
	if favicon_presentation:
		stroke = 0.035
		outline_color = Color("#102b28")
		head_outline_scale = 1.55
	var sole := 0.009 if bold_outline else 0.018
	_figure_bar(boots, outline,
		Vector3(-0.060, sole, 0.02), Vector3(-0.041, 0.137, 0.02), 0.024, stroke)
	_figure_bar(boots, outline,
		Vector3(0.060, sole, -0.02), Vector3(0.041, 0.137, -0.02), 0.024, stroke)
	_figure_bar(jacket, outline,
		Vector3(0, 0.137, 0), Vector3(0, 0.286, 0), 0.06, stroke)
	var left_hand := Vector3(-FIGURE_SPACING * 0.5, 0.191, 0.045) if index > -1 else Vector3(-0.106, 0.157, 0.045)
	var right_hand := Vector3(FIGURE_SPACING * 0.5, 0.191, 0.045) if index < 1 else Vector3(0.106, 0.157, 0.045)
	_figure_bar(jacket, outline, Vector3(-0.060, 0.264, 0.014), left_hand, 0.019, stroke)
	_figure_bar(jacket, outline, Vector3(0.060, 0.264, 0.014), right_hand, 0.019, stroke)
	_mesh("SummitFigureOutline", outline, outline_color).reparent(figure, false)
	_mesh("SummitFigureLegs", boots, Color("#e3eded")).reparent(figure, false)
	_mesh("SummitFigureJacket", jacket, Color("#fffefa")).reparent(figure, false)

	var head := SphereMesh.new()
	head.radius = 0.061
	head.height = 0.143
	head.radial_segments = 8
	head.rings = 4
	var face := SurfaceTool.new()
	face.create_from(head, 0)
	var face_mesh := _mesh("SummitFigureHead", face, Color.WHITE)
	face_mesh.reparent(figure, false)
	face_mesh.position = FIGURE_HEAD
	var head_outline := _mesh("SummitFigureHeadOutline", face, outline_color)
	head_outline.reparent(figure, false)
	head_outline.position = FIGURE_HEAD - Vector3(0, 0, 0.15)
	head_outline.scale = Vector3.ONE * head_outline_scale

func _figure_bar(surface: SurfaceTool, outline: SurfaceTool,
		start: Vector3, finish: Vector3, radius: float, stroke: float) -> void:
	_bar(surface, start, finish, radius)
	var behind := Vector3(0, 0, -0.15)
	var pad := (finish - start).normalized() * 0.009
	_bar(outline, behind + start - pad, behind + finish + pad, radius + stroke)

func _bar(surface: SurfaceTool, start: Vector3, finish: Vector3, radius: float) -> void:
	var direction := (finish - start).normalized()
	var reference := Vector3.RIGHT if absf(direction.dot(Vector3.UP)) > 0.95 else Vector3.UP
	var u := direction.cross(reference).normalized() * radius
	var v := direction.cross(u).normalized() * radius
	var corners := [u + v, u - v, -u - v, -u + v]
	for index in range(corners.size()):
		var a: Vector3 = corners[index]
		var b: Vector3 = corners[(index + 1) % corners.size()]
		_quad(surface, start + a, finish + a, finish + b, start + b)

func _quad(surface: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	for point: Vector3 in [a, b, c, a, c, d]:
		surface.add_vertex(point)

func _mesh(label: String, surface: SurfaceTool, color: Color) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.name = label
	instance.mesh = surface.commit()
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	instance.material_override = material
	add_child(instance)
	return instance

func _build_title(icon: bool) -> void:
	var overlay := CanvasLayer.new()
	overlay.name = "Wordmark"
	add_child(overlay)

	var font := SystemFont.new()
	font.font_names = PackedStringArray(["Avenir Next", "DejaVu Sans", "sans-serif"])
	font.font_weight = 600
	var title := Label.new()
	title.text = "A" if icon else "Anechoic"
	title.anchor_right = 1.0
	# The icon glyph starts at the summit in the 500 px viewport.
	title.offset_top = -147.0 if icon else 13.0
	title.offset_bottom = 769.0 if icon else 76.0
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	title.add_theme_font_override("font", font)
	title.add_theme_font_size_override("font_size", 530 if icon else 46)
	title.add_theme_color_override("font_color", Color(0.97, 0.98, 0.91, 0.63) if icon else Color("#173d34"))
	if icon:
		title.add_theme_color_override("font_outline_color", Color(0.09, 0.22, 0.21, 0.89))
		title.add_theme_constant_override("outline_size", 13)
	overlay.add_child(title)

func _save_png(output: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var result := get_viewport().get_texture().get_image().save_png(output)
	if result != OK:
		push_error("Could not save logo: %s" % error_string(result))
	get_tree().quit(result)
