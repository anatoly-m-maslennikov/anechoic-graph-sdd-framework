---
atom_family: SPEC
atom_id: AN-S-3337
container:
  component: C14
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: draft
  version: 30
  updated_at: "2026-11-26T23:31:05Z"
---
## Summary

Declare Orchestrator Beta

## Purpose

Coordinate Project startup, watcher events, and lifecycle operations.
Schedule Workers and submit their results for Kernel admission.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C68',
    name='Orchestrator Beta',
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'code': {'imports': {'only': ['metrics__shared.is_measurement_input',
                               'ADAPTERS_C30__shared.CEILINGS',
                               'ADAPTERS_C30__shared.ReadContext',
                               'ADAPTERS_C30__shared.is_ontology_model_source',
                               'ADAPTERS_C30__shared.native_carrier_path',
                               'ADAPTERS_C30__shared.native_header_view',
                               'ADAPTERS_C30__shared.ontology_component_path',
                               'ADAPTERS_C30__shared.parse_carrier',
                               'ADAPTERS_C30__shared.source_body',
                               'ATOM_LIFECYCLE.ATOM_LIFECYCLE__shared.ticket_status_options',
                               'ADAPTERS_C30__shared.console_state_path',
                               'ADAPTERS_C30__shared.mark_startup_timing',
                               'ORCHESTRATOR_beta_C68__shared',
                               'ORCHESTRATOR_beta_C68__shared.Flow',
                               'ORCHESTRATOR_beta_C68__shared.GenerationJobs',
                               'lifecycle_queries.lifecycle_context',
                               'lifecycle_queries.lifecycle_sql',
                               'ORCHESTRATOR_beta_C68__shared.ArchiveCoverageLost',
                               'ORCHESTRATOR_beta_C68__shared.ArchiveInputsChanged',
                               'ORCHESTRATOR_beta_C68__shared.DeltaRequiresReconciliation',
                               'ORCHESTRATOR_beta_C68__shared.PollComplete',
                               'ORCHESTRATOR_beta_C68__shared.WorkerIngestionFailure']},
          'exports': {'ORCHESTRATOR_beta_C68__shared.ArchiveCoverageLost': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/ORCHESTRATOR_beta_C68__tests']},
                      'ORCHESTRATOR_beta_C68__shared.ArchiveInputsChanged': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/ORCHESTRATOR_beta_C68__tests']},
                      'ORCHESTRATOR_beta_C68__shared.DeltaRequiresReconciliation': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/ORCHESTRATOR_beta_C68__tests']},
                      'ORCHESTRATOR_beta_C68__shared.PollComplete': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/ORCHESTRATOR_beta_C68__tests']},
                      'ORCHESTRATOR_beta_C68__shared.WorkerIngestionFailure': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/ORCHESTRATOR_beta_C68__tests']},
                      'lifecycle_queries.lifecycle_context': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/ORCHESTRATOR_beta_C68__tests']},
                      'lifecycle_queries.lifecycle_sql': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/ORCHESTRATOR_beta_C68__tests']},
                      'ORCHESTRATOR_beta_C68__shared': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/ORCHESTRATOR_beta_C68__tests']},
                      'ORCHESTRATOR_beta_C68__shared.Flow': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/ORCHESTRATOR_beta_C68__tests']},
                      'ORCHESTRATOR_beta_C68__shared.GenerationJobs': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/ORCHESTRATOR_beta_C68/ORCHESTRATOR_beta_C68__tests']}}},
 'io': {'server': {'project_peer_owner': {'transport': 'cli',
                                          'runner': 'managed_python',
                                          'module': 'FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.project_peer_owner',
                                          'stack': 'beta_next',
                                          'supervisor': 'C21',
                                          'arguments': 'selected Project '
                                                       'binding and peer '
                                                       'settings',
                                          'readiness': 'peers.ready after '
                                                       'bound peers '
                                                       'start'},
                   'shared_peer_owner': {'transport': 'newline-delimited '
                                                      'JSON over private '
                                                      'Unix socket',
                                         'runner': 'managed_python',
                                         'module': 'FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.shared_peer_owner',
                                         'stack': 'beta_next',
                                         'supervisor': 'C21',
                                         'arguments': ['--socket',
                                                       '<owner-socket>',
                                                       '--host-settings',
                                                       '<settings>'],
                                         'operations': ['select',
                                                        'status',
                                                        'lease']},
                   'jobs': {'transport': 'http',
                            'socket': 'private Unix socket',
                            'runner': 'managed_python',
                            'module': 'FEATURE_PROGRAMMATIC.ORCHESTRATOR_beta_C68.ORCHESTRATOR_beta_C68__shared',
                            'arguments': ['--socket',
                                          '<socket>',
                                          '--instance-id',
                                          '<instance-id>',
                                          '--binding-file',
                                          '<pinned-project-binding>',
                                          '--database-socket',
                                          '<kernel-socket>',
                                          'optional --watch-code',
                                          'optional paired '
                                          '--worker-socket and '
                                          '--worker-load-seconds'],
                            'routes': ['GET /health',
                                       'POST /jobs/build',
                                       'POST /jobs/abort',
                                       'POST /jobs/lifecycle', 'POST /jobs/atom-document',
                                       'GET /jobs/worker-runs'],
                            'build_request': ['instance_id',
                                              'root',
                                              'control_root',
                                              'manifest_path',
                                              'manifest_sha256',
                                              'project_prefix'],
                            'optional_build_field': 'refresh_target',
                            'abort_fields': ['instance_id', 'run_id'],
                            'active_fields': ['run_id', 'worker_alive'],
                            'abort_scope': ['cold generation',
                                            'accepted warm capture'],
                            'worker_mode': ['warm', 'cold'],
                            'build_timings': ['worker_seconds',
                                              'admission_seconds'],
                            'optional_delta_field': 'delta_path_count',
                            'lifecycle_request': 'build binding plus name '
                                                 'and arguments',
                            'lifecycle_result': ['lifecycle',
                                                 'write_state',
                                                 'projection']}},
        'client': {'snapshot_worker': {'component': 'C69',
                                       'transport': 'cli',
                                       'parent_env': 'ANECHOIC_BETA_WORKER_PARENT_PID'},
                   'warm_ticket_delta': {'component': 'C69',
                                         'interface': 'warm_ticket_delta'},
                   'warm_indexed_lifecycle': {'component': 'C69',
                                              'interface': 'warm_indexed_lifecycle'},
                   'lifecycle_worker': {'component': 'C69',
                                        'interface': 'task_lifecycle',
                                        'parent_env': 'ANECHOIC_BETA_WORKER_PARENT_PID'},
                   'database': {'component': 'C71',
                                'transport': 'http',
                                'routes': ['GET /generation/reuse',
                                           'GET /model',
                                           'GET /structure',
                                           'PUT /generation',
                                           'PUT /generation/compiler',
                                           'PUT /generation/reuse',
                                           'PUT /generation/archive',
                                           'PUT /generation/native',
                                           'PUT /generation/native-delta',
                                           'POST /flow/events',
                                           'POST /database']}}},
 'state': {'reads': ['pinned Project binding and accepted Model from the Kernel',
                     'Project source change events',
                     'code and dependency file events when the Graph is '
                     'enabled'],
           'writes': ['active build, lifecycle request, latest Worker '
                      'outcome and admitted input proof in memory',
                      'candidate peer, warm Worker, and shared lease '
                      'state']}}
```

## Component Contract

### Run a pinned Beta snapshot Worker

#### Guarantee

For `beta_next`, own the selected Project peer pair and its warm Worker.
The Project owner publishes readiness only after its bound peers start.
Keep the peers bound to the owner process and stop them when it exits.

For shared `beta_next`, select Projects and provide status and leases over
a private Unix socket. Keep lease state with the peer owner. Release a
lease when its request ends.

Wait for the Project watcher's coverage baseline before startup capture.
Queue covered changes during capture. When coverage holds, admit the
pinned Current and Draft capture as the base.

Replay the changes through the completed observation before reporting
readiness or admitting affected writes. Leave later events queued for
normal refresh.

If coverage is lost, reconcile the affected inputs with source proof.
Use a broader capture when the affected scope cannot be verified.
Require source proof for inputs outside watcher coverage.

For each failed source check, write one bounded stderr record with the
run ID, phase, wait time, and available Project-relative evidence.
Distinguish source changes from missing watcher coverage.

Load Archived Atoms in a separate Worker while the live lane handles
source changes. Report Archive progress and failures separately. Wait
for complete history before admitting lifecycle writes.

Serialize live builds and admissions. Start a live build at Project
startup and after changes to watched Project sources. Watch code and
dependency inputs when the Project enables its Realization Graph.

Offer the generation to Kernel for admission. Report the active build
and latest outcome. Retry a build with backoff when changed inputs
prevent the required source proof.

Keep one active Manifest Builder per selected Project. Within the
pinned owner, coalesce Manifest input changes during a build into one
follow-up for the newest observed inputs. Submit its exact Model and
Structure for admission together.

Mark affected data pending and block affected writes until Kernel
admits the generation for those inputs.

For a rebuild request matching the pinned Project, complete a fresh
generation before replying. Serialize rebuild requests with source changes.
Return the admitted generation and requested result replacements, or a
typed failure. Overlapping requests for the same target share one
admission and result map.

Serialize each accepted lifecycle job with generation builds. Require an
admitted base. Admit the Worker’s native carrier delta against that base.
Return the recorded write outcome and projection result. Preserve known
effects on projection failure. If the Worker response is lost, report
the write outcome as unknown. Never repeat a write automatically.

Select single-Atom lifecycle facts from one admitted Kernel generation.
Use SQL for allocation, revision history, containment, and replacements.
Give the Worker the admitted Structure and needed Model rules. Run the
write in an isolated child of the warm Worker when configured. Use the
coordinated capture path for Ticket tree moves and Model input changes.
Block writes after an unconfirmed write until Kernel admits a complete
source snapshot.

Retain recent admitted carrier receipts by path. Ignore delayed watcher
events only while the file contents or absence match the recorded effect.

Retain the input proof only after Kernel accepts the generation. On a
watcher event, supply that proof to a short-lived Worker. For a
change outside the Ticket delta path, supply the Kernel Structure
when its generation matches the proof. Submit a native or native
and Realization Graph refresh against that base. Run a full build
if the base changed. Explicit rebuilds use the full build path.

Report a failed Code Analyzer restart as a build issue and reserve the
automatic generation retry for native source currentness failures.

Use Incremental Startup by default with a compatible persisted checkpoint
from Kernel. Require Worker verification and Kernel confirmation of the
base. Reuse an unchanged projection and admit the verified offline
Current and Draft additions, edits, moves, and deletions.

Use a full reload when the projection database or checkpoint is missing,
the checkpoint is incompatible or cannot be verified, or a Model,
Structure, or compiler schema input changed. When only Realization
Graph inputs changed, request a Graph rebuild using the admitted
Model and Structure.

Run Archive catch-up in the background. Mark Archive pending while it
catches up, including when prior checkpoint rows are visible. Clear
that state only after Kernel confirms complete Archive. Report elapsed
time to live readiness and Archive completion separately.

Use native notifications for Ticket files where available. Retain
polling for missed changes and other inputs. Send both paths for a
Ticket rename. For supported Ticket-only changes, submit the delta
against the accepted base. Reconcile when Kernel rejects that base
or the available evidence cannot establish a safe delta.

Collect watcher events for 20 ms after the first event in a batch.
For a supported batch of up to 32 distinct Ticket paths, wait for
the warm Worker up to the measured cold load time. Use a fresh
Worker if that wait expires or the warm Worker cannot return a delta.

For 33 through 1,024 distinct Ticket paths, send the whole batch to
one fresh Worker. Use the existing broader capture when the path
set cannot be verified. Keep one admission in flight per Project.

Report the Worker mode, capture time including startup, admission
time, and delta path count for the latest successful delta.

Report the active run ID and the liveness of its cold Worker or
accepted warm child. Wait for completion or an abort for that run.
Stop its process group and report the terminal outcome as aborted.
Keep lifecycle writes and Kernel admission outside this operation.

Bind fresh Workers to the current Orchestrator process.
A Worker stops its group if that owner exits. A replacement
Orchestrator starts admission from Project state.

Record the generation trigger, output, and observed side effects as one
causal trace. Include accepted file changes and the clock-driven retry.
Send observations to the bound Kernel. Report publication errors to stderr.

#### References

AN-S-3337 and AN-T-2958.

### Read and change exact Atom carriers and rebuild the selected Project scope

#### Guarantee

Read authored Atom text only for the bound Project and selected revision.
Update the addressed Draft in place through lifecycle and preserve its
identity. Report stale writes. A Graph rebuild refreshes the Realization
Graph. A Project database rebuild captures Project input from source.

```python trace
declare_trace_contract(action='run_console_source_operation', cases={'failed': {'forbid_effect': ('C68.console',)},
 'succeeded': {'must_effect': (('C68.console',
                                'console_source_operation_completed'),)}})
```

### Read the selected Atom carrier

#### Guarantee

Resolve a stable ID to Current and an exact reference to its revision.
Read only the admitted carrier under the Project root. Return exact
history references and relations for the selected revision. Include
links for the exact reference. Also include links for the stable ID
when the selected revision is Current. For Draft removal controls, return
only the relations written in the selected carrier's Header.
Return Current Ticket Status options through the lifecycle policy. Use
configured Status values only from the selected generation's Model.

```python trace
declare_trace_contract(action='read_console_atom_carrier', cases={'current': {'must_effect': (('C68.carrier', 'guarded_read'),
                             ('C68.document', 'returned', {'selector': 'current', 'incoming': 'selected_revision'}))},
 'exact': {'must_effect': (('C68.carrier', 'guarded_read'),
                           ('C68.document', 'returned', {'selector': 'exact', 'incoming': 'selected_revision'}))},
 'failed': {'forbid_effect': ('result',)}})
```

### Rebuild the selected scope

#### Guarantee

Run a graph-only Worker for a Graph rebuild and admit its result without
replacing Atom and Model rows. Run a source capture and Model compilation
for a full database rebuild. Preserve the last admitted Model and report
diagnostics if the source Model fails validation. Report an unavailable
graph configuration.

```python trace
declare_trace_contract(action='rebuild_console_generation', cases={'database_ready': {'must_effect': (('C69.source', 'captured'),
                                    ('C71.generation', 'admitted'))},
 'failed': {'forbid_effect': ('result',)},
 'graph_ready': {'forbid_effect': ('C71.atoms', 'C71.model'),
                 'must_effect': (('C69.graph', 'built'), ('C71.graph', 'admitted'))}})
```

### Load the compiled Model at startup

Ask the database owner for the admitted compiled Model in
`.anechoic_runtime/assets/generated_model.json` before Project Spec ingestion.
Report why a missing, invalid, or unbound asset selected the image Model.
Wait for the bound Project Spec snapshot in DuckDB. Pass that snapshot to
the compiler and the selected Model as its bootstrap input.
Publish readiness after Kernel admits the Model and Structure together.
Forward the staged Model descriptor digest in the Kernel admission receipt.
