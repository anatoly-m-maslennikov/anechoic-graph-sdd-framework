---
atom_family: TKT
atom_id: AN-T-4172
container:
  atom: AN-T-2959
priority: 2
context:
  template: spec_proposal
state:
  status: in_queue
  version: 1
  updated_at: '2026-11-30T20:09:33.543250+00:00'
---
## Summary

Rebuild Artifact Lifecycle Tools with two Atom operations

## Proposed Spec

### Location and layers

Place the new tools under `PROGRAMMATIC/Artifacts Lifecycle Tools`.

- **L0 Atom Lifecycle Tools** owns the L1 Adapters and the two L2 operations below.
- **L0 Spec_bind Tools** is reserved and empty.
- **L0 Component Lifecycle Tools** is reserved and empty.

L1 consists of **Atom File Search**, **Atom Reader**, and **Atom Writer**. File Search resolves the requested identity and revision in the admitted Project. Reader returns the selected Header, Content, exact reference, filename, and path. Writer applies guarded file changes and reports the actual effects. Search and read only the carriers the operation needs.

### L1 Atom read modes

- **Direct file search and read.** Resolve the Atom with File Search and read its Header and Content from the selected carrier.
- **Database read.** Resolve the exact Atom revision and read the required fields through the read-only projection. Use File Search and Reader when the projection lacks a required field, lacks coverage for the requested revision, or cannot establish currentness.

Both modes return the same selected identity, Version, and carrier location. In both modes, read current Template schemas and current Components from the database. The Formal Model Engine supplies the Template schemas. These lookups are independent of the Atom read mode.

Allocate IDs and Versions from files. Before changing a database-selected Atom, verify its exact carrier on disk. Apply and verify all writes on disk. The operations perform no database writes. Projection updates are outside the operation.

### Global Runtime Settings

Runtime Settings (CS7) reads the Atom read mode from `.anechoic_global_runtime_settings.toml` using its existing settings-carrier selection.

```toml
[atom_lifecycle]
read_mode = "filesystem"
```

Accept `filesystem` or `database`. Use `filesystem` when the setting is omitted. Reject an invalid value explicitly during runtime settings validation. Apply the selected Atom read mode to every Project served by that runtime. Template schema and current Component lookups use the database in either mode.

### L2 Create Update Atom

Accept Atom Family, Container, Tier, Template, Relations, Summary, and other Content. Apply the admitted Model to determine which fields are required for the selected family. Derive the filename and path under AN-S-3160.

1. If Atom ID is empty, find the Project's Atom filenames for the requested family. Extract the numeric IDs from their filenames, take the maximum, and add one. Open no carrier Headers for this allocation. Create the new Atom at Version 1 in Draft Status.
2. If Atom ID is supplied, select its Active or Current revision when Version is omitted. If Version is supplied, locate that revision in any Status or folder. Report an explicit error if selection is missing or ambiguous.
3. Copy the selected revision with the same Atom ID. Apply the supplied field changes. Add the selected source to the Draft's outgoing `IS_REPLACEMENT_FOR`. Find filenames for this exact Atom ID across all Statuses. Use the Versions present in filenames. Read only the Header of each matching carrier whose filename omits its Version, such as Active, Current, or Ready. Set the Draft Version to the maximum occupied Version plus one. Initialize the new revision's `updated_at`.
4. Write the Draft. Read it back and verify its Header, Content, filename, and path against the operation result.

### L2 Change Atom Status

Accept Atom ID, optional Version, and target Status. Without a Version, select Active or Current. A supplied Version selects the exact revision. Check that the transition is allowed for the family and Template.

1. Change Status and derive the destination folder and filename. Preserve `updated_at` and Version on the Status change. Apply the archive collision exception below. For a Task whose input Container names an Epic, use the `container.atom` ID retained in the Task Header to find the Current Epic. On promotion to In Queue or Active, place the Task in that Epic's companion folder.
2. Before Draft → Ready, Draft → Active or Current, and Ready → Active or Current, validate the complete Header and the filename against all applicable naming fields. Validate the destination against the same Model and placement rules.
3. For Draft or Ready → Active or Current, resolve every `IS_REPLACEMENT_FOR` target. Read each target's exact Version and Summary before writing. Archive each eligible predecessor and record the source and resulting Archive versions. An already Archived target remains readable in history.
4. If the candidate's Summary differs from a replaced revision's Summary, allocate a new Atom ID before promotion. Derive the destination and receipt from the resulting identity. The starting Version for the new ID is a review decision.
5. Preflight all source and destination carriers before applying replacement effects. Apply promotion and predecessor archival as one recoverable operation. Read back the published or moved revision and each archived predecessor. Check the actual Content, filename, and path against the receipt.

### Collisions and errors

On an archive destination filename collision, increment the Version of the revision being archived, derive its new filename, and retry. Allow at most 100 retries after the first attempt. Preserve `updated_at`. Report the original and final exact references in the receipt.

For every other write error, report an explicit failure. This includes a filename collision outside archival, a stale selected revision, and a failed readback. Report any already applied effects and their verification state. The Writer must never overwrite an occupied destination.

### Ticket Status migration

- Rename existing Ticket **Backlog** to **In Queue**. This stage corresponds to SPEC Ready.
- Rename existing Ticket **In Queue** to **Active**. This is the working stage.

Apply the mapping once from the original Status. Update the Model, transition rules, carrier placement, MCP, Workbench filters, and queries together. Preserve Atom ID, Version, and `updated_at` during migration. Keep existing terminal Status names.

## Review

The layer split is coherent. Both L2 operations can use the same bounded Atom selection contract and filesystem write verification. The proposal needs these decisions before adoption.

- **Concurrent allocation.** Filename-based maximum lookup agrees with AN-S-1604's greatest occupied Version rule. Guard the lookup and write together so concurrent requests cannot claim the same ID or Version. Include root Project carriers and archived history in the search. Exclude generated state and installed-framework copies.
- **Exact replacement targets.** Pin the source revision used to create the Draft. Define what promotion does when that source is already Archived and a newer revision of the same ID is Current. AN-S-3289 declares a base Atom ID for `IS_REPLACEMENT_FOR`. Keep an exact source pin when a Draft is created from a named historical Version so a newer Current revision cannot be archived by accident. Define how each target is pinned when several Atoms are replaced.
- **Summary and identity.** Confirm whether one different Summary among several predecessors triggers a new ID in all cases, and whether that ID starts at Version 1. AN-S-1846 uses Version 1 for a new SPEC identity. Keep the independent copy contract in AN-S-1961 explicit. An independent copy gets a new ID at creation and leaves the source unchanged.
- **Archive eligibility and references.** Confirm whether archive is allowed from every non-Archived Status and whether a Ticket can be archived without a successor. Production refused Ready SPEC archival and Ticket archival without a successor. Renumbering an Archive can change an exact reference. Define how callers recover the original reference before enabling this retry on referenced revisions.
- **Existing contracts and migration.** AN-S-1604 and AN-S-1831 currently change Updated At on Status changes. AN-S-3160 gives the old In Queue Ticket the branch-root placement. Revise the governing Specs together and specify the placement of the new In Queue Status for uncontained Tickets. For Tasks in an Epic, check that the referenced Epic is Current and that the Task goes into the companion folder derived from its actual carrier. Preflight filename fields that depend on Lens, Template or navigation Label, as well as companion folders for container moves.

## Verification

Use the lifecycle matrix in AN-T-2959. Verify fresh Draft creation and revision from Active, Ready, Draft, and Archive. Test allocation under concurrent writers, ambiguous selection, malformed filenames, changed Summaries, multiple predecessors, archive collisions and retry exhaustion, stale inputs, successful readback, and failure between archival and publication.

Check both Ticket renames against original Headers in one migration. For each accepted write, compare the MCP receipt with the selected carrier read from disk. Verify that both Atom read modes select the same exact revisions. Include a stale projection, missing Archive coverage, and an indexed row that lacks required Content. Check that both modes read the Formal Model Engine's current Template schemas and the current Components from the database. Permit additional read-only Atom lookups in database mode. Check that both modes make no database writes. Verify both configured values, the default when omitted, and rejection of an invalid value. Verify that two Projects served by the same runtime use its configured mode.

### Filesystem benchmark

Thirty measured runs on the production-sized checkout found roughly 55,270 candidate filenames. Median time was 241 ms to find the next SPEC and TKT IDs together, with zero Headers opened. Next-Version lookup took 73–76 ms median across three IDs and opened one matching Header in each case. The Current Epic and companion-folder lookup took 73 ms median and opened one Header.

The timings cover direct filesystem lookup and allocation only. They exclude database Atom lookup, Template schemas, Component lookup, writes, and post-write verification.
