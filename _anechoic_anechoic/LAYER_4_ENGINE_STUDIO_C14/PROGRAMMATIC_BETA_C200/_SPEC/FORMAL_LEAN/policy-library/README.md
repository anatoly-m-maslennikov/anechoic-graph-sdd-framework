# Lean Policy Library

A Policy Atom states a rule and its scope. The matching Lean policy
module defines the check. The default Contract and Solution obligations
use the shared engine. An Endpoint can include optional typed
`Guarantees`, each with the evidence required by that policy's module.

- `FormalSpecBackend.lean` defines typed calls, observations, reports, and
  the Solution graph evaluator.
- `Policies/` has one module per policy. Each module imports the engine.
- `ContractPolicies.lean` declares the common proof obligations.
- `ModelCompilerManifest.lean`, `ModelCompilerSolution.lean`, and
  `PilotGuarantees.lean` apply the policy library to the C213 pilot.
- `verify.py` compiles the declarations and checks isolated contradictions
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
