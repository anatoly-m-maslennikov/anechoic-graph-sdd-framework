# Anechoic Favicon

Open `project.godot` in Godot 4 to preview the compact icon. Three people stand on the main logo's asymmetric iceberg. The pale, translucent A shows the ice facets and faint route beneath it.

This project contains copies of the iceberg script and two shaders from the
[Logo project](../../LOGO/GODOT_PROJECT/README.md). Update the Favicon copies
when a Logo change should also apply to the icon. Release source preparation
requires regular files.

Use windowed Godot to render at 500 × 500, then resize to 64 × 64 with Lanczos resampling. The approved [64 × 64 PNG](../anechoic_logo_64.png) is also at the repository root.

```sh
godot --path . --resolution 500x500 -- --render /absolute/path/anechoic_icon_render.png
```
