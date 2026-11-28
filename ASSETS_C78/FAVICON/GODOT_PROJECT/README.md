# Anechoic Favicon

Open `project.godot` in Godot 4. The favicon layers a translucent A over the
[500 × 500 main logo](../../LOGO/anechoic_logo_500.png). The project reads that
PNG directly from the repository when it opens.

Use windowed Godot to render at 500 × 500, then resize to 64 × 64, 32 × 32,
and 16 × 16 with Lanczos resampling. The [64 × 64 PNG](../anechoic_logo_64.png)
is also at the repository root.

```sh
godot --path . --resolution 500x500 -- --render /absolute/path/anechoic_icon_render.png
```
