import BehaviorTraits.report_skipped_manifests

namespace CanonBuilder

structure Declaration (Row : Type u) where
  id : String
  source : String
  requires : List String
  checked : Except String Row

structure RejectedDeclaration where
  id : String
  source : String
  reason : String

def RejectedDeclaration.warning (rejected : RejectedDeclaration) : FormalSpec.Api.Warning :=
  (⟨rejected.source, s!"{rejected.id}: {rejected.reason}"⟩ : FormalSpec.Api.SkippedManifest).to_warning

structure Selection (Row : Type u) where
  rows : List (String × Row)
  rejected : List RejectedDeclaration

private def drop_unavailable (entries : List (Declaration Row)) : List (Declaration Row) :=
  let ids := entries.map (·.id)
  entries.filter fun entry => entry.requires.all ids.contains

def select_declarations (entries : List (Declaration Row)) : Selection Row :=
  let eligible := entries.filter fun entry =>
    !entry.id.trimAscii.isEmpty && (entries.filter (·.id == entry.id)).length == 1 && entry.checked.isOk
  let accepted := (List.range entries.length).foldl (fun retained _ => drop_unavailable retained) eligible
  let ids := accepted.map (·.id)
  let rejected := entries.filterMap fun entry =>
    if ids.contains entry.id then none else
      let reason := match entry.checked with
        | .error diagnostic => diagnostic
        | .ok _ =>
          if entry.id.trimAscii.isEmpty || (entries.filter (·.id == entry.id)).length != 1 then
            "Missing or ambiguous declaration ID"
          else "Required declaration was skipped"
      some ⟨entry.id, entry.source, reason⟩
  ⟨accepted.filterMap (fun entry => entry.checked.toOption.map (entry.id, ·)), rejected⟩

end CanonBuilder
