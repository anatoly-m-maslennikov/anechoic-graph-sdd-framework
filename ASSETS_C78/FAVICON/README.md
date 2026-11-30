# Anechoic Favicon

Open [the logo project](../LOGO/GODOT_PROJECT/project.godot) in Godot 4 and
run [the favicon scene](../LOGO/GODOT_PROJECT/favicon.tscn). It uses the main
logo's iceberg scene with a translucent A and larger figures on the summit.

Use windowed Godot to render at 500 × 500, then resize with Lanczos resampling.
Save the [64 × 64 PNG](../anechoic_logo_64.png) in `ASSETS_C78` and at the
repository root. Save the [32 × 32](anechoic_favicon_32.png) and
[16 × 16](anechoic_favicon_16.png) PNGs in this folder.

```sh
godot --path ../LOGO/GODOT_PROJECT --resolution 500x500 res://favicon.tscn \
  -- --render /absolute/path/anechoic_icon_render.png
```
