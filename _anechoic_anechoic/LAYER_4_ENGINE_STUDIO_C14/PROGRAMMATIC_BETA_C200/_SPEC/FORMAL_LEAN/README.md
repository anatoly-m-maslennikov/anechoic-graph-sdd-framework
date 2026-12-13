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

## Lean Policy Library

The [Policy Library](policy-library/) checks the Component and Endpoint
Drafts. Lean owns the rules and proofs. The Python verifier assembles
modules, runs Lean, and retains diagnostics. The Model Compiler is the
first pilot. Use its verifier for the bound C213 decision checks.

Run `python3 policy-library/verify.py /absolute/path/to/lean`. Add
`--mutations --report-dir /path/to/new-directory` to retain positive
and deliberately conflicting controls.


## Programmatic Beta rules

The Beta Model admits `method_standard` and `behavior_policy` as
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

The [Behavior Policy Library](policy-library/README.md) retains error
mapping, error status and delivery, confirmed success, complete
control flow, declared effects and behavior, optional idempotency,
no automatic retry, no application rollback, and no elapsed
operation deadline. These checks express execution obligations.
The separate Beta Endpoint rules for lifecycle, routes, and replies
also remain behavioral. The source check for direct timeout calls and
the Solution rule against elapsed deadlines each retain their own scope.

The broader Static and QA Policy Atoms mix source evidence rules and
behavioral evidence. Their revision history and configured checks stay
with their existing owners. This Beta classification makes no change to
Current runtime or enforcement.
