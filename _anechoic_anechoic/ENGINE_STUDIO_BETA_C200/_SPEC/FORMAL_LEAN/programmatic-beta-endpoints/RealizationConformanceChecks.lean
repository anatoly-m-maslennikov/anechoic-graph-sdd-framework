import RealizationConformance
import CanonStageFixtures

namespace RealizationConformance

open CanonStageFixtures Anechoic.Programmatic Anechoic.Programmatic.Endpoint

private def folders : List ComponentFolder := [⟨"C204", ["processors"]⟩, ⟨"C214", ["processors", "structure"]⟩]

private def unit : CodeUnit := ⟨["processors", "structure", "engine.py"], "engine", "compile_structure", 11, 18⟩

private def exact : SourceBinding := ⟨"EP1", "C214", unit⟩

#guard structure_candidate.toOption.any fun rows =>
  binding_matches rows folders [unit] [exact] exact &&
    !binding_matches rows folders [unit] [exact, exact] exact &&
    !binding_matches rows folders [unit] [{ exact with endpoint_id := "EP2" }] exact &&
    !binding_matches rows folders [unit] [exact] { exact with endpoint_id := "EP2" } &&
    !binding_matches rows folders [unit] [exact] { exact with component := "C204" } &&
    !binding_matches rows folders [unit] [exact] { exact with unit := { unit with line := 12 } }

#guard
  owning_component folders ["processors", "structure", "engine.py"] == some "C214" &&
    (owning_component (folders ++ [⟨"C215", ["processors", "structure"]⟩]) unit.path).isNone &&
    (owning_component folders ["processors", "..", "engine.py"]).isNone

#guard structure_candidate.toOption.any fun rows =>
  let snapshot := BindingSnapshot.mk "structure" rows folders [unit] [exact]
  let formal : FormalBasis := ⟨⟨scope, "formal", "project", "atoms", ⟨"model", "templates", "identity", "spec"⟩⟩,
    "model", "structure", "to-be"⟩
  let basis : AnalysisBasis := ⟨"source", formal⟩
  let as_is : AsIsCommit := ⟨⟨"extract", basis, none⟩, .implementationAnalysis, "as-is"⟩
  let request : ComparisonRequest := ⟨"check", basis, "as-is", "bind", none⟩
  let site := AsIsSite.callSite "processors/structure/engine.py" "call at 12"
  let foreign_site := AsIsSite.callSite "processors/other.py" "call at 12"
  let policy := fun to_be bind source _ =>
    if to_be == "to-be" && bind == "bind" && source == "as-is" then AccessEvidence.governed false
    else .unresolved
  compare_bound_site request as_is scope "bind" snapshot exact site 12 policy == .evaluated site false &&
    compare_bound_site request as_is scope "foreign" snapshot exact site 12 policy == .unresolved site &&
    compare_bound_site request as_is scope "bind" { snapshot with structure_pin := "foreign" }
      exact site 12 policy == .unresolved site &&
    compare_bound_site request as_is scope "bind" snapshot exact foreign_site 12 policy == .unresolved foreign_site &&
    compare_bound_site request as_is scope "bind" snapshot exact site 19 policy == .unresolved site &&
    compare_bound_site request as_is scope "bind" snapshot exact site 12 (fun _ _ _ _ =>
      .skippedFormalSpec "EP1" ⟨formal, "EP1", "Invalid Contract"⟩) == .unverified site "EP1"

end RealizationConformance
