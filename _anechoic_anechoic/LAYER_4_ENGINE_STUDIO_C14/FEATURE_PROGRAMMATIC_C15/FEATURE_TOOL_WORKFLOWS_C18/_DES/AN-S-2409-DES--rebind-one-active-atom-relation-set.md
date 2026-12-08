---
atom_family: SPEC
atom_id: AN-S-2409
concern:
  subject: "Relations"
  path: "Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom.Header"
  relation: "is_property_of"
container:
  component: C18
tier: 3
context:
  viewpoint: DES
state:
  status: active
  version: 27
  updated_at: "2026-11-27T16:16:01.404965+00:00"
---
## Summary

Rebind one active Atom relation set

## Scope

One explicit active-Atom Relation edit and independent composition of several such Actions.

## Claim

### Prose Claim

`REBIND_ATOM_RELATIONS` is the canonical ANECHOIC Markdown Atom Doer for updating **=1** selected active Atom carrier **after** another active Atom has received a canonical filename-derived ID. it **must** default **to** dry run **and** accept one exact JSON request containing the explicit source path, expected source SHA-256 **and** version, explicit `updated_at`, **and** exact relation rewrite **and** removal maps. a Workflow with several relation rebindings invokes independent one-Atom Actions, stops at its first failed Action, retains completed Actions and leaves the remainder untouched. This Tool **must not** silently widen its one-Atom operation or promise a cross-Atom transaction; each Action retains its exact source, permission and storage-effect safeguards. Resume and retry policy for that sequence is deferred.

the Tool **must** preserve the source filename, Markdown body, **and** **every** undeclared frontmatter field **and** relation target. it **may** change **only** the declared relation targets, `version`, **and** `updated_at`. For an actual changed Relation set, `version` **must** advance by **`=1`** and `updated_at` must reflect the actual edit instant. An empty or same-value request whose complete validated result is unchanged is a no-op; retain Version and Updated At and create no edit or history effect. a rewrite **must** name a registered, active, direct relation admitted **to** an Atom carrier **and** a noncanonical, inactive, missing, **or** ambiguous new target ID **must** be rejected. a removal **may** delete **any** syntactically valid relation key **and** exact target that occurs once **in** the source, including an unregistered, deferred, inverse-derived, **or** wrong-carrier entry; removal neither adds nor translates semantic meaning. **every** action **must** reject an inactive **or** non-Atom source, digest **or** version mismatch, missing **or** repeated named old target, **and** **every** undeclared mutation.

an apply is accepted **only** through an authorized project-local MCP delegation with a sealed Initiative action envelope. it **must** atomically replace the selected source carrier **only**, **then** cause durable `COMMIT_TRIGGER` intake **before** MCP reports success. **every** successful receipt **must** truthfully report `journal: not_performed`, `git: not_performed`, **and** `trigger: acknowledged`; this Tool **must not** create backups, mutate a target carrier, append a Journal event, stage files, **or** create a Git commit.

## Details
