# Programmatic Beta Lean source

Full Draft baseline seal before MVP refinement f95c5cc194829fd7909c137d1838ee24b5d2c8e118c0217610f793f6bf9baebd.

Use Lean 4.31.0 to run both verify.sh scripts. The full inventory is
the Draft design. The [MVP profile](programmatic-beta-endpoints/MvpProfile.lean)
defines the first admission scope. See the [MVP](MVP.md) and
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

Run the Endpoint verifier from the Project checkout. It copies the
C201 Manifest's Boundaries and Contract Lean blocks into temporary
modules, then compiles the Tier 1 Solution against those modules.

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

The following are proposed physical table names for the Beta structure.

| Schema | Tables | Row writer |
| --- | --- | --- |
| `stg` | `atoms` | ANECHOIC Loader |
| `stg` | `realization_files` | Implementation Loader |
| `ontology` | `applicable_model`, `resolved_templates` | Model Processor |
| `int` | `realization_nodes`, `realization_edges`, `realization_import_sites`, `realization_import_occurrences`, `realization_call_sites`, `realization_call_occurrences` | Realization Extractor |
| `mrt` | `atoms`, `atom_graph_relations`, `issues_atoms` | Atom and Relation Projection |
| `mrt` | `project_structure`, `components`, `endpoints` | Structure Processor |
| `mrt` | `boundaries`, `contracts`, `solutions` | Formal Spec Processor |
| `mrt` | `spec_code_findings`, `spec_code_evidence` | Spec-Code Validator |
| `ops` | `ingestion_issues_atoms` | ANECHOIC Loader |
| `ops` | `ingestion_issues_realization` | Implementation Loader |
| `ops` | `model_applied`, `model_attempts` | Model Processor |
| `ops` | `structure_applied`, `structure_attempts` | Structure Processor |
| `ops` | `architecture_applied`, `architecture_attempts` | Formal Spec Processor |
| `ops` | `workspace`, `query_log_records` | IWE Console Services |

### Fixed and extensible columns

- `stg.atoms` has a closed column list. Its columns are `filename`,
  `filepath`, `header` (JSON), and `content`. Its shape is independent
  of the applicable Model.
- Ingestion and other issue tables each have a closed column list
  defined by the owning Table DDL manifest.
- `mrt.atoms` has required columns and can add columns derived from
  the applicable Model. Its required column list still needs a decision.

The Table DDL template covers both forms. A closed list can change
through a revision of its Table DDL manifest.

Use views for these derived read surfaces.

- `mrt.current_hashes` computes Current formal-section hashes.
- `ops.last_handled` combines the three builder-owned applied tables.
- `mrt.realization_nodes` and `mrt.realization_edges` expose the published
  Realization Graph from the extractor's backing tables.

Runtime reads Current and Last handled. Each builder writes its own
Last handled table in the same transaction as successful publication.

Use `BIZ` for business data with a declared producer. A new table must
name that producer before it enters the installed catalog. Keep input
read and parse failures in the loader's issue table. Put validation
findings from admitted data in the validating Component's output.

Engine Runtime reads the Project Manifest through the RO File Adapter
at startup, before opening the Project DB. The target schema has no
Project Manifest projection. The checked-in topology and startup
receipts still carry the earlier names and Manifest publication path.
The [write-owner rule](programmatic-beta-spec/DataRoles.lean) applies
to the existing role catalog while the topology migration is pending.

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
operation deadline. Each Trait is available to its owning
Component and descendants. It applies only where a Boundary,
Contract, or Solution explicitly adopts it. The verifier extracts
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

The broader Static and QA Policy Atoms mix source evidence rules and
behavioral evidence. Their revision history and configured checks stay
with their existing owners. This Beta classification makes no change to
Current runtime or enforcement.
