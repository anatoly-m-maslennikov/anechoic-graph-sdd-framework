# C211 ANECHOIC Loader (Studio)

| Active endpoint | Live entry | Formal definition |
| --- | --- | --- |
| EP23 `load_anechoic`, AN-S-5352@3 | `load_anechoic__shared.py::load_anechoic` | `AnechoicLoadSolution.lean`, `AnechoicStageSql.lean`, and the Active Atom's Formal Solution |

The adjacent sidecar pins the exact revision. The Runtime supplies the admitted
watcher batch, the already-issued Project RW handle, and separate C209 grants
for the single write and the named atomic stage transaction, both bound to
original component `C211` and its writer. Both branches call C209's bound
`write_sql`; only the atomic branch supplies the separate batch context. The default
capture port uses the existing bounded C30 File Adapter; a foreground load
independently inventories the admitted roots, matches the proposed paths, and
rechecks them after capture. C211 does not open files or databases directly and
does not start or own a watcher. C203's internal `_watcher_changes.py` projects
shared-watcher notifications into admitted C211 changes; the serving owner
retains the subscription, cursors, and settlement state.

## What was copied, removed, changed, and added

- **Copied:** C30's bounded YAML/framing parser into `_carrier_syntax.py`;
  reused C30's CommonMark section parser. C59's path-delta pattern informed
  the new SQL lowering. Neither legacy implementation was modified.
- **Left out of Studio:** standalone capture database/process, archive passes,
  Model/Template validation, containment and relationship materialization,
  projection and Workbench integration, duplicate Atom identity resolution,
  and a second watcher. These do not implement EP23.
- **Changed:** the staged representation is filename, path, authored header
  JSON, and authored section JSON. C211 keeps the author's header keys and
  top-level section names; it does not construct Model fields. LF line endings
  and outer section newline separators are normalized, but Markdown indentation
  and trailing spaces are retained. Missing or malformed framing is a source
  issue; being invalid against the Project Model is not a C211 issue. Rename
  expires the source version and stages the destination. A malformed replacement
  expires the old current version and records the format issue.
- **Added:** C209 attempt/start and confirmed-failure writes and an atomic
  versioned staging batch. C211 writes only its three declared tables and uses
  one connection-local temporary capture table. It returns the exact staging
  generation and the C209-confirmed commit in `PipelineReply`. Expected
  failures use the same reply with primary/additional errors, trace and
  confirmed receipts; only unexpected implementation faults propagate.
  An uncertain stage write ends the
  request with the confirmed start receipt but no failed marker or retry. If
  the failure-marker write itself becomes uncertain, `LoadError.is_unknown`
  is true even though the original capture or staging error remains primary.
- **Native compatibility fixes:** C202 explicitly registers the pinned,
  statically linked DuckDB JSON extension without enabling dynamic loading.
  The Lean and Python SQL preserve JSON literal `null` in the `NOT NULL`
  staging columns instead of passing through a SQL NULL.

## Verification

- `C211DatabaseAlignmentChecks.lean` checks spec-to-spec admission and receipt
  settlement. `verify.sh` also generates 28 deterministic cases with
  `C211LoadCases.lean` and runs `ANECHOIC_LOADER_C211__tests/c211_generated.py`. That executes the
  bound Python endpoint against Lean's admission and capture verdicts and exact
  ordered staging SQL/parameters (ignoring non-semantic JSON ordering). The
  test also checks refused calls never capture/write and injected uncertainty
  never causes a retry or a failed marker. Three cases derive verdicts from the
  compiled C213 Decision Model: valid, zero revision, and missing ID. All three
  must stage as parsed carriers without format issues. Source binding is a separate AST check.
- `ANECHOIC_LOADER_C211__tests/c211_validation_controls.py`, run by `verify.sh`, checks deliberate
  violations in temporary copies. Controls cover the pin, typed reply, watcher
  and original-component scope, bound DB endpoint, declared SQL, uncertainty,
  refusal lifting, Model-independent staging, batch authority, transaction-result
  validation and the required C203 → C211 edge. A control's setup failure does
  not count as a rejection.
- `ANECHOIC_LOADER_C211__tests/c211_process.py PATH_TO_C202_BINARY` runs from an isolated Git archive
  copy with the candidate spec and implementation overlaid. Use the Engine
  Python environment (PyYAML, markdown-it-py, Pydantic, and watchdog), set
  `PYTHONPATH` to the copy's `LAYER_4_ENGINE_STUDIO_C14` for the shared Runtime
  settings, and use a `c202-native-open` build linked to the pinned DuckDB
  library. The test uses the real parser and C209/C202 boundary with a private
  socket and a fresh database. It also uses a real C30 watcher and the default
  bounded File Adapter to load, edit, and move a disposable copy of the active
  C211 Atom (`AN-S-5352`). It compares the retained authored header and sections
  before and after the edit, including indentation and trailing spaces. It also
  reads back retained generations, issues, model-independent rows, failures, and literal
  JSON null. The relay drops actual committed replies for stage and failure-marker
  writes. Both report uncertainty without retry; a lost failure-marker reply
  retains the original error and claims no marker receipt. Set
  `ANECHOIC_C211_LOAD_CASES=/absolute/path/cases.json` for `verify.sh`, then pass
  `--model-cases /absolute/path/cases.json` to `c211_process.py` to replay all
  three Model vectors as real carriers through the parser and database.

These are bounded behavioral and structural checks, not a universal Python
proof. The canary supplies watcher ownership and admission; C201/C203 product
startup, exposing this read port through the Studio C210 endpoints, and a joined
C211-to-C217 publication run remain separate gates. In particular, the mapping
from authored header keys to C217's formal projection fields must be checked at
that handoff; preserving source JSON does not prove projection.
