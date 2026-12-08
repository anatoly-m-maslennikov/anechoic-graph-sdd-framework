---
atom_family: SPEC
atom_id: AN-S-5035
container:
  component: C94
tier: 0
context:
  template: solution
  viewpoint: DES
relations:
  ANSWERS:
  - AN-S-5020@4
state:
  status: "archived"
  version: 3
  updated_at: "2026-11-27T14:43:25.838139+00:00"
---
## Summary

Verify a pinned formal chain

## Claim

### Prose Claim

Read the pinned declarations through Spec Reading. Retain the exact refs
and digests. Select and normalize the Spec claims, and identify them with
one `model_pin`. Generate and validate Lean for that Model. Render the
validated Solution. Compare ordinary declarations through C88. For bounded
framing, report the finite comparison from C86.

Compare the generated claims with the claims and exact sources evaluated
in Lean. Keep that Model's identity through the C88 comparison.
Give C87 the selected Solution projection and check its own digest and
Action. For bounded framing, preserve the digest of the claims and
finite result formed by C86 through the reported result. Keep source pins separate
from Model identity.
If an input or check prevents comparison, report the source and failing
field or stage before returning incomplete.

### Formal Claim

```python
component_workflow(component='C94', action='verify_pinned_specs', machine={
    'id': 'c94_verify_pinned_specs', 'initial': 'read', 'states': {
        'read': {'on': {
            'load_pins': {'to': 'generate', 'expect': {'kind': 'effect', 'detail': {'component': 'C83', 'action': 'load_boundary_model', 'output': 'loaded', 'manifest': 'AN-S-4930@2'}, 'target': 'C83.pinned_sources', 'outcome': 'loaded',
                'bind': {'sources': 'source_set'}}},
            'error': {'to': 'diagnose', 'expect': {'kind': 'effect',
                'target': 'C94.source_diagnostic', 'outcome': 'reported'}},
        }},
        'generate': {'on': {
            'translate': {'to': 'validate', 'expect': {'kind': 'effect', 'detail': {'component': 'C84', 'action': 'compile_lean', 'output': 'compiled', 'manifest': 'AN-S-4931@1'}, 'target': 'C84.lean_source', 'outcome': 'generated',
                'bind': {'selected_model': 'model_pin'}}},
            'error': {'to': 'diagnose', 'expect': {'kind': 'effect',
                'target': 'C94.source_diagnostic', 'outcome': 'reported'}},
        }},
        'validate': {'on': {
            'validate_translation': {'to': 'accept', 'expect': {'kind': 'effect', 'detail': {'component': 'C86', 'action': 'validate_translation', 'output': 'matched', 'manifest': 'AN-S-4933@1'}, 'target': 'C86.translation_validation', 'outcome': 'validated',
                'same_as': {'model_pin': 'selected_model'}}},
            'validate_framing': {'to': 'accept_framing', 'expect': {'kind': 'effect',
                'target': 'C86.translation_validation', 'outcome': 'validated',
                'same_as': {'model_pin': 'selected_model'},
                'bind': {'finite_result': 'framing_result_pin'},
                'detail': {'component': 'C86', 'action': 'validate_translation',
                           'output': 'bounded_match', 'manifest': 'AN-S-4933@1'}}},
            'error': {'to': 'diagnose', 'expect': {'kind': 'effect',
                'target': 'C94.source_diagnostic', 'outcome': 'reported'}},
        }},
        'accept': {'on': {'accepted': {'to': 'render', 'expect': {
            'kind': 'effect', 'target': 'C94.translation', 'outcome': 'accepted',
            'same_as': {'model_pin': 'selected_model'},
            'bind': {'selected_solution': 'solution_pin'}}}}},
        'accept_framing': {'on': {'accepted': {'to': 'render_framing', 'expect': {
            'kind': 'effect', 'target': 'C94.translation', 'outcome': 'accepted',
            'same_as': {'model_pin': 'selected_model'},
            'bind': {'selected_solution': 'solution_pin'}}}}},
        'render_framing': {'on': {'render': {'to': 'report_framing',
            'expect': {'kind': 'effect',
            'target': 'C87.mermaid_diagram', 'outcome': 'rendered',
            'same_as': {'solution_pin': 'selected_solution'},
            'detail': {'component': 'C87', 'action': 'render_solution',
                       'output': 'rendered', 'manifest': 'AN-S-4934@1'}}},
            'error': {'to': 'diagnose', 'expect': {'kind': 'effect',
                'target': 'C94.source_diagnostic', 'outcome': 'reported'}}}},
        'render': {'on': {
            'render': {'to': 'compare', 'expect': {'kind': 'effect', 'detail': {'component': 'C87', 'action': 'render_solution', 'output': 'rendered', 'manifest': 'AN-S-4934@1'}, 'target': 'C87.mermaid_diagram', 'outcome': 'rendered',
                'same_as': {'solution_pin': 'selected_solution'}}},
            'error': {'to': 'diagnose', 'expect': {'kind': 'effect',
                'target': 'C94.source_diagnostic', 'outcome': 'reported'}},
        }},
        'compare': {'on': {
            'compare': {'to': 'report', 'expect': {'kind': 'effect', 'detail': {'component': 'C88', 'action': 'compare_obligations', 'output': 'compared', 'manifest': 'AN-S-4935@1'}, 'target': 'C88.manifest_solution', 'outcome': 'compared',
                'same_as': {'model_pin': 'selected_model'}}},
            'error': {'to': 'diagnose', 'expect': {'kind': 'effect',
                'target': 'C94.source_diagnostic', 'outcome': 'reported'}},
        }},
        'report': {'on': {'ready': {'to': 'return', 'expect': {
            'kind': 'effect', 'target': 'C94.formal_verification',
            'outcome': 'compared',
            'same_as': {'source_set': 'sources', 'model_pin': 'selected_model'}}}}},
        'report_framing': {'on': {'ready': {'to': 'return', 'expect': {
            'kind': 'effect', 'target': 'C94.formal_verification',
            'outcome': 'compared',
            'same_as': {'source_set': 'sources', 'model_pin': 'selected_model',
                        'framing_result_pin': 'finite_result'}}}}},
        'return': {'on': {'result': {'to': 'end', 'expect': {
            'kind': 'output', 'outcome': 'compared',
            'same_as': {'model_pin': 'selected_model'}}}}},
        'diagnose': {'on': {'incomplete': {'to': 'end', 'expect': {
            'kind': 'output', 'outcome': 'incomplete'}}}},
        'end': {'type': 'final'},
    },
})
```

```python
component_workflow(component='C94', action='generate_pinned_cases', machine={
    'id': 'c94_generate_pinned_cases', 'initial': 'generate', 'states': {
        'generate': {'on': {
            'derive': {'to': 'return', 'expect': {'kind': 'effect',
                'target': 'C92.framing_cases', 'outcome': 'generated',
                'detail': {'component': 'C92', 'action': 'generate_framing_cases',
                           'output': 'generated', 'manifest': 'AN-S-5016@1',
                           'interface': 'framing_cases', 'transport': 'in_process'}}},
            'invalid': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'invalid'}},
        }},
        'return': {'on': {'result': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'generated'}}}},
        'end': {'type': 'final'},
    },
})
```
