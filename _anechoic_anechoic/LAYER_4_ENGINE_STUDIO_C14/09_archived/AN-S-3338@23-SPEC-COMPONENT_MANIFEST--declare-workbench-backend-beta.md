---
atom_family: SPEC
atom_id: AN-S-3338
container:
  component: C14
tier: 4
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: archived
  version: 23
  updated_at: '2026-11-25T14:39:31Z'
---
## Summary

Declare Workbench Backend Beta

## Formal manifest

```python
from anechoic.formal_claims import declare_entity
from anechoic.model import ComponentManifest

declare_entity(
    entity_name='Component Manifest',
    instance=ComponentManifest(
        component_id='C70',
        name='Workbench Backend Beta',
        viewpoint_whitelist=['DES', 'SPEC'],
        boundaries={'code': {'imports': {'only': ['WORKBENCH_BACKEND_beta_C70__shared.open_warm_worker']}},
         'io': {'server': {'shared_workbench_api': {'transport': 'http',
                                                    'socket': 'private Unix socket',
                                                    'runner': 'managed_python',
                                                    'module': 'WORKBENCH_BACKEND_beta_C70.shared_runtime',
                                                    'arguments': ['--socket',
                                                                  '<socket>',
                                                                  '--host-settings',
                                                                  '<config>',
                                                                  'optional --peer-owner-socket <socket>'],
                                                    'routes': {'GET /health': 'health',
                                                               'GET /tools': 'tools',
                                                               'POST /selection': 'selection',
                                                               'POST /tools': 'tool_call'}},
                           'beta_backend_lifecycle_failures': {'outcomes': {
                               'write_unknown': {
                                   'must_effect': (
                                       ('C70.write_outcome', 'unknown'),
                                   ),
                                   'forbid_effect': ('C70.write_request', 'C70.projection'),
                               },
                               'projection_rejected': {
                                   'must_effect': (
                                       ('C70.write_outcome', 'known'),
                                       ('C70.projection', 'failed'),
                                   ),
                                   'forbid_effect': ('C70.write_request',),
                               },
                               'worker_projection_failed': {
                                   'must_effect': (('C70.projection', 'failed'),),
                                   'forbid_effect': ('C70.write_request',),
                               },
                               'write_blocked': {
                                   'must_effect': (
                                       ('C70.write_request', 'rejected'),
                                   ),
                                   'forbid_effect': ('C70.write_outcome', 'C70.projection'),
                               },
                           }},
                           'beta_backend_rebuild_projection': {'outcomes': {
                               'succeeded': {'must_effect': [('C68.replacement_ids', 'returned')]},
                           }},
                           'beta_backend_tool_call': {'outcomes': {
                               'succeeded': {'must_effect': [('C70.raw_tool_result', 'returned')]},
                               'failed': {'must_effect': [('C70.tool_call_failure', 'reported')]},
                           }},
                           'shared_peer_owner': {'transport': 'newline-delimited JSON over private Unix socket',
                                                 'runner': 'managed_python',
                                                 'module': 'WORKBENCH_BACKEND_beta_C70.shared_peer_owner',
                                                 'arguments': ['--socket', '<socket>', '--host-settings', '<config>'],
                                                 'operations': ['status', 'lease'],
                                                 'lease': 'admitted binding and start flag until release or disconnect',
                                                 'recovery': 're-admit an idle loaded Project after a Kernel or Orchestrator exit'},
                           'workbench_api': {'transport': 'http',
                                             'socket': 'private Unix socket',
                                             'runner': 'managed_python',
                                             'module': 'WORKBENCH_BACKEND_beta_C70.runtime',
                                             'routes': ['GET /health',
                                                        'GET /tools',
                                                        'POST /tools',
                                                        'GET /jobs/worker-runs'],
                                             'process_roles': ['combined', 'peer-owner', 'api'],
                                             'admission': 'peer-owner marks admission on the private runtime path',
                                             'recovery': 'restart peer-owner after a core exit and re-admit before API starts',
                                             'optional_arguments': ['--role', '<combined-peer-owner-or-api>', '--watch-code', '--workbench-storage', '<disk-or-memory>',
                                                                    '--project-name', '<admitted-name>', '--workbench-public-url', '<configured-Workbench-page>',
                                                                    '--journal-storage', '<files-or-duckdb>',
                                                                    '--journal-relative', '<admitted-relative-path>',
                                                                    '--result-ttl-seconds', '<seconds>']}},
                'client': {'database': {'component': 'C71', 'transport': 'http',
                             'disk_argument': ['--database-path', '<bound-Project-file>'],
                             'schema': 'GET /schema',
                             'workspace': 'POST /workspace',
                             'query': 'POST /database',
                             'result_options': ['preview', 'result_delivery', 'result_format'],
                             'run_save_options': ['save', 'name'],
                             'query_history_operations': ['query_log_list', 'query_log_get'],
                             'saved_query_operations': ['query_load', 'query_saved_list', 'view_save'],
                             'rebuild_results': 'POST /results/rebuild'},
                           'warm_worker': {'component': 'C69', 'interface': 'warm_ticket_delta',
                                           'lifetime': 'one per shared peer owner or standalone runtime'},
                           'jobs': {'component': 'C68', 'transport': 'http',
                                    'routes': ['GET /jobs/worker-runs', 'POST /jobs/build', 'POST /jobs/abort', 'POST /jobs/lifecycle']},
                           'project_admission': {'component': 'C53',
                                                 'interface': 'project_admission'}}},
         'state': {'reads': ['admitted Project binding', 'shared host settings'],
                   'writes': ['peer owner keeps bounded Project peer leases in memory',
                              'Backend keeps recent Project identities for health reporting']}},
    ),
)
```
