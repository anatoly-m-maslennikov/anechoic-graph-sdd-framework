# Meta Ontology

`formal_lean/` is the local Lean package for the Ontology Blueprint Beta.
The [Blueprint](../_anechoic_anechoic/LAYER_1_ONTOLOGY_BLUEPRINT_C82/LAYER_1_ONTOLOGY_BLUEPRINT_BETA_C222/_SPEC/FORMAL_LEAN/README.md)
owns the authored Active Atoms. The Studio's Lean Ontology Engine
delivers their Formal Manifest blocks here byte for byte.

The package keeps the paths of Lean eDSL (C224), Anechoic Abstract
Model (C225), and Anechoic Project Model (C226), including its
subcomponents. The existing import names follow those paths.
`manifest-import-graph.json` records the Manifest dependencies.
`compiled/` holds the corresponding Lean objects and the shared Model
modules.

## Build the package

Run from the repository root with Lean 4.31.0. Use a new export directory
for each build. A build of the package at its default location uses
these paths.

```sh
engine=LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/PROJECT_MODEL_C213/lean_engine
blueprint=_anechoic_anechoic/LAYER_1_ONTOLOGY_BLUEPRINT_C82/LAYER_1_ONTOLOGY_BLUEPRINT_BETA_C222/_SPEC/FORMAL_LEAN
package=LAYER_1_META_ONTOLOGY_C9/formal_lean
python3 "$engine/verify.py" /absolute/path/to/lean --blueprint "$blueprint" \
  --sources-dir "$package" --package-dir "$package/compiled"
```

Add the absolute `formal_lean/compiled` path to `LEAN_PATH`. Lean can
then import a module by its declared name, for example
`LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest`.
