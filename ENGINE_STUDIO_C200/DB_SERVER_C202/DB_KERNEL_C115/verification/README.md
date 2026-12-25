# C202 Rust arity proof

`WriteStatementCountComparison.lean` compares the Aeneas translation of the
Rust helper actually called by `execute_query` with
`Anechoic.Programmatic.Endpoint.writeStatementCountAllowed` in `DbAdapter.lean`.
It proves equality for every `u32` and both values of the already-admitted
batch-grant Boolean. It does not prove caller authentication, the SQL parser,
DuckDB FFI, or commit settlement.

## Reproduce

Use Autoform `2aea8bee73d176b659c1f77e70e8de6799abec76` and the Rust tools in
its `rust-pins.json`: Charon `0.1.281` (`798016509139eb51f0d764645f76d068d34ba5f6`),
Aeneas `nightly-2026.10.10-d119a47`, Rust `nightly-2026-09-17`, and Lean 4.31.0.
Keep the extraction toolchain separate from the C202 production toolchain.
Set `AUTOFORM_HOME`, `AENEAS_HOME`, and `AUTOFORM_RUST_LEAN_PROJECT` to the
prepared directories from [Autoform's Rust instructions](https://github.com/mbhatt1/autoform/blob/2aea8bee73d176b659c1f77e70e8de6799abec76/docs/rust.md).

For the automated run, use `verification/core_generated_rust.py REPORT.json
--lean LEAN --package VERIFIED_C213_PACKAGE`. It extracts fresh source, runs
generated native comparisons, compiles the current DB arity rule, and checks
both the universal comparison and a deliberately wrong arity verdict.

For a manual reproduction, start in `ENGINE_STUDIO_C200/DB_SERVER_C202/DB_KERNEL_C115`
and make a disposable library from the production helper:

```sh
crate=$(pwd -P)
probe=$(mktemp -d)
mkdir -p "$probe/src"
src="$crate/src/c202/execute_query/write_statement_count.rs"
cp "$src" "$probe/src/lib.rs"
cmp "$src" "$probe/src/lib.rs"
cat > "$probe/Cargo.toml" <<'TOML'
[package]
name = "c202_write_statement_count"
version = "0.1.0"
edition = "2024"
TOML
ENGINE_PROJECT="$(cd ../../.. && pwd -P)/LAYER_3_DEVOPS_C80/LAYER_1_ENVIRONMENTS_C72/engine"
PYTHONPATH="$AUTOFORM_HOME/src" \
  uv run --project "$ENGINE_PROJECT" --locked --no-compile-bytecode \
  --no-default-groups --group runtime \
  python -B -m autoform --workspace "$probe/work" source "$probe" C202WriteStatementCount --lang rust \
  --rust-lean-project "$AUTOFORM_RUST_LEAN_PROJECT"
```

Build the emitted `aeneas-C202WriteStatementCount.lean` as
`AutoformRust/C202WriteStatementCount.lean` in the Aeneas Lean project. Set
`LEAN_PATH` to include the current Stage 1 compiled module directory containing
`DbAdapter.olean` and its dependencies, including C9 and the policy-library
modules. From the Aeneas project run:

```sh
lake env lean -DwarningAsError=true "$crate/verification/WriteStatementCountComparison.lean"
```

The pilot source SHA-256 was
`5e88aa05b224bf3edfbd04685bcaf272faa02e0558c0a47b432daab8a532eef0`.
Autoform reported one closed function, zero holes, 62/62 oracle cases agreeing,
and 12/12 kernel-checked case theorems. The separate comparison above passed;
changing the two-statement ordinary case to expect success was rejected by Lean.
