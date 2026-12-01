---
atom_family: SPEC
atom_id: AN-S-1616
container:
  component: C58
tier: 2
context:
  lens: DOM/MTD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1616@36
state:
  status: active
  version: 37
  updated_at: '2026-12-01T17:43:10+00:00'
---
## Summary

Resolve lifecycle changes from applicable Status models

## Claim

### Prose Claim


Workflows that change an Entity's Status.


a Workflow for changing an Entity's Status **must** admit **any** requested Status allowed by that Entity's applicable status model, rather than a fixed list built into the Workflow. For native Atoms, use AN-S-5255 for selection and placement. AN-S-5256
admits edges, AN-S-5257 defines effects, and AN-S-5254 governs the
single recoverable file operation. The remaining containment and per-Action execution rules in this Spec apply to the legacy Content Role/Type profile. For creation and explicit Status updates under the legacy Content Role/Type profile, any value admitted by that profile is selectable without a required intermediate Status.

## Details

- resolve the model using the actual Entity kind **and**, for an Atom, its qualified Content Role **and** Type.
- apply the same model-driven rule **to** a Scope Unit **or** Atom Collection **when** a status model is defined for it.
- preserve authorization, expected-source/currentness, identity/collision, schema **and** applicable Carrier rules; support for **any** admitted Atom Status does **not** authorize arbitrary values **or** unrelated effects. Non-Atom Entity models retain their own applicable transition conditions.
- **every** admitted Status change of a folder-backed Plan, Workflow, **or** Step parent requires the same requested Status for recursively contained latest Plan **or** Operations descendants, except that a containing Plan Atom whose requested Status is Done **or** Canceled preserves every recursively contained latest Plan already Done **or** Canceled and requests Canceled for every other recursively contained latest Plan. After the cascade, every selected latest Plan must be Done **or** Canceled; mixed terminal statuses are allowed, and no contained Plan is forced to match the parent's requested Status merely because the parent is Done **or** Canceled. For non-Plan parents, retain the existing Done exception: requesting Done for the parent leaves contained latest Plans already Done unchanged and requests Canceled for every other contained latest Plan. requesting Archived selects **all** recursively contained latest Atoms, including Done descendants, for Archived under their own qualified models. There is no optional with/without-descendants mode. containment selects the descendants; references **to** Atoms outside that Carrier tree do **not** select them.
- compose separate independently admitted single-Atom Actions for the parent **and** each selected descendant. each Action checks its own qualified Status model **and** ordinary effect preconditions; an unsupported value is a refusal for that Atom, **not** an invented Status **or** a multi-target Action. this rule does **not** establish an atomic batch **or** rollback transaction.
- select **only** the latest Revision of each affected Atom. retain exact prior Revision bytes, including Version, Status **and** Updated At; an older archived Revision is **not** a cascade target. applicable placement keeps Current descendants inside the parent Carrier tree; Interpret historical Plan Markdown with the flat shared placement in AN-S-1915@33. Use AN-S-5255 for native Ticket placement. retained-history subtrees **and** non-Atom assets may accompany an authorized matching Directory Carrier move byte-for-byte unchanged; they receive no invented Status update.
- a cascade is an authoring operation that writes each affected Atom's own admitted Status **and** Revision metadata. reading a containing folder **or** parent Status **must not** infer **or** override a descendant's carried Status.
- changing the admitted values **within** the supported model **must not** require a separate Workflow for **every** value. unsupported model capabilities **must** be reported rather than silently approximated.
- a missing status model **must not** be replaced with an invented universal Draft, Active, **or** Archived lifecycle for **all** Artifacts **and** Structural Entities.
