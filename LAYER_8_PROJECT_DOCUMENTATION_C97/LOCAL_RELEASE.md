# Local Studio Release

Studio (`ENGINE_STUDIO_C200`) is the only packaged runtime in the Dockerfile. The retired Current image builder does not provide a fallback. The local promotion command is not enabled yet.

## Build a candidate

Use a clean, committed source checkout. Prepare an equivalent host-native Lean/C202 package and a Canon bundle built with the pinned Linux ARM64 Lean toolchain from that source. See [the Studio runtime instructions](../ENGINE_STUDIO_C200/ENGINE_RUNTIME_C201/README.md).

```sh
STUDIO_RUNTIME=ENGINE_STUDIO_C200/ENGINE_RUNTIME_C201
sh "$STUDIO_RUNTIME/build_studio_candidate.sh" \
  "$HOST_PACKAGE" "$LINUX_CANON_CONTEXT" "$CANDIDATE_TAG" "$CANDIDATE_EVIDENCE"
```

Use the locked Engine Python environment. `ENGINE_PYTHON` overrides the default Studio environment. If the native macOS C202 binary needs a dynamic library path, set `STUDIO_HOST_DYLD_LIBRARY_PATH`.

The builder records the frozen revision and uses the same extracted archive for configured Static, the real launcher gate, and Docker. It stops if either pre-build gate fails or the source changes. The host gate runs the exact three MCP tools against two disposable Projects and verifies their effects and Project separation. After a successful build, pass the full ID from `image.id` to the packaged smoke:

```sh
sh "$STUDIO_RUNTIME/tests/run_orbstack_smoke.sh" \
  "$IMAGE_ID" "$SMOKE_EVIDENCE" "$SMOKE_PORT" --require-tools
```

The smoke uses a non-production port, two disposable Projects, and the exact image ID. Readiness alone does not pass. It records the container exit and removal.

## Cut over after verification

Complete the remaining registered Studio gates. Run a live-Project canary using only temporary Atoms in an existing admitted Component. Verify cleanup before replacing production with the exact tested image. Do not substitute a disposable Project for the live canary, replay an effect after an unknown result, or automatically roll back. Do not promote while the canary or its cleanup is unverified.

Stage 1 covers the Active Model, Active Studio declarations, and Templates used by at least one Active Atom in those scopes. It exposes `query_run`, `atom_lifecycle_create_update_atom`, and `atom_lifecycle_change_atom_status`. Queries accept one DuckDB-parsed `SELECT`, including CTEs, on the selected Project’s native RO connection. Saved SQL, retained Results, pagination, export, and the Console are out of scope. Preserve public response bounds and private settlement correlation. Archived migration and unused Templates are deferred.

[Static settings](../LAYER_5_QUALITY_ASSURANCE_C223/LAYER_1_TEST_GATES_C96/test_gates.toml) come from the frozen checkout. Red results fail the gate; configured yellow warnings do not. The builder records `static.log` and `static.exit`, and the suite report links detailed findings.
