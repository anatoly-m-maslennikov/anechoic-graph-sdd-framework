# Programmatic Beta Lean source

Full Draft baseline seal before Endpoint admission refinement f95c5cc194829fd7909c137d1838ee24b5d2c8e118c0217610f793f6bf9baebd.

Use Lean 4.31.0 to run the verification scripts. Programmatic Beta
verification selects Active Specs by default. The verifier extracts the
Active Declared Package identities and uses them to project the Component API.
Set `ANECHOIC_BETA_INCLUDE_DRAFTS=1` for an explicit full authoring review.
That review includes later Drafts in its checks. The Active API projection
still uses Active identities. Read the [Engine Runtime Component Declaration](../../_SWE/AN-S-5308-SWE-COMPONENT_DECLARATION--declare-engine-runtime.md),
the [error classification Policy](../../_SWE/AN-S-5847-SWE-POLICY--classify-invalid-input-and-internal-errors.md),
and the [Stage 1 acceptance trace](../../../../__TICKETS/TASKS/01_draft/AN-T-4514@1-draft-EPIC--rebuild-engine-studio-for-v0-6.md#stage-1-acceptance-trace).
Author requirements in their owning Atoms; use this directory for the
executable checks and verification instructions.

The stable namespace is `Anechoic.Programmatic`. API declarations
are under `Anechoic.Programmatic.Endpoint`.

The shared `anechoic_model` exposes common Model types, the authored Atom
declarations, and instance checks. Each Project imports it and adds its
own compiled Model, Structure, Boundaries, Contract, and Solution.

The Project modules use the Project name in snake case. This Project is
also named Anechoic, so its modules are qualified under `project`.

`anechoic_model` ← `project.anechoic_model` ← `project.anechoic_structure` ←
`project.anechoic_boundaries` ← `project.anechoic_contract` ←
`project.anechoic_solution`.

The Project Model also imports the generated descriptor module. Generate it
with `python3 generate_compiled_model.py path/to/model.json project/compiled_model.lean`
from the Component Spec package. The generator requires a matching Lean
implementation when a custom instance check changes.

Build the [C9 Lean package](../../../../../LAYER_1_META_ONTOLOGY_C9/README.md)
before running Studio verification. Both verifiers import the compiled
Ontology modules from C9 by default. They also accept the path to a
verified compiled Ontology package.

The [Studio Atom representation](programmatic-beta-spec/compiled_atom_model.lean)
imports Ontology's Atom family, root Properties, Version rule, and
Cardinality. The legacy C75 descriptor checks retain its field names
and containment shape as migration evidence.

The [Project Model](programmatic-beta-spec/project/anechoic_model.lean)
uses Ontology status groups when selecting revisions. The Current
authoring interface maps legacy Ticket `active` to open work and
selects Ready Spec and Config revisions for promotion. Its legacy
selection and uniqueness checks still exercise that interface.

Use `open` to refer to imported declarations by their short names.

Run the Endpoint verifier from the Project checkout. It copies the
C201 Manifest's Contract Lean block into temporary
modules, then compiles the Tier 1 Solution against those modules.

## Spec vs Code and Behavior Traits

The [Spec vs Code verifier](policy-library/) checks the Component and Endpoint
Drafts. Lean owns the rules and proofs. The Python verifier assembles
modules, runs Lean, and retains diagnostics. The Model Compiler is the
first pilot. Use its verifier for the bound C213 decision checks.

Run `python3 policy-library/verify.py /absolute/path/to/lean`. Add
`--mutations --report-dir /path/to/new-directory` to retain positive
and deliberately conflicting controls.


## Components, Declared Packages, Endpoints, and Schemas

A Component can declare multiple Endpoints in its own Contract and
implement them in its Solution. The Contract includes Access. A
Component also contains Packages. Each Declared Package declares one
Endpoint or one Schema. Declare each Schema in its own Schema Manifest.

In the local builder snapshot, a Component row can supply its resolved
Endpoint IDs and names in `direct_endpoints`. Structure binds them to
the Component's carrier. Architecture uses the shared `Contract.access`
and checks each matching `Contract.<name>` and `Solution.<name>`.

An Endpoint package has Identity, Contract with Access, and Solution.
A Schema package has a Lean Identity and one native Schema definition.

An Endpoint is a callable input and output with a protocol binding such
as an import, IPC, or HTTP. Mark its Solution function with `@[endpoint]`.
Formal Identity can give an Endpoint one flow. Use
`runtime_start_stop`, `background`, `end_user_request`, or `service`.
Direct Component Endpoints can declare their flows in `direct_endpoints`.
A Project can set `parameters.require_endpoint_flow` to `true` in its
Project Declaration. Structure then skips Endpoints with missing flows
and warns on their source declarations. The default allows omission.
The flow describes the Endpoint's role. Access controls calls.

A Schema has a Lean Identity that names its owner and its qualified
object. A JSON Schema uses a JSON block in
`Formal Schema`. Table DDL, View DDL, and Materialized View DDL are SQL
Schema templates. Their multiline SQL belongs in `Formal DDL`. Use
single-line `InlineSql` for SQL embedded in Lean.

## Project database schema and write ownership

Use the data roles from AN-T-4179 in a separate DuckDB database for each
Project. The installed catalog identifies each physical table by database
and qualified name. It assigns one Component as the row writer. Only
that Component may insert, replace, update, or delete rows. A reader
uses the DB Adapter in RO mode.

The DB Server executes SQL for the calling owner. Database Maintenance
installs the schema and coordinates retention using the protected
generation set. Each owner performs the resulting deletes for its own
tables. Installing the schema grants DDL authority only.

Source-of-truth files are the source layer. Loaders record parsed
inputs and any necessary carrier evidence in `stg`. The Project DB
starts at staging.

[AN-T-4513](../../../../__TICKETS/TASKS/AN-T-3463-EPIC--move-dbt-style-data-pipelines-into-duckdb/ASSETS/01_draft/AN-T-4513@1-draft-SPEC_PROPOSAL--define-the-programmatic-beta-project-database-schema.md)
defines the proposed physical table list. One schema identifies each Component
owner. Table prefixes identify the data role. The [Project database catalog](programmatic-beta-endpoints/ProjectDataCatalog.lean)
checks the exact installed table and view set, and the
[Endpoint bindings](programmatic-beta-endpoints/PipelineDataFlow.lean) name the
published inputs and outputs. The full Beta inventory retains its
historical contracts for later reconciliation.

The admitted DB Adapter inventory permits any Component at its SQL provider
Endpoints. Each caller still needs the declared RO or RW Access for that
edge. Only Engine Runtime may call `provision_database`. An error after
confirmed creation carries the same invocation, database path, and server
identity as a successful creation receipt.

`stg_atoms` and issue tables have closed column lists. `mrt_atoms` has
required columns and supports Model-derived extensions. Each table's
Table DDL manifest defines its schema.

C213 reads Model Manifests and Templates through the RO DB Adapter from
`atom_processor.mrt_atoms`. The Canon Processor publishes `canon.mrt_model`,
`canon.mrt_resolved_templates`, and the Model build's
`canon.ops_canon_applied` rows in one transaction through the RW DB Adapter.
Engine Runtime compares `atom_processor.mrt_current_hashes` directly with
`canon.ops_canon_applied`. Engine Runtime reads the Project Manifest
through the RO File Adapter at startup before opening the Project DB.
`canon.mrt_project` holds the identity published by the Structure builder.

In the [Model Engine pilot](policy-library/), the Endpoint graph reads inputs,
compiles them, and publishes a candidate. The Canon Processor records the
terminal build outcome and compile diagnostics before the Contract replies.
C213
inherits the C200 Method Standards and explicitly selects Behavior Traits
in the [proof bundle](policy-library/PilotGuarantees.lean).

## Programmatic Beta rules

The Beta Model admits `method_standard` and `behavior_trait` as
separate project Specification templates. A Method Standard has Purpose
and Formal Standard. Policies and Behavior Traits have a prose Claim and
one Formal Claim in Lean or prose Details. Existing Policy carriers can
still resolve their historical layout.

[Method Standards](programmatic-beta-spec/MethodStandards.lean) register
four source rules on Programmatic Beta. A standard applies to its
owning Component and descendants, including shared libraries in that
tree. The artifact and language scope below still applies.

| Method Standard | Beta scope and source |
| --- | --- |
| Authored module size | Use the Python, JS, TS and Svelte counting rule in AN-S-5050@4. Existing Static enforcement stays on its configured scope. |
| Formal Lean statement limit | The existing Beta Spec and Endpoint verifiers check the modules they enumerate. They read the 25-statement limit from the Method Standard. |
| Use the official logging API | Applies to code that emits Studio technical logs. AN-S-5187 defines the record contract. Container routing, retention, and delivery in AN-S-4741@7 retain their behavioral obligations. A Beta source checker for API use is still open. |
| No direct operation deadline | Applies to source that imposes elapsed operation deadlines. The accepted AN-S-5212@2 and C96 check govern configured timeout use in Current. They do not enforce this Beta source rule. Cadence, expiry, and resource-stop rules have separate meanings. |

The Error Classification Policy applies to Programmatic Beta endpoints.
The Behavior Trait Atoms declare error status and delivery, confirmed success, complete
control flow, declared effects and behavior, optional idempotency,
no automatic retry, no application rollback, and no elapsed
operation deadline. Typed Errors applies to every API Endpoint Contract.
Each other Trait is available to its owning Component and descendants
and applies where a Boundary, Contract, or Solution explicitly adopts it.
The verifier extracts
the Lean modules from the Active C200 Atoms.
The separate Beta Endpoint rules for lifecycle, routes, and replies
also remain behavioral. The source check for direct timeout calls and
the Solution rule against elapsed deadlines each retain their own scope.

### Method Standards

- [AN-S-5837@1 · Bound authored module size](../../_SWE/AN-S-5837-SWE-METHOD_STANDARD--bound-authored-module-size.md)
- [AN-S-5838@1 · Bound authored Lean statements](../../_SWE/AN-S-5838-SWE-METHOD_STANDARD--bound-authored-lean-statements.md)
- [AN-S-5839@1 · Use the official technical logging API](../../_SWE/AN-S-5839-SWE-METHOD_STANDARD--use-the-official-technical-logging-api.md)
- [AN-S-5840@1 · Avoid direct elapsed operation deadlines](../../_SWE/AN-S-5840-SWE-METHOD_STANDARD--avoid-direct-elapsed-operation-deadlines.md)

### Policies

- [AN-S-5847@1 · Classify invalid input and internal errors](../../_SWE/AN-S-5847-SWE-POLICY--classify-invalid-input-and-internal-errors.md)
- [AN-S-5850@1 · End failed invocations without retry or fallback](../../_SWE/AN-S-5850-SWE-POLICY--end-failed-invocations-without-retry-or-fallback.md)

### Behavior Traits

- [AN-S-5841@1 · Preserve native database transaction abort](../../_SWE/AN-S-5841-SWE-BEHAVIOR_TRAIT--preserve-native-database-transaction-abort.md)
- [AN-S-5842@1 · Complete every Solution branch](../../_SWE/AN-S-5842-SWE-BEHAVIOR_TRAIT--complete-every-solution-branch.md)
- [AN-S-5843@1 · Confirm effects before reporting success](../../_SWE/AN-S-5843-SWE-BEHAVIOR_TRAIT--confirm-effects-before-reporting-success.md)
- [AN-S-5844@1 · Keep observable behavior within its authority](../../_SWE/AN-S-5844-SWE-BEHAVIOR_TRAIT--keep-observable-behavior-within-its-authority.md)
- [AN-S-5845@1 · Declare calls and effects](../../_SWE/AN-S-5845-SWE-BEHAVIOR_TRAIT--declare-calls-and-effects.md)
- [AN-S-5846@1 · Deliver every failure to the caller](../../_SWE/AN-S-5846-SWE-BEHAVIOR_TRAIT--deliver-every-failure-to-the-caller.md)
- [AN-S-5848@1 · Derive status from errors](../../_SWE/AN-S-5848-SWE-BEHAVIOR_TRAIT--derive-status-from-errors.md)
- [AN-S-5849@1 · Prove any declared idempotency](../../_SWE/AN-S-5849-SWE-BEHAVIOR_TRAIT--prove-any-declared-idempotency.md)
- [AN-S-5851@1 · Settle operations without elapsed deadlines](../../_SWE/AN-S-5851-SWE-BEHAVIOR_TRAIT--settle-operations-without-elapsed-deadlines.md)
- [AN-S-5857@1 · Typed Errors](../../_SWE/AN-S-5857-SWE-BEHAVIOR_TRAIT--typed-errors.md)
- [AN-S-5858@1 · Reply Correlation](../../_SWE/AN-S-5858-SWE-BEHAVIOR_TRAIT--reply-correlation.md)
- [AN-S-5860@1 · Use Declared Model](../../_SWE/AN-S-5860-SWE-BEHAVIOR_TRAIT--use-declared-model.md)
- [AN-S-5863@1 · Build on Runtime triggers](../../_SWE/AN-S-5863-SWE-BEHAVIOR_TRAIT--build-on-runtime-triggers.md)
- [AN-S-5904@1 · Report skipped Manifests](../../_SWE/AN-S-5904-SWE-BEHAVIOR_TRAIT--report-skipped-manifests.md)
- [AN-S-5903@1 · Retain ownership until matching settlement](../../_SWE/AN-S-5903-SWE-BEHAVIOR_TRAIT--retain-ownership-until-matching-settlement.md)

The broader Static and QA Policy Atoms mix source evidence rules and
behavioral evidence. Their revision history and configured checks stay
with their existing owners. This Beta classification makes no change to
Current runtime or enforcement.
