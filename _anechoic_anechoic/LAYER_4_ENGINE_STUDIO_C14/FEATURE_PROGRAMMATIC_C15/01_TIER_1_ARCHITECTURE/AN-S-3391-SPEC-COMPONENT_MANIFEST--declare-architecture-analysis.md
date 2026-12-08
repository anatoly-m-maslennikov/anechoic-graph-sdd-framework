---
atom_family: SPEC
atom_id: AN-S-3391
container:
  component: C15
tier: 1
context:
  template: component_manifest
  viewpoint: SPEC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3391@8
state:
  status: "active"
  version: 9
  updated_at: '2026-12-02T08:11:11.136584+00:00'
---
## Summary

Declare Architecture Analysis

## Purpose

Measure the size of code and the Spec it realizes. Use ownership and dependency evidence to help maintainers review Package boundaries.

Delegate measuring code and Spec and reviewing Package boundaries to Code and Spec Metrics. Delegate checking implementation behavior against its formal Spec to Implementation Verification.

Architecture Analysis is a peer-open Runtime at Layer 3. It analyzes captured
source and Graph facts in its own process. Implementation Verification calls
the Spec Engine process for exact formal verification. Analysis keeps no
persistent state. Verification can write evidence to an explicit output path.

## Component Identity

```python
from anechoic.model import ComponentManifest

ComponentManifest(
    component_id='C73',
    layer=3,
    name='Architecture Analysis',
    viewpoint_whitelist=['DES', 'SPEC'],
)
```

## Component Boundaries

```python
{'process': {'runtime': True,
             'layer': 3,
             'peer_access': 'peer-open',
             'entry_points': ['architecture_analysis']},
 'code': {'exports': {}, 'imports': ['source_analysis.code_units__shared.python_code_units']},
 'io': {'server': {'architecture_analysis': {'transport': 'cli',
                                             'module': 'FEATURE_PROGRAMMATIC.ARCHITECTURE_ANALYSIS_C73.analysis_worker',
                                             'input': 'one newline-delimited JSON operation '
                                                      'and arguments',
                                             'output': 'one newline-delimited JSON result or '
                                                       'error',
                                             'operations': ['python_code_units',
                                                            'code_rows', 'component_rows']}},
        'client': {'formal_verification': {'component': 'C75',
                                           'interface': 'formal_verification'}}}}
```

## Component Contract

### Measure code and Spec and explain Package review candidates

#### Guarantee

For an admitted Project snapshot, provide read-only Component and Package measurements with their populations, units, and ownership. Show the reasons and supporting evidence for each Package review candidate. Keep the published Spec-to-Realization measurements available.

Delegate checking implementation behavior against its formal Spec to Implementation Verification. Preserve source evidence and report unresolved coverage.