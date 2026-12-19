# Spec vs Code pilot

A Behavior Trait states what a Component or Endpoint must do or must
never do. A Contract or Solution can adopt Traits owned by
its Component or an ancestor. Every API Endpoint Contract requires
Typed Errors. Other Traits require explicit adoption.
A Method Standard applies automatically to its Component and
descendants, outside Access, Contracts, and Solutions.

The [Beta rule inventory](../README.md#programmatic-beta-rules) links
each Draft Atom. Its Formal Claim block contains the authoritative
Lean definition. The verifier extracts modules from the C200 Drafts,
checks their imports, and compiles the Model Engine's explicit uses.
It generates `BehaviorTraits.lean` with an import for each extracted
Trait module. Specs can use `import BehaviorTraits` and `open FormalSpec`.
Each Contract or Solution selects the Traits it adopts.

The Error Classification and No Retry or Fallback Policies apply to Beta
Endpoints by scope. The shared Graph evaluator terminates on a typed error
and preserves the warnings and confirmed effects already gathered. Lean
checks this for declared Graphs. Calls inside concrete ports still require
source conformance evidence.
The verifier discovers C200 Policy Drafts with one Lean block in Formal Claim.
It derives the module name from the filename slug, compiles dependencies
first, and generates the common `Policies` import. The Endpoint validator
imports that module. A prose-only Policy or Behavior Trait has no Lean module. Policy scope
continues to come from the declaration.

- `FormalSpecBackend.lean` supplies typed Contracts, graphs, observations,
  reports, and a way to carry evidence for a selected Trait.
- The failure-delivery Trait supplies the graph runner that C213 uses.
  The Model Engine's proof bundle selects its applicable Traits.
- `verify.py` checks the Drafts, validates optional adoption, and can run
  deliberate contradictions with `--mutations`.

A Policy or Behavior Trait has one prose Claim and one supporting section.
Formal Claim contains exactly one Lean block. Details contains prose. The
Beta Draft importer checks the layout before it generates rule modules.

## Contract checks

- **Isolated.** Check one Endpoint Contract against its one Access
  declaration. Endpoints in the same Component can share Access.
- **Parent and child.** Check the child's imports, calls, and DB modes
  and targets against the direct parent's declared limit.
- **Peers.** Resolve declared calls to a unique Endpoint route and declared
  imports to a unique export. Check admission in both cases. Calls
  also check request and reply types and direct and delegated effects.
  The DB Adapter selects the RO or RW route of C202's shared Endpoints.
  Both modes are checked in one catalog.

The mutation receipt labels each rejection by group. Pilot checks
use the existing Canon adapter Contracts for import admission.

The compiler decision proofs run in C213's Lean Engine verifier. They
bind to the current publication decision. DB commit and runtime reply
delivery still need implementation evidence.

AN-S-5072 governs Current Programmatic failure delivery. AN-S-4803
governs Studio HTTP outcomes. The Beta Traits have their own scope.

### Declared Behavior Trait

Run `declared_behavior.py` with `--lean /path/to/lean`,
`--repo /path/to/checkout`, one or more `--scope` repo-relative paths,
and `--report /path/to/report.json`. With no `--base`, it inventories the
selected Python source at `--candidate` (default HEAD). With `--base`,
it exits 1 for a new recognized effect that Lean cannot admit. It retains
inherited rows and their verdicts. Matching ignores line movement and
preserves repeated calls and statement context. Candidate and base inputs
are resolved to Git commits.

For Stage 1 acceptance, use `--require-declared` with the reviewed authority
file for the named MVP source scope. It checks each recognized candidate
site, including inherited sites when a baseline is supplied. Exit 1
means an undeclared effect. Exit 2 means a recognized site is unverified,
or the recognized inventory is empty. Exit 0 means all recognized sites
match the supplied declarations. Use the source comparison and agent
review in AN-T-4514 for behavior outside the extractor's coverage.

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

The C213 Component Draft declares one `access` and one
`build_model` Endpoint. Access lists the imported adapters, outbound
calls, and the exact DB table permissions. The Contract names the
request, declares its reply, and selects possible writes with
`side_effects := .from_access (.db .rw)`. The Endpoint and the existing
execution checks share that table scope.

Each Endpoint has one declaring Component or Declared Package. Its Solution function,
when present, carries `@[endpoint]`. The verifier matches the marker to the
name in the Manifest Identity and its Contract, regardless of protocol.
A Component can declare shared Access. An Endpoint can have a Contract
alone.

A **Solution helper** is an ordinary Lean definition used by a Solution.
Use `private def` when only that module uses it. A helper has no Endpoint
registration or `@[endpoint]` marker. Its actions remain part of
the calling Endpoint's Solution and use that Endpoint's declared Access.

Declare a separate Endpoint when a caller enters through its own
Contract. This includes a sub-endpoint declared in the hierarchy or an
imported Endpoint owned by another Component. Declare the corresponding
call or import in the caller's Access.

The nine C202 and C209 Draft Endpoints require a Solution. The verifier
checks each annotated function against its Contract's request and reply
types. It keeps the server registry and native operations in the Solution
signature, outside the public request and reply.

`EndpointContracts.lean` defines `ApcContract`, its IPC, import, HTTP,
and SOAP extensions, and the shared request, reply, and effect
declarations. `IpcBinding` identifies the transport, address setting,
and wire protocol. Trait Atoms can supply new typed declarations to
the shared `traits` field. The C213 Draft takes its binding as a parameter
until the running connection is specified and verified. It declares
the call without a business payload.

C218's Component Draft shares Access across its Create Update Atom
and Change Atom Status Endpoints. Each uses the admitted request and
reply predicates and projects the admitted caller list. The existing
Endpoint inventory remains the source of route, payload, and caller
authority. Its imported File Adapter provides the declared write effect.

The existing C213 wire Contract still declares `committed` and
`no_project_input` outcomes. Its failure format still needs a structured
body for warnings and confirmed effects. Formal Contract adoption
does not establish a deployed IPC route or replace wire verification.

Any Component may call C213's Model rebuild Endpoint, including Engine
Runtime and API Backend. The Endpoint reads the Model Manifests and Templates from
`atom_processor.mrt_atoms` through the RO DB Adapter. The initial Atom
projection uses the bootstrap basis, so this read can precede publication
of a Project Model. Compilation uses the prebuilt Canonical Model. The Canon Processor publishes
`canon.mrt_model`, `canon.mrt_resolved_templates`, and the Model build's
`canon.ops_canon_applied` rows together through the RW DB Adapter.

A successful build needs one confirmed commit for its attempt, input
basis, and candidate. It publishes the Model, Templates, and Last handled
hashes together. Empty Project input publishes the Canonical Model.
Engine Runtime owns change detection. The builder processes each admitted
invocation under [Build on Runtime triggers](../../../01_draft/AN-S-5863@1-draft-SPEC-BEHAVIOR_TRAIT--build-on-runtime-triggers.md).

Skip invalid Project Manifests with warnings. If all are skipped, publish
the validated Canonical Model with those warnings. Failure of the base
or an unknown commit ends the build with an error.
After the build terminates, the Canon Processor records the attempt and its
compile diagnostics in one separate transaction on success or failure.
The recorder writes `canon.ops_canon_attempts` and
`canon.ops_canon_compile_issues` through the RW DB Adapter. Canon assigns
the invocation's attempt ID and records the builder as Model. Its receipt
confirms only those records.

The reply preserves the build's errors, warnings, and confirmed effects.
A failed or unknown recording adds an error to that reply. The recorded
status describes the Model build before the recording step.

The [proof bundle](PilotGuarantees.lean) checks the existing execution.
The C213 Contract adopts error classification and status from errors.
Failure delivery with warnings and confirmed effects is a candidate
for explicit Contract adoption once the wire carries that reply.
Confirmed success needs exact commit evidence. No retry or fallback,
complete branch settlement, and native transaction abort remain
checked at the Solution. Idempotency needs its own state and
repetition proof.

C213 inherits the four C200 [Method Standards](../README.md#method-standard-drafts).
The [typed controls](ModelEngineChecks.lean) exercise the Model branches.
The proofs check the Draft. DB writes and runtime reply delivery require
separate implementation evidence.
