---
atom_family: SPEC
atom_id: AN-S-3332
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3332@10
state:
  status: "active"
  version: 11
  updated_at: '2026-12-01T16:33:59.349794+00:00'
---
## Summary

Declare Kernel Mixer Beta

## Purpose

Contain Beta's Database Server and the read-only Model and Structure Hosts
in one local Kernel process. The Backend starts and stops that process;
the Database Server owns its storage and serves the private API.
C67 is a peer-closed Runtime at layer 1 under C15. C71 is a
peer-closed Component at layer 0 inside C67.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C67',
    layer=4,
    name='Kernel Mixer Beta',
    viewpoint_whitelist=['DES', 'SPEC', 'SWD/INTERNAL_API/IPC'],
)
```

## Component Boundaries

```python
{'process': {'runtime': True,
             'layer': 1,
             'peer_access': 'peer-closed',
             'entry_points': ['database_api']},
 'code': {'peer_access': 'peer-closed', 'imports': ['analysis_sql.query.query_engine.connect']},
 'io': {'server': {'previous_image_beta_claim_selection': {
                       'transport': 'cli', 'runner': 'managed_python',
                       'path': 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_beta_C67/model_claim_selection__pub.py',
                       'arguments': ['/beta_selector.py'],
                       'input': 'JSON array of filename, status, subject rows'},
                   'database_api': {'component': 'C71',
                                    'transport': 'http',
                                    'socket': 'private Unix socket',
                                    'module': 'FEATURE_PROGRAMMATIC.KERNEL_MIXER_beta_C67.'
                                              'DATABASE_SERVER_beta_C71.DATABASE_SERVER_beta_C71__shared',
                                    'routes': {'health': 'GET /health',
                                               'schema': 'GET /schema',
                                               'ingestion_issues': 'GET '
                                                                   '/ingestion/issues',
                                               'replace_ingestion_issues': 'PUT '
                                                                           '/ingestion/issues',
                                               'query': 'POST /database',
                                               'workspace': 'POST '
                                                            '/workspace',
                                               'rebuild_results': 'POST '
                                                                  '/results/rebuild',
                                               'admit': 'PUT /generation',
                                               'reuse': 'GET '
                                                        '/generation/reuse',
                                               'refresh_reuse': 'PUT /generation/reuse',
                                               'publish_archive': 'PUT /generation/archive',
                                               'publish_compiler': 'PUT /generation/compiler',
                                               'read_spec_snapshot': 'POST /database/read',
                                               'publish_spec_snapshot': 'POST /database/write',
                                               'flow_events': 'POST '
                                                              '/flow/events',
                                               'admit_native': 'PUT '
                                                               '/generation/native',
                                               'admit_native_delta': 'PUT '
                                                                     '/generation/native-delta',
                                               'model': 'GET /model',
                                               'structure': 'GET '
                                                            '/structure'}}}},
 'state': {'reads': ['bound Project instance and accepted generation'],
           'writes': ['process-local Database Server connection and '
                      'lock']}}
```

## Component Contract

### Serve an admitted Beta Project generation

#### Guarantee

Keep the Database Server and the Model and Structure Hosts within the
Kernel process. Bind the server to one Project instance. Admit the paired
artifacts and Project snapshot as one generation; retain the prior generation
if admission fails.

Seal ordered Spec rows and their generation before Model admission.
Authorize each bounded write with the selected Project write grant.
Use the same committed Spec generation to build Model and Structure.

Validate accepted Model descriptor bytes against the C15 binding
contract. The Spec Engine owns Model compilation and execution.
Apply AN-S-5191 to the Model and Structure replies.

#### References

AN-S-3332, AN-S-3335, AN-S-3343, and AN-S-3344.