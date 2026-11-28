# Anechoic Favicon

Open [the logo project](../LOGO/GODOT_PROJECT/project.godot) in Godot 4 and
run [the favicon scene](../LOGO/GODOT_PROJECT/favicon.tscn). It uses the main
logo's iceberg scene with a translucent A and larger figures on the summit.

Use windowed Godot to render at 500 × 500, then resize to 64 × 64, 32 × 32,
and 16 × 16 with Lanczos resampling. The [64 × 64 PNG](anechoic_logo_64.png)
is also at the repository root.

```sh
godot --path ../LOGO/GODOT_PROJECT --resolution 500x500 res://favicon.tscn \
  -- --render /absolute/path/anechoic_icon_render.png
```
