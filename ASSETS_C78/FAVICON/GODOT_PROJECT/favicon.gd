extends Control

const LOGO_PATH := "res://../../LOGO/anechoic_logo_500.png"

@onready var logo: TextureRect = $Logo

func _ready() -> void:
	var image := Image.new()
	var result := image.load(ProjectSettings.globalize_path(LOGO_PATH))
	if result != OK:
		push_error("Could not load %s: %s" % [LOGO_PATH, error_string(result)])
		get_tree().quit(result)
		return
	logo.texture = ImageTexture.create_from_image(image)

	var arguments := OS.get_cmdline_user_args()
	var export_index := arguments.find("--render")
	if export_index < 0:
		return
	if export_index + 1 >= arguments.size():
		push_error("--render requires an output PNG path.")
		get_tree().quit(1)
		return
	_save_png(arguments[export_index + 1])

func _save_png(output: String) -> void:
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var result := get_viewport().get_texture().get_image().save_png(output)
	if result != OK:
		push_error("Could not save favicon: %s" % error_string(result))
	get_tree().quit(result)
