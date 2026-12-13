# Lean Behavior Policy Library

A Behavior Policy states what a Component or Endpoint must do or must
never do. A Boundary, Contract, or Solution can reference a Behavior
Policy. The matching Lean module defines the check. An Endpoint can
declare optional typed `Guarantees` with evidence for its policies.

A Method Standard governs how a Component and its descendants are
written. It lives outside Boundaries, Contracts, and Solutions. Its
checks can inspect both implementation source and formal Spec source.
The [Beta rule migration](../README.md#programmatic-beta-rules) records
the classification and enforcement scope.

- `FormalSpecBackend.lean` defines typed calls, observations, reports, and
  the Solution graph evaluator.
- `Policies/` has one module per policy. Each module imports the engine.
- `ContractPolicies.lean` declares the common proof obligations.
- `ModelCompilerManifest.lean`, `ModelCompilerSolution.lean`, and
  `PilotGuarantees.lean` apply the policy library to the C213 pilot.
- `verify.py` also compiles each C200 Behavior Policy Atom's Formal Policy block. It checks isolated contradictions
  with `--mutations`.

The compiler decision proofs are in the C213 Lean Engine's normal verifier.
They bind to the current publication decision. The executable build cases
exercise the actual caller. The DB commit and the public runtime reply
still require implementation bindings.

The Draft HTTP mapping applies to the Beta Contract. AN-S-5072 governs
existing Programmatic failure delivery. AN-S-4803 governs Studio HTTP
outcomes. Apply any change to a live route through its governing Spec.

The timeout and rollback checks inspect mechanisms declared in the Solution.
Cancellation and native DB abort remain admissible. Source-wide timeout and
custom rollback enforcement requires bound implementation evidence.

### Declared Behavior Policy

Run `declared_behavior.py` with `--lean /path/to/lean`,
`--repo /path/to/checkout`, one or more `--scope` repo-relative paths,
and `--report /path/to/report.json`. With no `--base`, it inventories the
selected Python source at `--candidate` (default HEAD). With `--base`,
it exits 1 for a new recognized effect that Lean cannot admit. It retains
inherited rows and their verdicts. Matching ignores line movement and
preserves repeated calls and statement context. Candidate and base inputs
are resolved to Git commits.

The scanner covers direct, statically named copy, link, file-open and
subprocess calls listed in the extractor. It handles simple module import
aliases. It does not resolve indirect calls or prove execution, infer
logical DB identity from a filename, or assess every language or effect.
It preserves unresolved operands. Conditional imports, dynamic dispatch,
retry and fallback semantics, Rust, TypeScript, SQL, and native behavior
need separate evidence. An empty inventory does not establish conformance.

Without `--authority`, no site can receive an allowed verdict. That
option accepts a reviewed JSON array of bindings by exact file `path`
and Python `scope` (qualified class/function name, or empty for module
scope), with `revision` and `permissions`. Each permission declares
`api`, `operation`, and `operands` exactly as extracted. Operands are
canonical JSON literals stored as strings. The report records the
authority file digest. The pilot takes the reviewed binding as input.
It does not resolve or authenticate a Catalog revision. Do not add a
permission based solely on a finding. This pilot is separate from
configured Static and changes no runtime behavior.

Run the extractor and Lean verdict controls with
`LEAN=/path/to/lean python3 -m unittest -v test_declared_behavior.py`
from this directory.

### Basic Endpoints and source ownership

A Basic Endpoint has no sub-endpoints in the declared hierarchy. Its
bound implementation includes all code it owns. For a parent Endpoint,
exclude regions owned by its sub-endpoints. The call into a child stays
with the caller and the child's implementation is checked separately.

The pilot uses lexical regions in each Python file. Exact scope matching
is the default. Set `include_nested: true` on a reviewed region to
include its otherwise unbound lexical descendants. A more specific row
always fences the outer region, even when the inner row has
`permissions: null` pending authority review. Reports include the
selected `binding_scope`. Supply explicit rows for separate files and
non-nested functions. This heuristic does not infer Endpoint hierarchy
or resolve shared helpers or calls.


### Model Engine

C213's Model trigger reads the exact staged inputs through the DB
Adapter and compiles them against the prebuilt Canonical Model. An
empty Project input returns `no_project_input` without publication.
A validated candidate needs a confirmed receipt for the exact staged
basis, Model, Templates, and Last handled hashes. A failed compile or
an unknown commit returns an error and ends the invocation.
The [typed controls](ModelEngineChecks.lean) exercise those branches.

The proofs constrain the Draft Solution. The C213 publication-decision
checks bind the actual Lean compiler. The Beta route check covers the
settlement payload. The typed Model Engine report defines diagnostics.
DB commit, diagnostic projection, and reply delivery still need
implementation evidence.
