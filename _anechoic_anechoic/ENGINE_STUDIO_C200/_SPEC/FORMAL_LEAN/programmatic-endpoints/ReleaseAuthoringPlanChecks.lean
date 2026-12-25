import ReleaseAuthoringPlan

namespace AtomLifecycle.Solution.Release

open Anechoic.Programmatic.Endpoint

private def sourceId := "AN-S-4200"
private def copyId := "AN-S-4300"
private def source : SourceRead := ⟨"/a/active.md", "exact carrier bytes", ⟨⟨sourceId, 2⟩, .atom .spec, "active"⟩⟩
private def population : List AtomPolicy.Revision :=
  [source.revision, ⟨⟨sourceId, 8⟩, .atom .spec, "archived"⟩]
private def revise : AuthoringMode := .revise (.active sourceId)
private def copy : AuthoringMode := .copy (.active sourceId)
private def plan (id : String) (version : Nat) : OneCreate :=
  ⟨⟨⟨id, version, .spec, "draft"⟩, "/a/new-draft.md", "header", "body"⟩, source, "publication"⟩

#guard admitsDerivedDraft revise (plan sourceId 9) "publication" population false
#guard !admitsDerivedDraft revise (plan sourceId 3) "publication" population false
#guard admitsDerivedDraft copy (plan copyId 1) "publication" population false
#guard !admitsDerivedDraft copy (plan sourceId 1) "publication" population false
#guard !admitsDerivedDraft copy (plan copyId 1) "publication" population true
#guard ownerRecheck (plan copyId 1) (some source) "publication" true
#guard !ownerRecheck (plan copyId 1) (some source) "other-publication" true
#guard !ownerRecheck (plan copyId 1) (some { source with carrier := "changed" }) "publication" true
#guard !ownerRecheck (plan copyId 1) (some source) "publication" false

end AtomLifecycle.Solution.Release
