# Programmatic Beta Lean source

Full Draft baseline seal before Endpoint admission refinement f95c5cc194829fd7909c137d1838ee24b5d2c8e118c0217610f793f6bf9baebd.

Use Lean 4.31.0 to run both verify.sh scripts. The full inventory is
the Draft design. The [Endpoint admission](programmatic-beta-endpoints/EndpointAdmission.lean)
defines the first admission scope. See the [Runtime Spec](RUNTIME-SPEC.md) and
[call errors](ERROR-CONTRACT.md).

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

The [Atom Manifests](programmatic-beta-spec/compiled_atom_model.lean)
declare Atom's root properties and identity, Specification's family
refinement, the Version Property's minimum value, and container
cardinality on the relation.

The [Project Model](programmatic-beta-spec/project/anechoic_model.lean)
declares status membership and separate population constraints. SPEC
Atom IDs are unique separately in Ready and Active. Ticket Atom IDs share
one limit across In Queue and Active. Each Atom ID and Version pair is
unique across statuses. The descriptor preserves the legacy C75 data.

Use `open` to refer to imported declarations by their short names.

## Deliver formal sources to Component packages

Run the Endpoint verifier with a fourth argument to retain the delivery
directory. The arguments are the Lean executable, the comparison report
path, the verified C213 Model package, and a new delivery directory.
The first three arguments continue to work for disposable verification.

[The delivery tool](policy-library/formal_delivery.py) uses
[the Beta registration](REGISTRATION.json) to route Component and Endpoint
Atoms to their owners. Each Component gets a `formal_spec` directory in
the same relative package path as its source code. Traits, Standards,
and Table DDL keep their declared owner.

Fenced bodies are copied byte for byte. An Endpoint's Identity, Contract,
and Solution blocks form one Lean module in that order because the blocks
share the Identity imports and scope. The C213 typed Solution and its two
support modules are also delivered byte for byte to C213. Existing authored
imports resolve against the delivered modules. The generated Trait index
contains only imports.

`formal-sources.json` links each delivered file to exact carrier sections
and SHA-256 digests. With compilation enabled, `lean-path.txt` lists
the Component roots and bundled compiled dependencies. Use it for normal
Lean imports. The verifier uses the delivered C213, C218, and adapter
Contracts in the existing cross-Component proofs.

Import a Component's shared interface when a check needs several of its
Endpoints. For example, `import C218` exposes both Atom Lifecycle
Contracts. Legacy Endpoint Atoms use the same top-level names, including
`entryContract`, so Lean checks those individual modules in separate
environments. The delivery tool preserves these names.

Delivery preserves registered Draft and Active authority. Python identity
and legacy boundary blocks are carried as source metadata. Table DDL is
delivered as SQL. The Lean verifier checks Lean modules. Execution and
runtime conformance retain their separate verification.

## Spec vs Code and Behavior Traits

The [Spec vs Code verifier](policy-library/) checks the Component and Endpoint
Drafts. Lean owns the rules and proofs. The Python verifier assembles
modules, runs Lean, and retains diagnostics. The Model Compiler is the
first pilot. Use its verifier for the bound C213 decision checks.

Run `python3 policy-library/verify.py /absolute/path/to/lean`. Add
`--mutations --report-dir /path/to/new-directory` to retain positive
and deliberately conflicting controls.


## API Endpoint manifest languages

The Endpoint Manifest uses Lean in its formal sections. It represents
embedded SQL using the Lean `InlineSql` type, whose proof rejects CR and
LF in the SQL text. Separate SQL blocks belong in the Table DDL subtype.

`table_ddl` narrows `endpoint_manifest` in the SWE Structure branch.
A Table DDL Atom declares its purpose and places its table creation,
alteration, or removal SQL in one `Formal DDL` block. SQL can span lines
within that block. Component ownership follows the Endpoint Manifest
rule. The template validator checks the block language. SQL statement
classification and execution are separate checks.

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
separate project Specification templates. Each requires Purpose and
one fenced Lean block in its own formal section. The historical
`policy` template stays readable for existing Atoms.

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

The Behavior Trait Atoms declare error
mapping, error status and delivery, confirmed success, complete
control flow, declared effects and behavior, optional idempotency,
no automatic retry, no application rollback, and no elapsed
operation deadline. Typed Errors applies to every API Endpoint Contract.
Each other Trait is available to its owning Component and descendants
and applies where a Boundary, Contract, or Solution explicitly adopts it.
The verifier extracts
the Lean modules from the C200 Draft Atoms.
The separate Beta Endpoint rules for lifecycle, routes, and replies
also remain behavioral. The source check for direct timeout calls and
the Solution rule against elapsed deadlines each retain their own scope.

### Method Standard Drafts

- [AN-S-5837@1-draft · Bound authored module size](../../01_draft/AN-S-5837@1-draft-SPEC-METHOD_STANDARD--bound-authored-module-size.md)
- [AN-S-5838@1-draft · Bound authored Lean statements](../../01_draft/AN-S-5838@1-draft-SPEC-METHOD_STANDARD--bound-authored-lean-statements.md)
- [AN-S-5839@1-draft · Use the official technical logging API](../../01_draft/AN-S-5839@1-draft-SPEC-METHOD_STANDARD--use-the-official-technical-logging-api.md)
- [AN-S-5840@1-draft · Avoid direct elapsed operation deadlines](../../01_draft/AN-S-5840@1-draft-SPEC-METHOD_STANDARD--avoid-direct-elapsed-operation-deadlines.md)

### Behavior Trait Drafts

- [AN-S-5841@1-draft · Preserve native database transaction abort](../../01_draft/AN-S-5841@1-draft-SPEC-BEHAVIOR_TRAIT--preserve-native-database-transaction-abort.md)
- [AN-S-5842@1-draft · Complete every Solution branch](../../01_draft/AN-S-5842@1-draft-SPEC-BEHAVIOR_TRAIT--complete-every-solution-branch.md)
- [AN-S-5843@1-draft · Confirm effects before reporting success](../../01_draft/AN-S-5843@1-draft-SPEC-BEHAVIOR_TRAIT--confirm-effects-before-reporting-success.md)
- [AN-S-5844@1-draft · Keep observable behavior within its authority](../../01_draft/AN-S-5844@1-draft-SPEC-BEHAVIOR_TRAIT--keep-observable-behavior-within-its-authority.md)
- [AN-S-5845@1-draft · Declare calls and effects](../../01_draft/AN-S-5845@1-draft-SPEC-BEHAVIOR_TRAIT--declare-calls-and-effects.md)
- [AN-S-5846@1-draft · Deliver every failure to the caller](../../01_draft/AN-S-5846@1-draft-SPEC-BEHAVIOR_TRAIT--deliver-every-failure-to-the-caller.md)
- [AN-S-5847@1-draft · Classify invalid input and internal errors](../../01_draft/AN-S-5847@1-draft-SPEC-BEHAVIOR_TRAIT--classify-invalid-input-and-internal-errors.md)
- [AN-S-5848@1-draft · Derive status from errors](../../01_draft/AN-S-5848@1-draft-SPEC-BEHAVIOR_TRAIT--derive-status-from-errors.md)
- [AN-S-5849@1-draft · Prove any declared idempotency](../../01_draft/AN-S-5849@1-draft-SPEC-BEHAVIOR_TRAIT--prove-any-declared-idempotency.md)
- [AN-S-5850@1-draft · End failed invocations without retry or fallback](../../01_draft/AN-S-5850@1-draft-SPEC-BEHAVIOR_TRAIT--end-failed-invocations-without-retry-or-fallback.md)
- [AN-S-5851@1-draft · Settle operations without elapsed deadlines](../../01_draft/AN-S-5851@1-draft-SPEC-BEHAVIOR_TRAIT--settle-operations-without-elapsed-deadlines.md)
- [AN-S-5857@1-draft · Typed Errors](../../01_draft/AN-S-5857@1-draft-SPEC-BEHAVIOR_TRAIT--typed-errors.md)
- [AN-S-5858@1-draft · Reply Correlation](../../01_draft/AN-S-5858@1-draft-SPEC-BEHAVIOR_TRAIT--reply-correlation.md)
- [AN-S-5860@1-draft · Use Declared Model](../../01_draft/AN-S-5860@1-draft-SPEC-BEHAVIOR_TRAIT--use-declared-model.md)
- [AN-S-5863@1-draft · Build on Runtime triggers](../../01_draft/AN-S-5863@1-draft-SPEC-BEHAVIOR_TRAIT--build-on-runtime-triggers.md)

The broader Static and QA Policy Atoms mix source evidence rules and
behavioral evidence. Their revision history and configured checks stay
with their existing owners. This Beta classification makes no change to
Current runtime or enforcement.
