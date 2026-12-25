# Generated core checks

Run from the repository root with the Engine Python environment:

```sh
uv run --project LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine \
  --locked --no-compile-bytecode --no-default-groups --group runtime \
  python -B ENGINE_STUDIO_BETA_C200/PROCESSORS_C204/verify_core.py \
  /absolute/path/to/new-report-dir --lean /absolute/path/to/lean
```

The default verifies the candidate ontology Blueprint and exports its Model
and compiled C213 package together. To reuse artifacts, pass `--model
MODEL_JSON --package C213_PACKAGE` from the same `verify.py` invocation with
both exports enabled. The C213 `model-build-receipt.json` binds the Model
bytes, Lean version, and all files in the compiled package. The gate rejects
unattested artifacts, a swapped export, or changed compiled files before
running the engine or Rust checks. This is local build provenance, not a
signed attestation. The report fingerprints the pair and records whether it
was built in the current run. Allow a longer per-suite `--timeout` for a
fresh Blueprint build. The Model verifier logs the start and elapsed time of
each C213 suite. Its compiled-overlay tests compile each candidate in a
separate process so imported Lean environments are released between cases.
`--engines-only` explicitly omits both translator suites and cannot set
`full_core_passed`. Failed or blocked suites are not passes. `summary.json`
links the per-suite JSON evidence and logs.

A fresh C213 export includes `canonical_model_schema`: the Model definition
catalog, the Structure identity layouts, and the Architecture/Formal Spec
layouts for rules and for Access → Contract → Solution. The index references
canonical Templates; it is not a Project Architecture instance. C214 and
C215 validate and use their corresponding layouts. Before checking authored
Formal Specs, the local Lean compiler builds Active Policy and Behavior
Trait modules in import order. Rule imports cannot point back at authored
Access, Contract, or Solution modules.

| Suite | Generated input and expected comparison |
| --- | --- |
| C213 Model | 22 bounded Model definitions and linked Atom instances, including added Properties and Templates, bad cardinality, duplicate parents, missing IDs and zero revisions. The compiled Model must accept or reject each case for the expected reason. |
| C214 Structure | Products of Component parameters, parent identity, Endpoint owner and required-flow settings against a published Model. Check both admitted rows and diagnostics. |
| C215 Formal Spec | Products of published Identity/source, presence and type of a Solution, peer caller and request type. The actual local Lean compiler also checks example reply/effect paths and dependent exclusion. |
| C216 realization | Products of published Endpoint scope, required binding, source hash and Code Unit identity. Check static source import/call outcomes separately. A bound unit or an expected `unverified` verdict does not prove behavioral agreement. |
| C74 Python and JS | Pinned Joern and Autoform on real source, then type-check and execute the exported Lean Core model. Compare 11 generated inputs per language against both native and independent results. Python integers and JavaScript binary64 values are compared in their own representations. Reject wrong expected values and changed native semantics against the old model. |
| Rust translation | Fresh Charon/Aeneas extraction of the live C202 arity helper, generated native/Lean agreement, kernel-checked examples, and the universal arity theorem on the emitted model. Lean must reject an ordinary two-statement success control. This is not a DB server proof. |

## Translator environment

For Python/JS, set `AUTOFORM_CHECKOUT` to the pinned checkout, `JOERN_HOME`
to the pinned Joern installation including both `PYTHONSRC` and `JSSRC`, and
`AUTOFORM_CORE` to the already compiled Lean Core. Node is required for the
native JS oracle. Pass `--autoform-lean LEAN` if the Core uses a different
compiler from C213. Use `--require-autoform-pin` to reject any compiler other
than the checkout's pinned Lean (`v4.30.0-rc1`). Local experiments without
that switch record any override explicitly. The Python/JS comparisons use
Lean interpreter evaluation, not kernel proof.

For Rust, set `AUTOFORM_HOME`, `AENEAS_HOME`, and `AUTOFORM_RUST_LEAN_PROJECT`
as specified in the [Rust arity proof instructions](../../LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/DB_KERNEL_beta_C115/verification/README.md).
Use a prepared **scratch** Aeneas Lean project and the pinned Rust extraction
toolchain. This runner compiles the current Beta DB rule in a temporary
import overlay; it does not accept an old emitted Rust translation as evidence.

The opt-in **Beta core verification (manual)** GitHub workflow builds the
Blueprint fresh, checks the released toolchain archives against their pinned
digests, and runs every suite with `--require-autoform-pin`. It uploads logs
and evidence even on failure; it is not a required PR check.

These generated suites complement the existing C213 seeded validators,
Stage 1 endpoint verifier, policy mutations, and native DB/Loader canaries.
They do not establish exhaustive Model/Structure consistency, general call
inventory completeness, dynamic realization behavior, or whole-program
translation equivalence.
