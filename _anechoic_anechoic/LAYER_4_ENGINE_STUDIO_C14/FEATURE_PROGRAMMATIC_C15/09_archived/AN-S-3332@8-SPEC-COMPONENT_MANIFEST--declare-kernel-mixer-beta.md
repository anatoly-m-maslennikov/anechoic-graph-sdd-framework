---
atom_family: SPEC
atom_id: AN-S-3332
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
state:
  status: "archived"
  version: 8
  updated_at: '2026-11-29T19:27:54.560424+00:00'
---
## Summary

Declare Kernel Mixer Beta

## Purpose

Contain Beta's Database Server and the read-only Model and Structure Hosts
in one local Kernel process. The Backend starts and stops that process;
the Database Server owns its storage and serves the private API.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C67',
    name='Kernel Mixer Beta',
    viewpoint_whitelist=['DES', 'SPEC', 'SWD/INTERNAL_API/IPC'],
)
```

## Component Boundaries

```python
{'code': {'imports': ['analysis_sql.query.query_engine.connect']},
 'io': {'server': {'previous_image_beta_claim_selection': {
                       'transport': 'cli', 'runner': 'managed_python',
                       'path': 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/KERNEL_MIXER_beta_C67/model_claim_selection__pub.py',
                       'arguments': ['/beta_selector.py'],
                       'input': 'JSON array of filename, status, subject rows'},
                   'database_api': {'component': 'C71',
                                    'transport': 'http',
                                    'socket': 'private Unix socket',
                                    'module': 'KERNEL_MIXER_beta_C67.DATABASE_SERVER_beta_C71.DATABASE_SERVER_beta_C71__shared',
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

Apply AN-S-5191 to the Model and Structure replies.

#### References

AN-S-3332, AN-S-3335, AN-S-3343, and AN-S-3344.
