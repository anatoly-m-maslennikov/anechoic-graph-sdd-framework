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
