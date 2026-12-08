---
atom_family: SPEC
atom_id: AN-S-1569
concern:
  subject: "Prompt"
  path: "Model/Graph/Node//Artifact//SSOT//Realization/Content Artifacts"
  relation: "is_contained_by"
container:
  component: C24
tier: 3
context:
  viewpoint: SWD
state:
  status: active
  version: 15
  updated_at: "2026-11-27T16:16:01.404965+00:00"
---

## Summary

Compose short current implementation Step prompts

## Claim

### Prose Claim

**to** implement one Step prompt, state its exact Step, Action, and context; name required inputs, permitted work, output artifacts, admitted result labels, and blocking conditions without restating methodology authority.

## Details

Keep each prompt concise, pin-aware, and scoped to its own Step. Its named
inputs include the `selected_project` binding, current pinned source
references, the verified active-M Projection, and the existing workspace and
matching disposable-workspace capability when work may write. Resolve governed
sources only under that selected Project binding; do not infer a root from the
prompt package, current directory, a host path, or a mount. The caller owns
transitions and dispatch; a prompt does not route future Steps, infer a pass,
or grant a workspace, credential, or transport capability.
