---
atom_family: TKT
atom_id: AN-T-4245
container:
  atom: AN-T-4215
priority: 2
context:
  template: code_spec_mismatch
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-03T21:45:42.412365+00:00'
---
## Summary

Bind Lean snapshots to verified source and reject malformed Endpoint identities

## Claim

The AN-T-4238 admission prototype has two fail-closed gaps before product adoption. Admission.lean lines 165–179 labels output with the supplied source SHA-256 after checking only its format. The sealed verification wrapper computes a correct digest for its own run; the exporter alone cannot establish source identity. Lines 49–58 build the Endpoint ID list with filterMap, so an endpoint with a missing owner can disappear before the uniqueness check.

## Work

Bind the exact input bytes, compiled module, verified toolchain, and snapshot digest in the C83/C84 receipt. Make C85 require that trusted receipt and reject a well-formed wrong digest or substituted artifact. Validate every Endpoint identity before de-duplication. Add refusal controls for absent owner, malformed identity, duplicate qualified name and altered source binding. Keep the isolated pilot and accepted C115 authority unchanged until qualified.

## References

AN-T-4238; AN-T-4215 worklog, AN-T-4238-lean-admission/Admission.lean.