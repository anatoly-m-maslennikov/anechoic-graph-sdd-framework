# Implementation source to Lean

`code_to_lean.py` uses Autoform + Joern by default. It stages only the named
source files and can verify their SHA-256 pins before translation.

Use an Autoform checkout with its pinned Joern release. The C74 pilot used
Autoform commit `2aea8bee73d176b659c1f77e70e8de6799abec76` and Joern `4.0.606`.
See [Autoform's setup instructions](https://github.com/mbhatt1/autoform/blob/2aea8bee73d176b659c1f77e70e8de6799abec76/docs/running.md)
for the release checksum and the pinned Lean toolchain. C74's `JOERN_HOME`
must point to the directory **containing** `joern` and `joern-parse` (usually
the extracted `joern-cli` directory). `AUTOFORM_CHECKOUT` points to the root
containing `cartographer/`. Set `JAVA_HOME` to an installed JDK as needed.

From the project root, use the Engine's Python environment (Python 3.14+ with
its dependencies, including Pydantic):

```sh
export AUTOFORM_CHECKOUT=/path/to/autoform
export JOERN_HOME=/path/to/joern-cli
ENGINE_PYTHON=/path/to/engine/.venv/bin/python
studio=LAYER_4_ENGINE_STUDIO_C14
programmatic="$studio/FEATURE_PROGRAMMATIC"
PYTHONPATH="$studio" "$ENGINE_PYTHON" \
  "$programmatic/ARCHITECTURE_ANALYSIS_C73/IMPLEMENTATION_VERIFICATION_C74/code_to_lean.py" \
  ENGINE_STUDIO_C200/LIBRARIES/DB_ADAPTER_C209/_c209_request.py --output /tmp/SqlRequest.lean
```

JavaScript and TypeScript require Joern's `JSSRC` frontend (`jssrc2cpg.sh`),
not the retired `JAVASCRIPT` backend. The real bounded comparison runner is
`verification/core_generated_translation.py`. It requires both frontends,
Node, and a compiled Autoform Lean Core (`AUTOFORM_CORE`) compatible with
`--lean`. It emits interpreter comparison evidence for Python and JS and
fails if either language has holes or cannot be exercised.

Review and report every `Stmt.hole` and `Expr.hole` before using generated
Lean as comparison evidence. Generating a file does not establish type
correctness or prove that implementation behavior matches the formal spec.

Joern 4.0.606 can parse Rust, but this Autoform exporter does not render Rust
source models. The upstream `autoform source <Cargo-library> <Module> --lang
rust` path uses Charon/Aeneas instead. It requires an appropriate Cargo library
and its own pinned tools; it is not a verified whole-server translation.
