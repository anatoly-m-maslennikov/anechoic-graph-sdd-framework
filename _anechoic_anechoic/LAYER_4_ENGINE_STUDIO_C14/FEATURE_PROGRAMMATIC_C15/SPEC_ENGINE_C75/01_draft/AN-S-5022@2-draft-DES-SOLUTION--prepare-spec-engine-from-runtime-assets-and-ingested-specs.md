---
atom_family: SPEC
atom_id: AN-S-5022
container:
  component: C75
tier: 0
context:
  template: solution
  viewpoint: DES
relations:
  ANSWERS:
  - AN-S-3395@4-draft
state:
  status: draft
  version: 2
  updated_at: '2026-11-26T23:28:14.968347+00:00'
---
## Summary

Prepare Spec Engine from runtime assets and ingested Specs

## Claim

### Prose Claim

Resolve the compiled Model through the existing admitted asset reader.
Use the image Model when the Project asset cannot be admitted, and report
that fallback. Ingestion stages the Project Spec rows in DuckDB before the
compiler consumes them. Build Model and Structure from the staged snapshot.
Return the candidate after both are ready. Verification and generation use their
Components with the selected source pins.

### Formal Claim

```python
component_workflow(component='C75', action='prepare_spec_engine', machine={
    'id': 'c75_prepare_spec_engine', 'initial': 'bootstrap', 'states': {
        'bootstrap': {'on': {
            'receipt': {'to': 'ingestion', 'expect': {'kind': 'effect',
                'target': 'C75.bootstrap_model', 'outcome': 'selected', 'detail': {'source': 'receipt'}}},
            'refused': {'to': 'bundled', 'expect': {'kind': 'effect',
                'target': 'C75.bootstrap_fallback', 'outcome': 'reported'}},
            'error': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'failed'}},
        }},
        'bundled': {'on': {
            'selected': {'to': 'ingestion', 'expect': {'kind': 'effect',
                'target': 'C75.bootstrap_model', 'outcome': 'selected', 'detail': {'source': 'bundled'}}},
            'error': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'failed'}},
        }},
        'ingestion': {'on': {
            'read_snapshot': {'to': 'model', 'expect': {'kind': 'effect', 'detail': {'component': 'C95', 'action': 'read_spec_snapshot', 'output': 'ready', 'manifest': 'AN-S-5021@2-draft'}, 'target': 'C95.source_snapshot', 'outcome': 'ready', 'bind': {'snapshot': 'snapshot_id'}}},
            'error': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'failed'}},
        }},
        'model': {'on': {
            'success': {'to': 'structure', 'expect': {'kind': 'effect', 'target': 'C75.model_inputs', 'outcome': 'admitted', 'same_as': {'snapshot_id': 'snapshot'}}},
            'error': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'failed'}},
        }},
        'structure': {'on': {
            'bind_rows': {'to': 'compile', 'expect': {'kind': 'effect',
                'target': 'C75.structure_inputs', 'outcome': 'admitted', 'same_as': {'snapshot_id': 'snapshot'}}},
        }},
        'compile': {'on': {
            'compile_structure': {'to': 'candidate', 'expect': {'kind': 'effect', 'detail': {'component': 'C93', 'action': 'compile_pinned_structure', 'output': 'succeeded', 'manifest': 'AN-S-5018@5-draft', 'interface': 'compile_pinned_structure', 'transport': 'in_process'}, 'target': 'C93.structure_snapshot', 'outcome': 'ready'}},
            'error': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'failed'}},
        }},
        'candidate': {'on': {
            'success': {'to': 'return', 'expect': {'kind': 'effect', 'target': 'C75.compiled_candidate', 'outcome': 'ready'}},
            'error': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'failed'}},
        }},
        'return': {'on': {'result': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'ready'}}}},
        'end': {'type': 'final'},
    },
})
```

```python
component_workflow(component='C75', action='verify_formal_chain', machine={
    'id': 'c75_verify_formal_chain', 'initial': 'verify', 'states': {
        'verify': {'on': {
            'verify_specs': {'to': 'return', 'expect': {'kind': 'effect', 'detail': {'component': 'C94', 'action': 'verify_pinned_specs', 'output': 'compared', 'manifest': 'AN-S-5020@3-draft'}, 'target': 'C94.formal_verification', 'outcome': 'compared'}},
            'error': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'incomplete'}},
        }},
        'return': {'on': {'result': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'compared'}}}},
        'end': {'type': 'final'},
    },
})
```

```python
component_workflow(component='C75', action='generate_framing_cases', machine={
    'id': 'c75_generate_framing_cases', 'initial': 'generate', 'states': {
        'generate': {'on': {
            'generate_cases': {'to': 'return', 'expect': {'kind': 'effect', 'detail': {'component': 'C94', 'action': 'generate_pinned_cases', 'output': 'generated', 'manifest': 'AN-S-5020@3-draft'}, 'target': 'C94.generated_cases', 'outcome': 'ready'}},
            'error': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'invalid'}},
        }},
        'return': {'on': {'result': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'generated'}}}},
        'end': {'type': 'final'},
    },
})
```

```python
component_workflow(component='C75', action='select_bootstrap_model', machine={
    'id': 'c75_select_bootstrap_model', 'initial': 'admit', 'states': {
        'admit': {'on': {
            'receipt': {'to': 'receipt_ready', 'expect': {'kind': 'effect',
                'target': 'C75.bootstrap_model', 'outcome': 'selected', 'detail': {'source': 'receipt'}}},
            'refused': {'to': 'bundled', 'expect': {'kind': 'effect',
                'target': 'C75.bootstrap_fallback', 'outcome': 'reported'}},
            'error': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'failed'}},
        }},
        'bundled': {'on': {
            'selected': {'to': 'bundled_ready', 'expect': {'kind': 'effect',
                'target': 'C75.bootstrap_model', 'outcome': 'selected', 'detail': {'source': 'bundled'}}},
            'error': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'failed'}},
        }},
        'receipt_ready': {'on': {'result': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'receipt'}}}},
        'bundled_ready': {'on': {'result': {'to': 'end', 'expect': {'kind': 'output', 'outcome': 'bundled'}}}},
        'end': {'type': 'final'},
    },
})
```
