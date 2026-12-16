# Meta Ontology

The [Ontology Blueprint Beta](../_anechoic_anechoic/LAYER_1_ONTOLOGY_BLUEPRINT_C82/LAYER_1_ONTOLOGY_BLUEPRINT_BETA_C222/_SPEC/FORMAL_LEAN/README.md)
owns the authored Active Atoms in `_anechoic_anechoic`. The Lean Ontology
Engine copies their Formal Manifest blocks byte for byte to these
delivery directories.

- `LAYER_1_LEAN_EDSL_C224/`
- `LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225/`
- `LAYER_3_ANECHOIC_PROJECT_MODEL_C226/`, including its subcomponents

Each directory contains only Lean source files. The folder names and
module names match the authored imports. `.lean-build/` holds the
compiled Lean objects and the Manifest import graph.

[Import formal Lean without copies](../_anechoic_anechoic/LAYER_1_ONTOLOGY_BLUEPRINT_C82/LAYER_1_ONTOLOGY_BLUEPRINT_BETA_C222/01_draft/AN-S-5864@1-draft-SWE-POLICY--import-formal-lean-without-copies.md) defines the zero-copy check for delivery and consumers.

## Build the package

Run from the repository root with Lean 4.31.0. The command delivers to an
existing Component directory with no previous generated package.

```sh
engine=LAYER_4_ENGINE_STUDIO_C14/PROGRAMMATIC_BETA_C200/PROCESSORS_C204/PROJECT_MODEL_C213/lean_engine
blueprint=_anechoic_anechoic/LAYER_1_ONTOLOGY_BLUEPRINT_C82/LAYER_1_ONTOLOGY_BLUEPRINT_BETA_C222/_SPEC/FORMAL_LEAN
python3 "$engine/verify.py" /absolute/path/to/lean --blueprint "$blueprint" \
  --delivery-dir LAYER_1_META_ONTOLOGY_C9
```

Add the absolute `LAYER_1_META_ONTOLOGY_C9/.lean-build` path to
`LEAN_PATH`. Lean can then import a module by its declared name, for
example `LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest`.
