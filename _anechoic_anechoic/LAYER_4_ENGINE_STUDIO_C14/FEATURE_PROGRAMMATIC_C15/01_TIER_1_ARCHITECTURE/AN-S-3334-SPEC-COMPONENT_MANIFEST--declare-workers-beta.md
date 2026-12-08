---
atom_family: SPEC
atom_id: AN-S-3334
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3334@49
  - AN-S-3334@48
  - AN-S-3334@47
  - AN-S-3334@46
  - AN-S-3334@45
  - AN-S-3334@44
state:
  status: active
  version: 50
  updated_at: '2026-12-02T10:07:39.255354+00:00'
---
## Summary

Declare Workers Beta

## Purpose

Build a transient Project snapshot and staged generation for Kernel.
Run an admitted Ticket lifecycle operation in a short-lived process.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C69',
    layer=4,
    name='Workers Beta',
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'peer_access': 'peer-closed', 'exports': {
 'generation.worker_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/worker']},'WORKERS_beta_C69__shared': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests',
                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation',
                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/incremental']},
                      'WORKERS_beta_C69__shared._compile_ingested': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests',
                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation']},
                      'WORKERS_beta_C69__tests.WORKERS_beta_C69__tests__shared.command_with_fixture': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/code_analysis',
                                                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/incremental',
                                                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/lifecycle',
                                                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/worker']},
                      'WORKERS_beta_C69__tests.WORKERS_beta_C69__tests__shared.generation_fixture': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation',
                                                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/incremental',
                                                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/lifecycle',
                                                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/worker']},
                      'generation.generation__shared._BuildFailure': {'private': ['C69']},
                      'generation.generation__shared._compile_ingested': {'private': ['C69',
                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation']},
                      'generation.generation__shared._read_compile_receipt': {'private': ['C69']},
                      'generation.generation__shared._run_job': {'private': ['C69']},
                      'generation.generation_batches._write_generation_batches': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation']},
                      'generation.generation_batches': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation']},
                      'generation.generation_batches._capture_archive': {'private': ['C69',
                                                                                     'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation']},
                      'generation.graph_consistency._graph_consistency': {'private': ['C69']},
                      'generation.managed_request._ArchiveCapture': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation']},
                      'generation.managed_request._managed_request': {'private': ['C69']},
                      'generation.spec_staging._stage_spec_rows': {'private': ['C69',
                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation']},
                      'generation.worker_generation._GenerationOptions': {'private': ['C69']},
                      'generation.worker_generation._build_generation': {'private': ['C69']},
                      'generation.worker_generation._compile_managed_refresh': {'private': ['C69']},
                      'generation.worker_graph._build_graph': {'private': ['C69']},
                      'generation.worker_graph._analysis_only': {'private': ['C69']},
                      'generation.worker_graph._graph_only': {'private': ['C69']},
                      'generation.worker_graph._rebuild_graph': {'private': ['C69']},
                      'generation_batches._capture_archive': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation']},
                      'managed_request._ArchiveCapture': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests',
                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation']},
                      'refresh.native_refresh._ReuseHint': {'private': ['C69']},
                      'refresh.native_refresh._domain_option': {'private': ['C69',
                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation',
                                                                           ]},
                      'refresh.native_refresh._reuse_hint': {'private': ['C69',
                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation',
                                                                        ]},
                      'refresh.native_refresh._ticket_delta': {'private': ['C69',
                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation',
                                                                          ]},
                      'refresh.native_refresh.artifact_inputs': {'private': ['C69',
                                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation']},
                      'refresh.native_refresh.deferred_incremental': {'private': ['C69',
                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation',
                                                                                 ]},
                      'refresh.native_refresh.digest': {'private': ['C69',
                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation']},
                      'refresh.native_refresh.refresh': {'private': ['C69',
                                                                     'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation',
                                                                    ]},
                      'refresh.native_refresh.reusable_graph': {'private': ['C69',
                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation']},
                      'refresh.native_refresh.startup_incremental': {'private': ['C69',
                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/generation',
                                                                                ]},
                      'refresh.refresh__shared.digest': {'private': ['C69']},
                      'spec_staging._stage_spec_rows': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests',
                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation']},
                      'generation.worker_compile.REALIZATION_GRAPH_MODULE': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh']},
                      'generation.worker_compile._run_job': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/refresh']},
                                                    'generation.generation__shared._run': {'private': ['C69']},
                                                    'generation.generation__shared.build': {'private': ['C69']},
                                                    'generation.generation__shared.build_generation': {'private': ['C69']},
                                                    'WORKERS_beta_C69__tests._worker_fixtures.generation_fixture': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/incremental', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/lifecycle', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/worker']},
                                                    'generation.generation__shared.worker_runtime': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/generation', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/incremental']},
                                                    'WORKERS_beta_C69__tests._worker_fixtures.command_with_fixture': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/incremental', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/lifecycle', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/WORKERS_beta_C69/WORKERS_beta_C69__tests/worker']},
                                                    'generation.generation__shared._compile': {'private': ['C69']},
                                                   },
          'imports': {'only': [
 'generation.worker_graph','CS7',
                               'refresh.refresh__shared.digest',
                               'header__shared.status_domains',
                               'project__shared.owned_temporary_root',
                               'snapshots__shared.NativeSnapshotChanged',
                               'snapshots__shared.UnrepresentableCarrierDelta',
                               'sources__shared.mark_startup_timing',
                               'WORKERS_beta_C69__tests.WORKERS_beta_C69__tests__shared.command_with_fixture',
                               'WORKERS_beta_C69__tests.WORKERS_beta_C69__tests__shared.generation_fixture',
                               'generation.generation_batches._write_generation_batches',
                               'generation.generation_batches',
                               'generation.generation_batches._capture_archive',
                               'generation.graph_consistency._graph_consistency',
                               'generation.managed_request._ArchiveCapture',
                               'generation.managed_request._managed_request',
                               'DATABASE_READ_ONLY.kernel_read__pub.read_spec_page',
                               'DATABASE_READ_WRITE.kernel_write__pub.stage_spec_batch',
                               'generation.spec_staging._stage_spec_rows',
                               'generation.generation__shared._BuildFailure',
                               'generation.generation__shared._compile_ingested',
                               'generation.generation__shared._read_compile_receipt',
                               'generation.generation__shared._run_job',
                               'generation.worker_generation._GenerationOptions',
                               'generation.worker_generation._build_generation',
                               'generation.worker_generation._compile_managed_refresh',
                               'generation.worker_graph._build_graph',
                               'generation.worker_graph._analysis_only',
                               'generation.worker_graph._graph_only',
                               'generation.worker_graph._rebuild_graph',
                               'refresh.native_refresh._ReuseHint',
                               'refresh.native_refresh._domain_option',
                               'refresh.native_refresh._reuse_hint',
                               'refresh.native_refresh._ticket_delta',
                               'refresh.native_refresh.artifact_inputs',
                               'refresh.native_refresh.deferred_incremental',
                               'refresh.native_refresh.digest',
                               'refresh.native_refresh.refresh',
                               'refresh.native_refresh.reusable_graph',
                               'refresh.native_refresh.startup_incremental',
                               'generation_batches._capture_archive',
                               'managed_request._ArchiveCapture',
                               'WORKERS_beta_C69__shared',
                               'spec_staging._stage_spec_rows',
                               'WORKERS_beta_C69__shared._compile_ingested',
                               'manifest_build_CS4__shared._COMPILER_SOURCE_DIRECTORIES',
                               'manifest_build_CS4__shared._REVIEWED_CLAIMS',
                               'manifest_build_CS4__shared._compiler_sha256',
                               'manifest_build_CS4__shared.compile_generation',
                               'compile_project__pub',
                               'ADAPTERS_C30__shared.status_domains',
                               'ADAPTERS_C30__shared.capture_carrier_delta',
                               'ADAPTERS_C30__shared.UnrepresentableCarrierDelta',
                               'ADAPTERS_C30__shared.capture_ticket_delta',
                               'ADAPTERS_C30__shared.prepare_generation_snapshot',
                               'ADAPTERS_C30__shared.NativeSnapshotChanged',
                               'ADAPTERS_C30__shared.owned_temporary_root',
                               'ADAPTERS_C30__shared.mark_startup_timing',
                               'ADAPTERS_C30__shared.native_carrier_hashes',
                               'manifest_build_CS4__shared.manifest_input_signature',
                               'generation.worker_compile.REALIZATION_GRAPH_MODULE',
                               'generation.worker_compile._run_job',
                               'generation.generation__shared._run',
                               'generation.generation__shared.build',
                               'generation.generation__shared.build_generation',
                               'WORKERS_beta_C69__tests._worker_fixtures.generation_fixture',
                               'generation.generation__shared.worker_runtime',
                               'WORKERS_beta_C69__tests._worker_fixtures.command_with_fixture',
                               'generation.generation__shared._compile',
                              ]}},
 'io': {'server': {'atom_snapshot': {'transport': 'cli',
                                     'runner': 'managed_python',
                                     'input': 'JSON Project binding or managed binding and reuse '
                                              'proof on stdin',
                                     'managed_parent_env': 'ANECHOIC_BETA_WORKER_PARENT_PID',
                                     'optional_managed_field_sets': [['paths'],
                                                                     ['structure'],
                                                                     ['model_source'],
                                                                     ['batch_full']],
                                     'output': 'JSON Atom snapshot or paired generation receipt '
                                               'and Graph, or base generation and native snapshot '
                                               'with digest on stdout',
                                     'optional_refresh_field_sets': [['paths'],
                                                                     ['graph',
                                                                      'graph_sha256',
                                                                      'reuse']],
                                     'ticket_delta_max_paths': 1024,
                                     'carrier_hashes': 'complete snapshot or present delta paths',
                                     'unchanged_result': ['base_generation', 'unchanged'],
                                     'generation_snapshot': 'version 2 with native revisions and '
                                                            'relations',
                                     'arguments': ['optional --generation-dir <empty-directory>'],
                                     'module': 'WORKERS_beta_C69.WORKERS_beta_C69__shared'},
                   'warm_ticket_delta': {'transport': 'newline-delimited JSON over private Unix '
                                                      'socket',
                                         'runner': 'managed_python',
                                         'module': 'WORKERS_beta_C69.warm_worker',
                                         'arguments': ['--socket', '<private-runtime-socket>'],
                                         'health': {'request': ['kind'], 'reply': ['ready', 'pid']},
                                         'ticket_delta_max_paths': 32,
                                         'capture_fields': ['kind',
                                                            'start_by',
                                                            'binding',
                                                            'reuse',
                                                            'paths'],
                                         'accepted_reply': ['accepted', 'pid when accepted'],
                                         'completion_reply': ['result'],
                                         'cancel': 'client write-half close'},
                   'warm_indexed_lifecycle': {'transport': 'newline-delimited JSON over private '
                                                           'Unix socket',
                                              'module': 'WORKERS_beta_C69.warm_worker',
                                              'kind': 'indexed_lifecycle',
                                              'fields': ['kind', 'start_by', 'request'],
                                              'request': 'task_lifecycle with indexed_task or '
                                                         'lifecycle_context',
                                              'accepted_reply': ['accepted', 'pid when accepted'],
                                              'completion_reply': ['result'],
                                              'cancel': 'client write-half close'},
                   'task_lifecycle': {'transport': 'cli',
                                      'runner': 'managed_python',
                                      'module': 'WORKERS_beta_C69.lifecycle_worker',
                                      'managed_parent_env': 'ANECHOIC_BETA_WORKER_PARENT_PID',
                                      'input_fields': ['binding',
                                                       'name',
                                                       'arguments',
                                                       'base_generation',
                                                       'structure_sha256'],
                                      'optional_inputs': ['indexed_task', 'lifecycle_context'],
                                      'operations': ['atom_lifecycle_create_draft',
                                                     'atom_lifecycle_update',
                                                     'atom_lifecycle_promote_draft',
                                                     'atom_lifecycle_change_status',
                                                     'atom_lifecycle_archive',
                                                     'atom_lifecycle_direct_update',
                                                     'atom_lifecycle_create_asset'],
                                      'output': 'native lifecycle outcome and effects on stdout'}},
        'client': {'task_lifecycle': {'component': 'C31', 'interface': 'task_lifecycle'},
                   'manifest_build': {'component_seed': 'CS4', 'transport': 'cli'},
                   'native_snapshot': {'component': 'C30', 'interface': 'native_snapshot'},
                   'realization_graph': {'component': 'C61',
                                         'interface': 'build_beta_graph',
                                         'module': 'FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.realization_graph',
                                         'transport': 'cli',
                                         'optional_arguments': ['--watcher-replay', '--graph-only']},
                   'deferred_graph_analysis': {'component': 'C61', 'interface': 'analyze_committed_graph', 'transport': 'cli'},
                   'graph_input_signature': {'component': 'C61',
                                             'interface': 'graph_input_signature',
                                             'arguments': ['--input-signature'],
                                             'transport': 'cli'}}},
 'process': {'runtime': True, 'layer': 4, 'peer_access': 'peer-closed',
             'entry_points': ['atom_snapshot', 'task_lifecycle',
                              'warm_ticket_delta', 'warm_indexed_lifecycle']},
 'state': {'reads': ['pinned Project Manifest and native Atom carriers',
                     'admitted Model and Structure and graph input receipts'],
           'writes': ['private generation staging, snapshots, and receipts',
                      'verified lifecycle delta and projection error receipts']}}
```

## Component Contract

### Build a transient Beta Atom snapshot

#### Guarantee

Build a pinned Current Atom summary for a standalone snapshot. For a
generation, derive relations under the attested Model. Capture Current
and Draft first. Skip Archive directories until a separate Worker loads
them after live admission. Seal the snapshot and Graph in the receipt.

Capture under the admitted Status domains and recheck if compilation
changes them. Use the completed watcher observation to guard covered
inputs in place of a second scan. Orchestrator replays changes. Verify
membership and versions for uncovered inputs and coverage gaps. Broaden
capture if their scope is unknown.

Request the Realization Graph from C61. Frame large Graph, staged input,
and analysis output rows in the private generation artifact. Preserve its Code Units, call
locations, analysis findings, and unresolved evidence in the staged
generation.

Delegate one admitted Ticket operation in the pinned Project to C31. Support Task or
Epic Draft creation or revision, exact promotion and archive, Current status change,
and asset creation or Markdown update. Enforce the admitted lifecycle,
Ticket tree effects, the different Current replacement required for
archive, and refusal of Ticket containers. For a single-Atom write, use
admitted SQL facts, Structure, and Model rules. Read exact sources through
the Adapter. Compile again for coordinated tree or Model changes.
Validate affected carrier hashes against the write receipt and return
the outcome and native delta or a projection error. Single writes
require no full generation build.

For ordinary source changes, verify the admitted Model, Structure, and
Graph input signatures before and after native capture. Return the native
snapshot against the verified base. With Graph-only changes and the
matching Structure, return a rebuilt Graph with the native snapshot,
digests, and proof. Preserve Model and Structure. Full-build if proof
is unavailable or changes during capture. If Graph inputs change during
analysis, restart the Code Analyzer once with the same Model, Structure,
and capture. A further change yields a build issue.

For Incremental Startup, compare the checkpoint's deterministic folder
and path inventory and SHA-256 content hashes. Capture only additions,
edits, and move destinations. Remove missing and previous paths. Verify
Current and Draft before live admission and Archive in the background.
Require full reload if the checkpoint cannot be verified or Model,
Structure, or compiler schema input changes. Use the admitted Model and
Structure for Graph-only rebuild.

For supported Ticket changes, one fresh Worker captures up to 1,024 named
paths against the base. Absence is removal. Use the broader refresh if
path scope, Manifest, or source proof is unavailable. A fresh Worker
validates its parent and stops its group when the Orchestrator exits.

A warm Worker preloads C16 and accepts one capture of up to 32 paths before
the caller's deadline. Report the child PID. The child runs without a time
limit and stops and is reaped on socket write-half close. Failure or
abort returns no delta. The parent keeps no Project data and can accept
another request. Run a single-Atom write and its delta capture in one child.

#### References

AN-S-3334, AN-T-2958, and AN-T-2976.
