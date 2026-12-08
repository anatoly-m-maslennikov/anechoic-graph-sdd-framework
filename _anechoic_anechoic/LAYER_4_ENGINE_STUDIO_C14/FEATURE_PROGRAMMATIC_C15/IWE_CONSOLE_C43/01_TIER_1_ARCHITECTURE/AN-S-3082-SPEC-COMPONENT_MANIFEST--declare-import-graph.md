---
atom_family: SPEC
atom_id: AN-S-3082
container:
  component: C43
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3082@45
  - AN-S-3082@44
  - AN-S-3082@43
  - AN-S-3082@42
  - AN-S-3082@41
  - AN-S-3082@39
  - AN-S-3082@40
state:
  status: active
  version: 46
  updated_at: '2026-12-02T10:07:39.235550+00:00'
---
## Summary

Declare IMPORT_GRAPH

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C61',
    name='IMPORT_GRAPH',
    viewpoint_whitelist=['DES', 'QA', 'SWD'],
)
```

## Component Boundaries

```python
{'code': {'exports': {
 'realization_graph': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
 'stg_boundaries': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
 'STATE_ANALYSIS.STATE_ANALYSIS__shared': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/state']},'FEATURE_IMPORT_GRAPH_C61__tests.FEATURE_IMPORT_GRAPH_C61__tests__shared.run_provider': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'RESOLUTION.RESOLUTION__shared.resolve_realization': {'private': ['parent',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'RESOLUTION.analysis_inputs.analysis_inputs': {'private': ['parent']},
                      'RESOLUTION.code_access_occurrences.code_access_occurrences': {'private': ['parent',
                                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'RESOLUTION.graph_inputs._git_selection_witness': {'private': ['parent']},
                      'RESOLUTION.graph_inputs.graph_input_signature': {'private': ['parent',
                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared.ImportSite': {'private': ['parent',
                                                                                       'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION',
                                                                                       'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/projection/imports']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared.Source': {'private': ['parent',
                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION',
                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/projection/imports',
                                                                                   'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/projection/trace']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._RESOLUTION_INPUTS': {'private': ['parent',
                                                                                               'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._discover': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._event_path': {'private': ['parent',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._git_ignored': {'private': ['parent',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION',
                                                                                         'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._iter_files': {'private': ['parent',
                                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._relative': {'private': ['parent']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._root_path': {'private': ['parent',
                                                                                       'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._stat_signature': {'private': ['parent',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/STATE_ANALYSIS',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared.capture': {'private': ['parent',
                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests',
                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared.excluded_source_path': {'private': ['parent']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared.relevant_change': {'private': ['parent',
                                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'SOURCE_CAPTURE.web_imports._FRONTEND': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.web_imports._SCANNER': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.web_imports._WEB': {'private': ['parent',
                                                                      'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.web_imports.lookup_web': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.web_imports.scan_web': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'STATE_ANALYSIS.STATE_ANALYSIS__shared._CHECKER': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'STATE_ANALYSIS.STATE_ANALYSIS__shared._LANGUAGES': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'STATE_ANALYSIS.STATE_ANALYSIS__shared._SourceVersionChanged': {'private': ['parent']},
                      'STATE_ANALYSIS.STATE_ANALYSIS__shared._policy': {'private': ['parent']},
                      'STATE_ANALYSIS.STATE_ANALYSIS__shared._read': {'private': ['parent']},
                      'STATE_ANALYSIS.STATE_ANALYSIS__shared.analyze_state': {'private': ['parent']},
                      'STATE_ANALYSIS.STATE_ANALYSIS__shared.prepare_state_inputs': {'private': ['C61', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/state']},
                      'STATE_ANALYSIS.STATE_ANALYSIS__shared.check_state_inputs': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/analysis', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/state']},
                      'STATE_ANALYSIS.WEB_STATE.WEB_STATE__shared._SCANNER': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'STATE_ANALYSIS.WEB_STATE.WEB_STATE__shared.web_state_cases': {'private': ['C61',
                                                                                                 'parent',
                                                                                                 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/state']},
                      'WORKFLOW_FACTS.WORKFLOW_FACTS__shared.UnsupportedReuse': {'private': ['parent']},
                      'WORKFLOW_FACTS.WORKFLOW_FACTS__shared.find_reuse_region': {'private': ['parent']},
                      'WORKFLOW_FACTS.WORKFLOW_FACTS__shared.lower_reuse': {'private': ['parent']},
                      'import_graph__shared': None,
                      'import_graph__shared.ImportSite': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests']},
                      'import_graph__shared.PACKAGE_SUFFIX': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/projection/trace']},
                      'import_graph__shared.SUFFIX': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/projection/trace']},
                      'import_graph__shared.Source': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests']},
                      'import_graph__shared._read_pins': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/projection/trace']},
                      'import_graph__shared.capture': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'import_graph__shared.code_access_occurrences': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'import_graph__shared.compile_workflow': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'import_graph__shared.git_ignored': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'import_graph__shared.graph_input_signature': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'import_graph__shared.is_trace_path': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests',
                                                                        'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/projection/trace']},
                      'import_graph__shared.native_trace_rows': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests',
                                                                            'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_BACKEND/FEATURE_IWE_CONSOLE_BACKEND__tests/projection/trace']},
                      'import_graph__shared.relevant_change': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'import_graph__shared.resolve_realization': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'import_graph__shared.run_graph_build': {'shared': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests',
                                                                          'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'import_graph__shared.web_state_cases': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'realization_graph_cli._options': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'trace_bindings.native_trace_snapshot': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'stg_boundaries.prepare_boundaries': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'realization_graph_cli': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization', 'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests']},
                      'dependency_resolution.Dependencies': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._rust_binary': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/RESOLUTION']},
                      'SOURCE_CAPTURE.source_parser._parse': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'SOURCE_CAPTURE.web_imports_capture.read_web_items': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'rust_source_capture._read_stage': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'rust_source_capture.capture_sources': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/SOURCE_CAPTURE']},
                      'analysis.analysis__shared.python_code_units': {'private': ['C61',
                                                                                  'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/code_analysis']},
                      'analysis.analysis__shared.python_context_restoration': {'private': ['C61',
                                                                                           'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/code_analysis']},
                      'analysis.analysis__shared.python_import_order': {'private': ['C61',
                                                                                    'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/code_analysis']},
                      'analysis.analysis__shared.measure_code': {'private': ['C61']},
                      'analysis.analysis__shared.open_analysis': {'private': ['C61']},
                      'analysis.analysis__shared.read_python_code_units': {'private': ['C61']},
                      'web_analysis.web_analysis__shared.web_export_aliases': {'private': ['C61']},
                      'web_analysis.web_analysis__shared.web_import_review': {'private': ['C61']},
                      'call_graph.project_call_sites': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'realization_graph._web_code_units': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'stg_projection__pub': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                      'realization_graph_cli.main': {'private': ['LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IMPORT_GRAPH_C61/FEATURE_IMPORT_GRAPH_C61__tests/realization']},
                     },
          'imports': {'only': [
 'realization_graph',
 'stg_boundaries',
 'STATE_ANALYSIS.STATE_ANALYSIS__shared','realization_contracts.source_graph.source_graph__shared.python_code_units',
                               'CS7',
                               'ADAPTERS_C30__shared.UniqueSafeLoader',
                               'ADAPTERS_C30__shared.check_yaml_resources',
                               'ADAPTERS_C30__shared.parse_structure',
                               'ADAPTERS_C30__shared.realization_component_paths',
                               'ADAPTERS_C30__shared.formal_claim_fences',
                               '_package__shared.compile_workflow',
                               '_package__shared.parse_workflow',
                               'structure__shared.build_code_access_ownership',
                               'import_graph__shared.capture',
                               'import_graph__shared.code_access_occurrences',
                               'import_graph__shared.compile_workflow',
                               'import_graph__shared.git_ignored',
                               'import_graph__shared.graph_input_signature',
                               'import_graph__shared.relevant_change',
                               'import_graph__shared.resolve_realization',
                               'import_graph__shared.run_graph_build',
                               'import_graph__shared.web_state_cases',
                               'realization_sources__shared.ImportSite',
                               'realization_sources__shared.Source',
                               'realization_sources__shared.SOURCE_RECORDS',
                               'code_access_client__shared.check_realization_access',
                               'stg_boundaries.prepare_boundaries',
                               'stg_lint.lint_realization',
                               'stg_measurements.measure_realization',
                               'ADAPTERS_C30__shared.CEILINGS',
                               'ADAPTERS_C30__shared.ReadContext',
                               'realization_sources__shared.PACKAGE_SUFFIX',
                               'realization_sources__shared.SUFFIX',
                               'realization_sources__shared.is_trace_path',
                               'realization_sources__shared.text_line_count',
                               'realization_sources__shared.excluded_source_path',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared.ImportSite',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared.Source',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared.capture',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared.relevant_change',
                               'RESOLUTION.code_access_occurrences.code_access_occurrences',
                               'RESOLUTION.graph_inputs.graph_input_signature',
                               'RESOLUTION.RESOLUTION__shared.resolve_realization',
                               'STATE_ANALYSIS.STATE_ANALYSIS__shared.analyze_state',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared.excluded_source_path',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._event_path',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._git_ignored',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._iter_files',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._relative',
                               'realization_contracts.realization_sources__shared.NATIVE_DEPENDENCY_LANGUAGES',
                               'realization_contracts.realization_sources__shared._file_language',
                               'realization_contracts.realization_sources__shared._suffix_language',
                               'STATE_ANALYSIS.WEB_STATE.WEB_STATE__shared.web_state_cases',
                               'SOURCE_CAPTURE.web_imports._WEB',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._root_path',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._stat_signature',
                               'STATE_ANALYSIS.STATE_ANALYSIS__shared._policy',
                               'STATE_ANALYSIS.STATE_ANALYSIS__shared.prepare_state_inputs',
                               'STATE_ANALYSIS.STATE_ANALYSIS__shared.check_state_inputs',
                               'WORKFLOW_FACTS.WORKFLOW_FACTS__shared.UnsupportedReuse',
                               'WORKFLOW_FACTS.WORKFLOW_FACTS__shared.find_reuse_region',
                               'WORKFLOW_FACTS.WORKFLOW_FACTS__shared.lower_reuse',
                               'RESOLUTION.analysis_inputs.analysis_inputs',
                               'RESOLUTION.graph_inputs._git_selection_witness',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._RESOLUTION_INPUTS',
                               'STATE_ANALYSIS.STATE_ANALYSIS__shared._SourceVersionChanged',
                               'STATE_ANALYSIS.STATE_ANALYSIS__shared._read',
                               'SOURCE_CAPTURE.web_imports.lookup_web',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._discover',
                               'STATE_ANALYSIS.STATE_ANALYSIS__shared._CHECKER',
                               'STATE_ANALYSIS.STATE_ANALYSIS__shared._LANGUAGES',
                               'SOURCE_CAPTURE.web_imports._FRONTEND',
                               'SOURCE_CAPTURE.web_imports._SCANNER',
                               'SOURCE_CAPTURE.web_imports.scan_web',
                               'STATE_ANALYSIS.WEB_STATE.WEB_STATE__shared._SCANNER',
                               'trace_bindings.native_trace_snapshot',
                               'realization_graph_cli._options',
                               'FEATURE_IMPORT_GRAPH_C61__tests.FEATURE_IMPORT_GRAPH_C61__tests__shared.run_provider',
                               'structure.realization_ownership__pub.build_code_access_ownership',
                               'structure.structure__shared.parse_structure',
                               'structure.structure__shared.read_structure',
                               'structure.structure__shared.realization_component_paths',
                               'carriers.content.content__shared.UniqueSafeLoader',
                               'carriers.content.content__shared.check_yaml_resources',
                               'realization_graph_cli',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared',
                               'dependency_resolution.Dependencies',
                               'SOURCE_CAPTURE.SOURCE_CAPTURE__shared._rust_binary',
                               'SOURCE_CAPTURE.source_parser._parse',
                               'SOURCE_CAPTURE.web_imports_capture.read_web_items',
                               'rust_source_capture._read_stage',
                               'rust_source_capture.capture_sources',
                               'runtime_contracts.runtime_contracts__shared.code_access_identity',
                               'runtime_contracts.runtime_contracts__shared.formal_spec_request',
                               'runtime_contracts.runtime_contracts__shared.check_realization_access',
                               'realization_contracts.realization_sources__shared.is_measurement_input',
                               'analysis.analysis__shared.python_code_units',
                               'analysis.analysis__shared.python_context_restoration',
                               'analysis.analysis__shared.python_import_order',
                               'analysis.analysis__shared.measure_code',
                               'analysis.analysis__shared.open_analysis',
                               'analysis.analysis__shared.read_python_code_units',
                               'web_analysis.web_analysis__shared.web_export_aliases',
                               'web_analysis.web_analysis__shared.web_import_review',
                               'runtime_contracts.runtime_contracts__shared.JsonLineClient',
                               'call_graph.project_call_sites',
                               'realization_graph._web_code_units',
                               'stg_projection__pub',
                               'realization_graph_cli.main',
                              ]}},
 'io': {'server': {'stage_realization': {
                       'transport': 'json_lines',
                       'runner': 'managed_python',
                       'module': 'FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.stg_projection__pub',
                       'operations': ['prepare', 'traces', 'measure', 'lint']},
                   'build_graph': {'transport': 'cli',
                                   'runner': 'managed_python',
                                   'module': 'IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.realization_graph_cli',
                                   'input_fields': ['root', 'config'],
                                   'optional_paired_inputs': ['structure', 'control_root'],
                                   'output_fields': ['nodes',
                                                     'occurrences',
                                                     'edges',
                                                     'test_edges',
                                                     'read_issues',
                                                     'state_effect_findings',
                                                     'code_access_findings']},
                   'build_beta_graph': {'transport': 'cli',
                                   'runner': 'managed_python',
                                   'module': 'FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.realization_graph',
                                   'input_fields': ['root', 'config'],
                                   'optional_paired_inputs': ['structure', 'control_root'],
                                   'output_fields': ['nodes',
                                                     'occurrences',
                                                     'edges',
                                                     'test_edges',
                                                     'read_issues',
                                                     'state_effect_findings',
                                                     'code_access_findings',
                                                     'code_units',
                                                     'code_unit_calls',
                                                     'antipattern_findings',
                                                     'analysis_code',
                                                     'analysis_bindings', 'analysis_pending', 'analysis_inputs'],
                                   'optional_arguments': ['--watcher-replay', '--graph-only']},
                   'analyze_committed_graph': {'transport': 'cli', 'runner': 'managed_python',
                       'module': 'FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.analysis.deferred_analysis',
                       'input': 'committed Graph and Atom analysis facts',
                       'output': 'basis-bound metrics and Lean findings'},
                   'graph_input_signature': {
                       'transport': 'cli', 'runner': 'managed_python',
                       'module': 'FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.realization_graph',
                       'arguments': ['--input-signature'],
                       'input_fields': ['root', 'config'],
                       'output': {'signature': 'SHA-256 string or null'}},
                   'import_ownership': {'transport': 'cli',
                                        'runner': 'managed_python',
                                        'module': 'LAYER_4_ENGINE_STUDIO_C14.FEATURE_PROGRAMMATIC.IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.import_ownership',
                                        'arguments': ['<project-root>']},
                   'workflow_spec': {'transport': 'cli',
                                     'runner': 'managed_python',
                                     'module': 'IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.workflow_spec',
                                     'arguments': ['<solution-atom>', 'render or check <trace>'],
                                     'output': 'Mermaid or a JSON flow check'},
                   'workflow_reuse': {'transport': 'cli',
                                      'runner': 'managed_python',
                                      'module': 'IWE_CONSOLE_C43.APP_IWE_CONSOLE.FEATURE_IMPORT_GRAPH_C61.workflow_reuse',
                                      'input_fields': ['root',
                                                       'control_root',
                                                       'graph',
                                                       'structure',
                                                       'caller',
                                                       'callee'],
                                      'optional_paired_inputs': ['first', 'last'],
                                      'output': 'JSON reuse finding'}},
        'client': [{'transport': 'cli',
                    'optional': True,
                    'command': ['lean', '--run', 'WorkflowTrace.lean'],
                    'input': 'JSON workflow model and trace'},
                   {'transport': 'cli',
                    'optional': True,
                    'command': ['lean', '--run', 'FlowComparison.lean'],
                    'input': 'JSON pair of source-derived effect sequences'},
                   {'transport': 'cli',
                    'optional': True,
                    'command': ['lean', '--run', 'ActionEffects.lean'],
                    'input': 'JSON batch of ordered state cases on stdin'},
                   {'transport': 'cli',
                    'optional': True,
                    'command': ['node',
                                'LAYER_4_ENGINE_STUDIO_C14/FEATURE_PROGRAMMATIC/IWE_CONSOLE_C43/APP_IWE_CONSOLE/FEATURE_IWE_CONSOLE_FRONTEND/scripts/import-graph-scanner.ts'],
                    'input': 'JSON source batch on stdin'},
                   {'component': 'C75',
                    'interface': 'formal_verification',
                    'transport': 'json_lines'},
                   {'component': 'C53', 'interface': 'code_access', 'transport': 'json_lines'},
                   {'component': 'C73',
                    'interface': 'architecture_analysis',
                    'transport': 'json_lines'}]},
 'state': {'channels': {'RUNTIME_SCRATCH': 'rw', 'PROJECT_MOUNT': 'r'},
           'reads': ['admitted Project source inventory',
                     'dependency manifests',
                     'Git ignore metadata',
                     'installed Python distribution metadata',
                     'Graph analyzer and C73 source files for input signature'],
           'writes': ['disposable Rust capture stage in the assigned Runtime scratch']}}
```

## Component Contract

### Resolve authored source relationships

#### Guarantee

Given a Project root and its Python import roots, capture and resolve static
Python imports without executing the analyzed Modules. Each import occurrence
records its source location and either its resolved target or its resolution
status.

When the framework-local parsers are installed, resolve JavaScript,
TypeScript, and Svelte imports without running Project source or config.
Report files as unsupported when the parsers are unavailable.

Link a direct `<package>__tests` directory to the named owner when that owner
resolves in the Project.

The Graph build CLI returns the resolved rows and read issues as JSON.
When it receives the attested Structure, it can resolve Test Packages
to the declared Components they exercise. Report Code Access denials,
uncertain imports, and declared or undeclared owner bypasses from the
captured import sites and declared Package ownership.
Derive named Python, JavaScript, and TypeScript Code Units, declarations,
and call locations from captured Modules. Resolve calls through captured
imports and bindings. Check reached effects in Lean. Reuse the evidence
for bounded antipattern review and retain unresolved ownership and
execution order. The input-signature mode returns a reusable signature
or null when the inputs cannot be witnessed.
Kernel owns publication of the accepted graph.

The ownership check follows named, statically resolved symbols to their
defining Package. Report a forwarding import when the named provider
belongs to a different Package. Allow an entry to expose its own
implementation. The static check requires the reviewed parsers for
each web source it checks.

Compare ordered outputs and side effects from aligned, complete flow
traces in Lean. Report the first difference. Mark incomplete evidence
unresolved. Keep the search prompt with the Lean checker.

Request C75 to compile a formal workflow from a Tier 1 Solution. Relay
the Mermaid that C75 produces. Check a complete recorded flow against
the same workflow in Lean.

Report witnessed state access and silent paths for supported code.
Return source evidence and mark incomplete analysis unresolved.

#### References

AN-S-3082 and AN-T-2947.
