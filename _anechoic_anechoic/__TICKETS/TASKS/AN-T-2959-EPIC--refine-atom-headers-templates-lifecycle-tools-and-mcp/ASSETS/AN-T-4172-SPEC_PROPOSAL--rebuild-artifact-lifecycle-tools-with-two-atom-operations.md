---
atom_family: TKT
atom_id: AN-T-4172
container:
  atom: AN-T-2959
priority: 2
context:
  template: spec_proposal
state:
  status: active
  version: 1
  updated_at: '2026-12-01T00:12:56+00:00'
---
## Summary

Rebuild Artifact Lifecycle Tools with two Atom operations

## Proposed Spec

### Location and layers

Place the new tools under `PROGRAMMATIC/Artifacts Lifecycle Tools`.

- **L0 Atom Lifecycle Tools** owns the L1 Adapters and the two L2 operations below.
- **L0 Spec_bind Tools** is reserved and empty.
- **L0 Component Lifecycle Tools** is reserved and empty.

L1 has two file Adapters.

- **Atom File Reader** includes File Search. Find the requested carrier within the admitted Project and return its Header, Content, exact reference, filename, and path. Search and read only the carriers the operation needs.
- **Atom File Writer** applies guarded file changes and reports the actual effects.

**Database Read-only** is a Programmatic L0 Library. Both L2 Tools import it directly and open it for the selected Project. The Library sends Project-scoped SQL requests to the existing Kernel process. The Tools use it for all database access.

Each Adapter imports only from its own Anechoic Package within the repository. Each Tool imports only from its own Package and the public Adapter entries within the repository. The Backend passes the Project binding, runtime settings, Kernel endpoint, and C75 validation binding to the operation. The import rule for library dependencies is in the review below.

### L1 Atom read modes

- **Direct file search and read.** Resolve the Atom with File Search and read its Header and Content from the selected carrier.
- **Database read.** Resolve the exact Atom revision and read the required fields through the read-only projection. Use File Search and Reader when the projection lacks a required field, lacks coverage for the requested revision, or cannot establish currentness.

Both modes return the same selected identity, Version, and carrier location. In both modes, read current Template schemas and current Components from the database. The Formal Model Engine supplies the Template schemas. These lookups are independent of the Atom read mode.

Allocate IDs and Versions from files. Under the write guard, use Atom File Reader to read the exact selected carrier, including before a Copy. Use the file's Header and Content if the database row differs. Apply and verify all writes on disk. The operations perform no database writes. Projection updates are outside the operation.

### Global Runtime Settings

Runtime Settings (CS7) reads the Atom read mode from `.anechoic_global_runtime_settings.toml` using its existing settings-carrier selection.

```toml
[atom_lifecycle]
read_mode = "filesystem"
```

Accept `filesystem` or `database`. Use `filesystem` when the setting is omitted. Reject an invalid value explicitly during runtime settings validation. Apply the selected Atom read mode to every Project served by that runtime. Template schema and current Component lookups use the database in either mode.

### L2 Create Update Atom

Accept Atom Family, Container, Tier, Template, Relations, Summary, and other Content. Apply the admitted Model to determine which fields are required for the selected family. Derive the filename and path under AN-S-3160.

An empty `atom_id` creates a fresh Draft. A supplied `atom_id` creates a Draft revision of that Atom. With `copy=true`, require a source and create an independent Draft. With `edit=true`, require an exact Draft reference and edit that revision in place. Accept an expected Updated At value for an edit to check that the Draft still matches the caller's selection.

Use a bare Atom ID to select its Active revision. Use `ID@Version` to select the exact non-Draft revision. Use `ID@Version-draft` to select the exact Draft. A missing or ambiguous match is an explicit error. An exact non-Draft selection never falls back to a Draft.

1. **Create.** With an empty Atom ID, allocate a fresh ID and create Version 1 in Draft Status. For this allocation, extract numeric IDs from the Project's filenames for the requested family, take the maximum, and add one. Open no carrier Headers.
2. **Revise.** Select the supplied reference. Create a Draft with the same Atom ID, apply the supplied fields, and add the selected source to `IS_REPLACEMENT_FOR` under the revised Relation contract. For Version allocation, search for this exact ID across all Statuses. Use the Version from each filename when present. Read only the Header of each matching carrier whose filename omits it. Use the highest occupied Version plus one.
3. **Copy.** Select the source with the same selection rules as Revise. Allocate a new Atom ID and start at Version 1 in Draft Status. Copy the source and all its authored Relations, including `IS_REPLACEMENT_FOR`. Apply the requested changes and validate the result. Leave the source intact at creation. On promotion, inherited replacement Relations have the same effect as other authored replacement Relations.
4. **Edit.** Preserve Atom ID and Version. Apply the supplied Header and Content changes. Refresh `updated_at` when a field changes. A no-op preserves it. Apply any carrier rename and companion moves together, then verify the saved Draft.
5. Initialize `updated_at` for each newly created Draft. Write the Draft, read it back, and verify its Header, Content, filename, and path against the operation result.

### L2 Change Atom Status

Accept Atom ID, optional Version, and target Status. Without a Version, select Active or Current. A supplied Version selects the exact revision. Check that the transition is allowed for the family and Template.

1. Derive the destination folder and filename. Preserve `updated_at` and Version on ordinary Status changes. For a Task whose Container names an Epic, use the `container.atom` ID in the Task Header to find the Current Epic. On promotion to In Queue or Active, place the Task in that Epic's companion folder.
2. Before SPEC Draft → Ready, Draft → Active, or Ready → Active, validate the complete Header and the filename against all applicable naming fields. Apply the same check before Ticket Draft → In Queue, Draft → Active, and In Queue → Active. Validate the destination against the same Model and placement rules.
3. Apply replacement when a SPEC becomes Active or a Ticket is first published as In Queue or Active. Resolve every `IS_REPLACEMENT_FOR` target before writing. Include the candidate's same-ID Active SPEC or Current Ticket predecessor when present. A Ticket in In Queue is Current. The bare Ticket ID selects it until it advances or a successor replaces it. Moving that same revision from In Queue to Active advances it and preserves already Archived predecessors. For SPEC Draft → Ready, keep the Active revision and apply AN-S-1846 when superseding a previous Ready revision.
4. A promotion can change the Atom ID only when the Atom's Summary changes. An inherited Relation to a historical predecessor cannot cause an ID change by itself. Start a new ID at Version 1. Archive each eligible predecessor once and record its actual Archive reference.
5. Before a direct Epic → Archived transition, check its descendant tree. Return an error before any move if it has a nonterminal child at any depth. When an Epic moves to Done or Canceled, move each descendant Task whose Status is neither Done nor Canceled to Canceled. Apply this recursively. Use the Task's Current revision when it has one and include Tasks that have only a Draft. Preserve Done and Canceled Tasks, historical revisions, and Assets.
6. When a replacement Epic receives a new Atom ID, move its children to the successor's companion folder. Update the direct children's `container.atom` links to the new Epic ID. Preserve deeper links between children.
7. Preflight all source and destination carriers before applying effects. Apply the Status changes and containment changes together as one recoverable operation. Read back each changed carrier and verify its Header, Content, filename, and path against the operation result.

### Collisions and errors

On an Archive destination filename collision, increment the Version of the revision being archived and derive its new filename. Retry at the next Version with both an unoccupied exact reference and an unoccupied destination filename. Check for occupied Versions even when their filenames carry a different Summary or omit the Version. Allow at most 100 increases after the first attempt. Preserve `updated_at`.

Return both the original and final exact references in the receipt. Proceed with the retry even if an existing link uses the original reference. Leave existing authored links as written. A caller can use the receipt to repair links that were intended to follow the moved revision.

For every other write error, report an explicit failure. This includes a filename collision outside archival, a stale selected revision, and a failed readback. Report any already applied effects and their verification state. The Writer must never overwrite an occupied destination.

### Ticket Status migration

- Rename existing Ticket **Backlog** to **In Queue**. This is the queued Current stage.
- Rename existing Ticket **In Queue** to **Active**. This is the working stage.

Apply the mapping once from the original Status. Update the Model, transition rules, carrier placement, MCP, Workbench filters, and queries together. Preserve Atom ID, Version, and `updated_at` during migration. Keep existing terminal Status names.

Before cutover, keep the pre-migration carrier snapshot for rollback. To restore legacy routing, restore compatible carriers and the matching Model, then set `[atom_lifecycle] routing = "legacy"` and rebuild the projection. Preserve any writes made after cutover when preparing that restore.

## Review

### Agreed rules and affected Specs

- AN-S-1604 already uses the highest occupied Version for a revision and keeps the Draft's Version on edits. Extend Revise to accept an exact source from any Status. Guard allocation and write together per Project. Include root Project carriers and Archive history. Exclude generated state, including `.anechoic_runtime` and `.anechoic_tmp`, and installed-framework copies.
- Keep the separate ID and Version 1 for Copy from AN-S-1961. Make the effect of inherited replacement Relations explicit in that Spec.
- Revise AN-S-1604, AN-S-1831, and AN-S-1846 to preserve `updated_at` on Status-only changes. AN-S-1846 also needs the new replacement and Archive collision rules. Allow direct Archive from any non-Archived Status, including a Ticket with no successor. Preserve the admitted containment rules for the affected tree.
- Revise AN-S-3160 and AN-S-4914 together. Replace the existing Current statuses Backlog and In Queue with In Queue and Active. Migrate old Backlog paths to the new In Queue paths. Keep old In Queue branch-root placement for Active. A Task owned by an Epic uses the actual Current Epic companion folder as its branch before the new Status placement is applied. Validate folder destinations as well as carrier filenames. The canonical Project copies of these Specs and their installed forms must agree at cutover.
- Permit Python standard-library imports under the existing Project dependency policy. Reuse the Project's declared library for carrier YAML inside the Adapter that needs it. Keep other Project packages behind the stated import boundaries. Use existing declared dependencies only.

- Revise AN-S-3289 to admit exact revision targets for new replacement Relations, including a source with the candidate's Atom ID. Preserve support for base-ID targets on existing carriers. Resolve an exact target by its Atom ID and Version across Status changes. Get the same-ID Active or Current predecessor under the write guard before deciding whether the candidate needs a new ID.

## Verification

Use the lifecycle matrix in AN-T-2959. Verify fresh Draft creation and revision from Active, Ready, Draft, and Archive. Test allocation under concurrent writers, ambiguous selection, malformed filenames, changed Summaries, multiple predecessors, archive collisions and retry exhaustion, stale inputs, successful readback, and failure between archival and publication.

Verify Copy with an inherited replacement Relation. Activate a revision of a Draft when an earlier Version is Active and verify that the earlier Version goes to Archive. Test an Archive retry where a competing Version has a different filename. Verify that the receipt gives both references. Test both Ticket publication paths and the later In Queue → Active move. Archive an Epic with an unfinished descendant and verify the error leaves the tree intact. Close an Epic and verify recursive cancellation, including Draft-only Tasks and preservation of Done and Canceled Tasks.

Check both Ticket renames against original Headers in one migration. For each accepted write, compare the MCP receipt with the selected carrier read from disk. Verify that both Atom read modes select the same exact revisions. Include a stale projection, missing Archive coverage, and an indexed row that lacks required Content. Check that both modes read the Formal Model Engine's current Template schemas and the current Components from the database. Permit additional read-only Atom lookups in database mode. Check that both modes make no database writes. Verify both configured values, the default when omitted, and rejection of an invalid value. Verify that two Projects served by the same runtime use its configured mode.

### Filesystem benchmark

Thirty measured runs on the production-sized checkout found roughly 55,270 candidate filenames. Median time was 241 ms to find the next SPEC and TKT IDs together, with zero Headers opened. Next-Version lookup took 73–76 ms median across three IDs and opened one matching Header in each case. The Current Epic and companion-folder lookup took 73 ms median and opened one Header.

The timings cover direct filesystem lookup and allocation only. They exclude database Atom lookup, Template schemas, Component lookup, writes, and post-write verification.
