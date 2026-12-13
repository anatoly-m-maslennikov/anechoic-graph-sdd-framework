import stage2_model_publication

open Anechoic.Model.Stage2
namespace CompilerPilot

abbrev DecideBuild :=
  String → Option ProjectModelPin → ManifestAdmission →
  Except String ProjectModelPin → ProjectModelBuildDecision

def served (canonical : String) (prior : Option ProjectModelPin) : ServedModel :=
  match prior with
  | some pin => if pin.canonical_hash == canonical then .project pin else .canonical canonical
  | none => .canonical canonical

def empty_input (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior validation,
    (decide_build canonical prior ⟨[], []⟩ validation).result = .no_project_input

def all_skipped (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior warning warnings validation,
    (decide_build canonical prior ⟨[], warning :: warnings⟩ validation).result =
      .failed .all_manifests_skipped (served canonical prior)

def validation_error (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior source sources warnings diagnostic,
    (decide_build canonical prior ⟨source :: sources, warnings⟩ (.error diagnostic)).result =
      .failed (.canonical_validation_failed diagnostic) (served canonical prior)

def validated_candidate (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior source sources warnings candidate,
    candidate.canonical_hash = canonical →
      (decide_build canonical prior ⟨source :: sources, warnings⟩ (.ok candidate)).result =
        .publish candidate

def stale_candidate (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior source sources warnings candidate,
    candidate.canonical_hash ≠ canonical →
      (decide_build canonical prior ⟨source :: sources, warnings⟩ (.ok candidate)).result =
        .failed .canonical_basis_changed (served canonical prior)

def warnings_preserved (decide_build : DecideBuild) : Prop :=
  ∀ canonical prior admission validation,
    (decide_build canonical prior admission validation).warnings = admission.warnings

end CompilerPilot
