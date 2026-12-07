# HAS_WORK_REPORT

## Meaning

Reverse the source and target of `IS_WORK_REPORT_FOR`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_work_report := counterpart_relation "HAS_WORK_REPORT" is_work_report_for
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check has_work_report.source).isNone

theorem has_work_report_reverses_endpoint_pairs :
    has_work_report.source.endpoints =
      is_work_report_for.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem has_work_report_reverses_is_work_report_for (facts : RelationFacts) (source target : String) :
    (match has_work_report.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts is_work_report_for.name target source := Iff.rfl
```
