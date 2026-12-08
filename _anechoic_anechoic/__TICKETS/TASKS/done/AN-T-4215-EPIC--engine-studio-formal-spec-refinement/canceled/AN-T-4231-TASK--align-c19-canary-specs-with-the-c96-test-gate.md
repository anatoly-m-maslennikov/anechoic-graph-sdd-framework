---
atom_family: TKT
atom_id: AN-T-4231
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: canceled
  version: 1
  updated_at: '2026-12-03T17:13:38.637577+00:00'
---
## Summary

Align C19 canary Specs with the C96 Test Gate

## Finding

AN-S-3055@48 declares C19 test_canary. AN-S-5213@5 assigns test_suite to C96 and admits its call to C19. Active AN-S-3365@6 still points to archived AN-S-3287@8. Its run guard accepts any C19 effect, including a failed effect, before a success output.

AN-S-3287@9-draft and AN-S-5056@1-draft retain the older C19 suite design. The older Solution also mentions maintenance paths. Their independent admission needs separate evidence.

## Done when

Validate AN-S-3055@49-draft on the exact accepted Manifest @48. Verify the admitted Project, immutable image ID, matching Backend OpenAPI export, required Current Tool REST operations and reported digest before canary success. Keep C96 responsible for suite selection and phase verdicts.

Retire stale C19 suite declarations after checking their exact references against the C96 authority. Match any surviving maintenance operation to its existing owner and entry. Keep the accepted Test Gate configuration and severity. The local Manifest @46 is a separate basis.