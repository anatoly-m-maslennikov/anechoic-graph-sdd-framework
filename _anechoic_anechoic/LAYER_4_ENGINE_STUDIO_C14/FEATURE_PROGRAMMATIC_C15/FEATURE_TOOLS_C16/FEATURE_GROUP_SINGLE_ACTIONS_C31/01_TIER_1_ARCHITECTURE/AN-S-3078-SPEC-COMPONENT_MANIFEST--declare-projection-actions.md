---
atom_family: SPEC
atom_id: AN-S-3078
container:
  component: C31
tier: 1
context:
  template: component_manifest
  lens: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3078@8
  - AN-S-3078@9
state:
  status: active
  version: 10
  updated_at: '2026-12-03T15:57:34.713464+00:00'
---
## Summary

Declare PROJECTION_ACTIONS

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C37',
    name='PROJECTION_ACTIONS',
    lens_whitelist=['DES', 'DevOps', 'QA', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'exports': {
                      'contracts._contract_graph_qualification._conditional_target': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_bindings._catalog_roots': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_bindings._declared_instance_binding': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_bindings._lexical_term_binding': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_bindings._raw_selector_binding': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_bindings._root_name': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_bindings._scope_unit_declaration_contexts': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_common._source_ref': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_relations._inverse_views': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_relations._relation_parts': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_targets._declaration_target': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contract_graph_targets._target': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'subjects.current_subject_common.Record': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_common._identifier': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_common._is_declaration': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_common._is_relation_definition': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_common._view': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_common.subject_facts': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_formal._formal_relations': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_formal._source_sets': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_relation_paths.NarrowingRelationPaths': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_targets._NAMESPACE_ROOTS': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_targets._has_selection': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit']},
                      'subjects.current_subject_targets._model_target': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_targets._relation_definition_target': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_targets._target_kind': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.current_subject_targets.namespace_local_expression': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'GENERATE_ENTITY_GRAPH__shared._claims': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests']},
                      'GENERATE_ENTITY_GRAPH__shared._clause': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests']},
                      'GENERATE_ENTITY_GRAPH__shared._formal_fence': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests']},
                      'GENERATE_ENTITY_GRAPH__shared._native_constraints': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/references']},
                      'GENERATE_ENTITY_GRAPH__shared._rule_groups': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/origins']},
                      'GENERATE_ENTITY_GRAPH__shared.build_subject_audits': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/audits']},
                      'GENERATE_ENTITY_GRAPH__shared.build_subject_projection_data': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/parity',
                                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/audits',
                                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/data',
                                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/origins',
                                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/views']},
                      'GENERATE_ENTITY_GRAPH__shared.compose_contract_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/current',
                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/narrowing',
                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/parity',
                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/references']},
                      'GENERATE_ENTITY_GRAPH__shared.compose_current_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/current',
                                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/trees']},
                      'GENERATE_ENTITY_GRAPH__shared.compose_declaration_catalog': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests']},
                      'GENERATE_ENTITY_GRAPH__shared.compose_enhanced_current_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/data',
                                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/references']},
                      'GENERATE_ENTITY_GRAPH__shared.compose_narrowing_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/current']},
                      'GENERATE_ENTITY_GRAPH__shared.extract_claim_constraints': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/narrowing',
                                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/parity',
                                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/data',
                                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/references']},
                      'GENERATE_ENTITY_GRAPH__shared.preview_constraints_from_paths': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests']},
                      'GENERATE_ENTITY_GRAPH__shared.readable_entity_tree': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests']},
                      'GENERATE_ENTITY_GRAPH__shared.render_contract_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/parity']},
                      'GENERATE_ENTITY_GRAPH__shared.render_declarations': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests']},
                      'GENERATE_ENTITY_GRAPH__shared.render_inherency': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests']},
                      'GENERATE_ENTITY_GRAPH__shared.render_model': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/data',
                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/references']},
                      'GENERATE_ENTITY_GRAPH__shared.render_primary_projection': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/data',
                                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/origins']},
                      'GENERATE_ENTITY_GRAPH__shared.render_subject_audit': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/audits']},
                      'GENERATE_ENTITY_GRAPH__shared.resolve_relation_authorities': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests']},
                      'GENERATE_ENTITY_GRAPH__shared.select_model_subjects': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/audits']},
                      'GENERATE_ENTITY_GRAPH__shared.subject_projection_views': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests',
                                                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/views']},
                      'GENERATE_ENTITY_GRAPH__tests.contracts.contracts__shared.body': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/contracts/bindings',
                                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/contracts/native',
                                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/contracts/relations']},
                      'GENERATE_ENTITY_GRAPH__tests.contracts.contracts__shared.carrier': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/contracts/bindings',
                                                                                                       'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/contracts/native',
                                                                                                       'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/contracts/relations']},
                      'GENERATE_ENTITY_GRAPH__tests.contracts.contracts__shared.scope_context_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/contracts/bindings',
                                                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/contracts/native',
                                                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/contracts/relations']},
                      'claims.claims__shared._native_constraints': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/references',
                                                                                'C37']},
                      'claims.claims__shared.constraints_for': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'claims.claims__shared.extract_claim_constraints': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/narrowing',
                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/parity',
                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/data',
                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/references',
                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core',
                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current',
                                                                                      'C37']},
                      'claims.claims__shared.native_declaration': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'claims.helpers.helpers__shared._helper_records': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'claims.helpers.helpers__shared._native_count': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims',
                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims/rules']},
                      'claims.helpers.helpers__shared._native_special': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'claims.primitives.primitives__shared._COUNT': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims/helpers']},
                      'claims.primitives.primitives__shared._OPERATOR_SUBJECT': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims/helpers']},
                      'claims.primitives.primitives__shared._count': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims/helpers']},
                      'claims.primitives.primitives__shared._named_property_count': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims',
                                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims/helpers',
                                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims/rules']},
                      'claims.primitives.primitives__shared._record': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims',
                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims/helpers',
                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims/rules']},
                      'claims.primitives.primitives__shared._sibling_order': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims/helpers']},
                      'claims.primitives.primitives__shared.claim_fenced_blocks': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims',
                                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'claims.primitives.primitives__shared.claim_prose': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims',
                                                                                       'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'claims.primitives.primitives__shared.claim_python_blocks': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims',
                                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core',
                                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'claims.primitives.primitives__shared.has_prose_claim': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims',
                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'claims.primitives.primitives__shared.section_text': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'claims.rules.rules__shared._native_entity': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'claims.rules.rules__shared._native_entity_dependents': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'claims.rules.rules__shared._native_entity_population': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'claims.rules.rules__shared._native_property': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'claims.rules.rules__shared._native_property_dependents': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'claims.rules.rules__shared._native_property_fallbacks': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'claims.rules.rules__shared._native_property_rules': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'claims.rules.rules__shared._native_property_scalar': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'claims.rules.rules__shared._native_relation': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/claims']},
                      'contracts.contracts__shared._catalog_roots': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contracts__shared._conditional_target': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core',
                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit']},
                      'contracts.contracts__shared._declaration_target': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contracts__shared._declared_instance_binding': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contracts__shared._inverse_views': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contracts__shared._lexical_term_binding': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contracts__shared._raw_selector_binding': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contracts__shared._relation_parts': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contracts__shared._root_name': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contracts__shared._scope_unit_declaration_contexts': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core']},
                      'contracts.contracts__shared._source_ref': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core',
                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/projection',
                                                                              'C37']},
                      'contracts.contracts__shared._target': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit']},
                      'contracts.core.core__shared.compose_contract_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/current',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/narrowing',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/parity',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/references',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/projection',
                                                                                         'C37']},
                      'declarations.declarations__shared.Record': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit',
                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/projection']},
                      'declarations.declarations__shared._view': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit',
                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/projection']},
                      'declarations.declarations__shared.compose_declaration_catalog': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                                    'C37']},
                      'declarations.declarations__shared.resolve_relation_authorities': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                                     'C37']},
                      'declarations.views.views__shared.named_selection_reference': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                                 'C37']},
                      'declarations.views.views__shared.primary_tree': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts',
                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/views',
                                                                                    'C37']},
                      'declarations.views.views__shared.read_edges': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts',
                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/views',
                                                                                  'C37']},
                      'declarations.views.views__shared.read_nodes': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts',
                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/views',
                                                                                  'C37']},
                      'declarations.views.views__shared.readable_entity_tree': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                            'C37']},
                      'declarations.views.views__shared.render_declarations': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                           'C37']},
                      'declarations.views.views__shared.render_inherency': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                        'C37']},
                      'declarations.views.views__shared.render_model': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/data',
                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/references',
                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                    'C37']},
                      'subjects.audit.audit__shared.build_subject_audits': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/audits',
                                                                                        'C37']},
                      'subjects.audit.audit__shared.render_subject_audit': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/audits',
                                                                                        'C37']},
                      'subjects.audit.audit__shared.select_model_subjects': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/audits',
                                                                                         'C37']},
                      'subjects.current.current__shared.compose_current_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/current',
                                                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/trees',
                                                                                             'C37']},
                      'subjects.current.current__shared.compose_enhanced_current_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/data',
                                                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/surface/references',
                                                                                                      'C37']},
                      'subjects.current.current__shared.compose_narrowing_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/current',
                                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core',
                                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/projection',
                                                                                               'C37']},
                      'subjects.projection.projection__shared': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                             'C37']},
                      'subjects.projection.projection__shared.build_subject_projection_data': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/parity',
                                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/audits',
                                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/data',
                                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/origins',
                                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/views',
                                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit',
                                                                                                           'C37']},
                      'subjects.subjects__shared.NarrowingRelationPaths': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared.Record': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared._NAMESPACE_ROOTS': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared._formal_relations': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared._has_selection': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts',
                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts/core',
                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit']},
                      'subjects.subjects__shared._identifier': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared._is_declaration': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared._is_relation_definition': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared._model_target': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts',
                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit',
                                                                              'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared._relation_definition_target': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared._source_sets': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared._target_kind': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts',
                                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit',
                                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared._view': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared.namespace_local_expression': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/contracts',
                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/audit',
                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.subjects__shared.subject_facts': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/subjects/current']},
                      'subjects.views.views__shared.render_primary_projection': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/data',
                                                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/origins',
                                                                                             'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                             'C37']},
                      'subjects.views.views__shared.subject_projection_views': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/views',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37',
                                                                                            'C37']},
                      'contracts.contracts__shared._clause': {'private': ['C37']},
                      'contracts.contracts__shared.render_contract_graph': {'private': ['C37',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/graphs/parity']},
                      'subjects.projection.projection__shared._rule_groups': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/FEATURE_TOOLS/FEATURE_GROUP_SINGLE_ACTIONS_C31/GENERATE_ENTITY_GRAPH_C37/GENERATE_ENTITY_GRAPH__tests/subjects/origins']}},
          'imports': [
                      'contracts.contracts__shared._clause',
                      'contracts.contracts__shared.render_contract_graph',
                      'subjects.projection.projection__shared._rule_groups',
                      'artifact_metadata.SETTINGS_PATH',
                      'artifact_metadata.atomic_write',
                      'artifact_metadata.current_timestamp',
                      'artifact_metadata.repository_root',
                      'contracts._contract_graph_qualification._conditional_target',
                      'contracts.contract_graph_bindings._catalog_roots',
                      'contracts.contract_graph_bindings._declared_instance_binding',
                      'contracts.contract_graph_bindings._lexical_term_binding',
                      'contracts.contract_graph_bindings._raw_selector_binding',
                      'contracts.contract_graph_bindings._root_name',
                      'contracts.contract_graph_bindings._scope_unit_declaration_contexts',
                      'contracts.contract_graph_common._source_ref',
                      'contracts.contract_graph_relations._inverse_views',
                      'contracts.contract_graph_relations._relation_parts',
                      'contracts.contract_graph_targets._declaration_target',
                      'contracts.contract_graph_targets._target',
                      'subjects.current_subject_common.Record',
                      'subjects.current_subject_common._identifier',
                      'subjects.current_subject_common._is_declaration',
                      'subjects.current_subject_common._is_relation_definition',
                      'subjects.current_subject_common._view',
                      'subjects.current_subject_common.subject_facts',
                      'subjects.current_subject_formal._formal_relations',
                      'subjects.current_subject_formal._source_sets',
                      'subjects.current_subject_relation_paths.NarrowingRelationPaths',
                      'subjects.current_subject_targets._NAMESPACE_ROOTS',
                      'subjects.current_subject_targets._has_selection',
                      'subjects.current_subject_targets._model_target',
                      'subjects.current_subject_targets._relation_definition_target',
                      'subjects.current_subject_targets._target_kind',
                      'subjects.current_subject_targets.namespace_local_expression',
                      'claims.claims__shared._native_constraints',
                      'claims.claims__shared.extract_claim_constraints',
                      'contracts.core.core__shared.compose_contract_graph',
                      'subjects.current.current__shared.compose_current_graph',
                      'subjects.current.current__shared.compose_enhanced_current_graph',
                      'subjects.current.current__shared.compose_narrowing_graph',
                      'declarations.declarations__shared.resolve_relation_authorities',
                      'declarations.declarations__shared.compose_declaration_catalog',
                      'declarations.views.views__shared.render_declarations',
                      'subjects.audit.audit__shared.select_model_subjects',
                      'subjects.audit.audit__shared.build_subject_audits',
                      'subjects.audit.audit__shared.render_subject_audit',
                      'subjects.projection.projection__shared',
                      'declarations.views.views__shared.readable_entity_tree',
                      'subjects.views.views__shared.subject_projection_views',
                      'contracts.contracts__shared._source_ref',
                      'declarations.views.views__shared.primary_tree',
                      'declarations.views.views__shared.read_edges',
                      'declarations.views.views__shared.read_nodes',
                      'FEATURE_TOOLS__shared.SETTINGS_PATH',
                      'FEATURE_TOOLS__shared.atomic_write',
                      'FEATURE_TOOLS__shared.current_timestamp',
                      'FEATURE_TOOLS__shared.repository_root',
                      'declarations.views.views__shared.named_selection_reference',
                      'declarations.views.views__shared.render_inherency',
                      'declarations.views.views__shared.render_model',
                      'PROJECT_SUPPORT.RUNTIME_SUPPORT.RUNTIME_SUPPORT__shared.run_process',
                      'subjects.projection.projection__shared.build_subject_projection_data',
                      'subjects.views.views__shared.render_primary_projection']},
 'io': {'server': {'contract_graph': {'module': 'FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.GENERATE_ENTITY_GRAPH_C37.render_contract_graph',
                                      'transport': 'cli'},
                   'entity_tree': {'module': 'FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.GENERATE_ENTITY_GRAPH_C37.render_entity_tree',
                                   'transport': 'cli'},
                   'subject_projections': {'module': 'FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.GENERATE_ENTITY_GRAPH_C37.render_subject_projections',
                                           'transport': 'cli'}}}}
```

## Component Contract

### Govern Projection effects

#### Claim

##### Formal Claim

```lean
import Lean

namespace ProjectionActionsContract

inductive Intent where
  | describe
  | generate
  | persist
  deriving DecidableEq

structure DestinationEvidence where
  explicitPath : Bool
  unambiguousConfiguredPath : Bool
  inRegisteredProjectionRoot : Bool
  escapesThroughSymlink : Bool
  pathTraversal : Bool
  withinGovernedAtomOrJournalAuthority : Bool
  deriving DecidableEq

structure WriteRequest where
  intent : Intent
  exactFrontierSelected : Bool
  destination : DestinationEvidence
  makesProjectionAuthoritative : Bool
  oneCarrierForSelectedFrontier : Bool
  atomicReplacement : Bool
  deriving DecidableEq

def admitsDerivedWrite (request : WriteRequest) : Bool :=
  let destination := request.destination
  request.intent == .persist &&
    request.exactFrontierSelected &&
    (destination.explicitPath || destination.unambiguousConfiguredPath) &&
    destination.inRegisteredProjectionRoot &&
    !destination.escapesThroughSymlink &&
    !destination.pathTraversal &&
    !destination.withinGovernedAtomOrJournalAuthority &&
    !request.makesProjectionAuthoritative &&
    request.oneCarrierForSelectedFrontier &&
    request.atomicReplacement

theorem describeHasNoWrite (request : WriteRequest) :
    admitsDerivedWrite { request with intent := .describe } = false := rfl

theorem ordinaryGenerationHasNoWrite (request : WriteRequest) :
    admitsDerivedWrite { request with intent := .generate } = false := rfl

theorem refusesAuthoritativeProjection (request : WriteRequest) :
    admitsDerivedWrite { request with makesProjectionAuthoritative := true } = false := by
  simp [admitsDerivedWrite]

theorem writeRequiresRegisteredDestination (request : WriteRequest)
    (admitted : admitsDerivedWrite request = true) :
    request.destination.inRegisteredProjectionRoot = true := by
  simp [admitsDerivedWrite] at admitted
  grind

theorem deniesSymlinkEscape (request : WriteRequest)
    (escapes : request.destination.escapesThroughSymlink = true) :
    admitsDerivedWrite request = false := by
  simp [admitsDerivedWrite, escapes]

theorem deniesGovernedAuthorityDestination (request : WriteRequest)
    (governed : request.destination.withinGovernedAtomOrJournalAuthority = true) :
    admitsDerivedWrite request = false := by
  simp [admitsDerivedWrite, governed]

theorem writeRequiresOneAtomicReplacement (request : WriteRequest)
    (admitted : admitsDerivedWrite request = true) :
    request.oneCarrierForSelectedFrontier = true ∧ request.atomicReplacement = true := by
  simp [admitsDerivedWrite] at admitted
  grind

end ProjectionActionsContract
```

## Semantics

Projection lineage connects derived output to the Project sources that
govern it.
