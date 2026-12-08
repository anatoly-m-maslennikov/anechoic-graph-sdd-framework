---
atom_family: TKT
atom_id: AN-T-4384
container:
  atom: AN-T-4321
priority: 2
context:
  template: analysis_report
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T13:11:51.064313+00:00'
---

## Summary

Rescan and file three days of failure findings

## Scope

Use the last 72 hours of commits in the worktree and include uncommitted changes. The two commits and current changes affect 61 Python files, of which 46 are non-test source. Run the failure scanner on the whole worktree to revalidate the recent reviews.

## Results

The scanner covered 1,425 Python files and returned 56 warnings and 331 review candidates. All 14 candidates in recently changed source report the failure or have an expected outcome. The checked-in scanner changes introduce no confirmed failure-handling issue in those candidates.

A second review of four unflagged handlers in those paths found explicit error transport or expected defaults. The sites are static_checks.py:240 and stg_projection__pub.py:162, :295, :297.

The scan reproduced all 38 confirmed findings from the recent warning and lower-priority reviews. Add the separately reproduced Draft promotion rollback. The six existing Problems for the earlier omissions and watcher retry remain linked by their original source evidence.

## Changed source disposition

- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/encapsulation_contracts/encapsulation_contracts__shared.py:104`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/failure_paths/failure_paths__shared.py:68`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/failure_paths/hidden_failures__shared.py:166`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/module_encapsulation/module_encapsulation__shared.py:44`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/resource_obligations/resource_obligations__shared.py:96`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/source_inventory/dead_computations.py:75`. Failed evaluation marks the expression as unsuitable for a proven-dead result.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/source_inventory/source_dead_ends.py:130`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/source_inventory/source_inventory__shared.py:305`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/source_inventory/source_write_encapsulation.py:33`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/static_check_settings.py:52`. Only a missing settings file selects the default settings.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/static_checks.py:120`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/static_checks.py:177`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/static_checks.py:334`. Reports the failure through stderr and a failed gate status.
- `LAYER_3_DEVOPS_C80/LAYER_2_RELEASE_C27/LAYER_1_TEST_GATES_C96/static_checks.py:419`. Reports the failure through stderr and a failed gate status.

## Problems filed

- AN-T-4345. Image build cleanup masks the primary failure.
- AN-T-4346. Bytecode lint silently skips malformed shell launch commands.
- AN-T-4347. Local release treats an unreadable predecessor receipt as absent.
- AN-T-4348. Release canary silently repeats failed health requests.
- AN-T-4349. Retired methodology compiler silently ranks invalid priorities.
- AN-T-4350. Atom update removes its published destination after a companion read fails.
- AN-T-4351. Atom update performs custom rollback after a companion move fails.
- AN-T-4352. Spec archive publication hides a failed compensating delete.
- AN-T-4353. Realization Graph signature command succeeds after source capture fails.
- AN-T-4354. Realization Graph drops web imports after capture subprocess failure.
- AN-T-4355. Realization Graph treats malformed package dependencies as empty.
- AN-T-4356. Realization Graph treats failed Cargo manifest reads as absent metadata.
- AN-T-4357. Web import review ignores read errors in a present TypeScript config.
- AN-T-4358. Workbench tool registry hides provider close failures.
- AN-T-4359. Workbench retries watched Atom publication after Manifest change.
- AN-T-4360. Workbench retries startup archive publication after Manifest change.
- AN-T-4361. Workbench resubmits a rebuild after Manifest change.
- AN-T-4362. Workbench bridge launcher treats unreadable state as absent.
- AN-T-4363. MCP Docker startup omits unknown effects after a failed launch.
- AN-T-4364. Shared MCP launcher silently retries failed health requests.
- AN-T-4365. Generation hides errors resolving changed Ticket paths.
- AN-T-4366. Generation treats a failed checkpoint request as an absent checkpoint.
- AN-T-4367. Generation submits without Structure after a failed read.
- AN-T-4368. Generation starts a cold worker after an unknown warm worker outcome.
- AN-T-4369. Peer owner discards exceptions from client tasks during shutdown.
- AN-T-4370. Formal Model generator retries Structure preparation after failure.
- AN-T-4371. Manifest build witness failures appear as unavailable optional reuse.
- AN-T-4372. Carrier refresh hides Ticket delta capture errors.
- AN-T-4373. Startup carrier refresh silently recaptures after input failure.
- AN-T-4374. Carrier refresh treats a source read error as an incompatible checkpoint.
- AN-T-4375. Refresh hides signature job failures behind optional reuse.
- AN-T-4376. Warm worker drops request and job errors without a diagnostic.
- AN-T-4377. Projection status hides ingestion issue query failures.
- AN-T-4378. Release journal treats invalid predecessor evidence as absent.
- AN-T-4379. Journal temporary-file cleanup can replace the original failure.
- AN-T-4380. Import order analysis swallows resource failures during literal evaluation.
- AN-T-4381. Web import lookup treats dependency path I/O failures as unresolved imports.
- AN-T-4382. Source capture ignores errors reading Git exclusion rules.
- AN-T-4383. Draft promotion removes an archive after source recheck fails.
