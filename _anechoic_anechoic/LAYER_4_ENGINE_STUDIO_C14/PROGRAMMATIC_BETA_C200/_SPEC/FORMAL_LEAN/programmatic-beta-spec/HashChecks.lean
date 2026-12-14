import Manifest

namespace Anechoic.Programmatic

def key1 : SectionKey := ⟨"AN-S-123", .identity⟩

def oldHash : HashRow := ⟨key1, "h-old", "t1"⟩

def newHash : HashRow := ⟨key1, "h-new", "t2"⟩

def activeIdentity : FormalSource := ⟨key1, .component, true, true, "lean"⟩

def oldBasis : BuildBasis := ⟨"project", .projectStructure, ["synced-1"], [(key1, "h-old")], [], none⟩

def newBasis : BuildBasis := ⟨"project", .projectStructure, ["synced-2"], [(key1, "h-new")], [], none⟩

def installed : Publication := ⟨some oldBasis, some "published-1", [oldHash], some "project"⟩

def sectionOwner (key : SectionKey) : Option Component :=
  if key == key1 then some .projectStructure else none

example : hashSource id "t2" activeIdentity = some ⟨key1, "lean", "t2"⟩ := by decide
example : hashSource id "t2" { activeIdentity with active := false } = none := by decide
example : hashSource id "t2" { activeIdentity with
    kind := .model
    key := ⟨"AN-S-123", .formalClaim⟩
    templateDefinesSection := false } = none := by decide
example : hashSource id "t2" { activeIdentity with kind := .otherAtom } = none := by decide
example : compareHash (.present { oldHash with updatedAt := "t2" }) (some oldHash) =
    .unchanged := by decide
example : compareHash (.removed key1) (some oldHash) = .remove key1 := by decide
example : compareHash (.unreadable "read") (some oldHash) = .failed "read" := by decide

def claimKey : SectionKey := ⟨"AN-S-123", .formalClaim⟩

example : hashSource id "t2" { activeIdentity with templateDefinesSection := false } =
    none := by decide
example : (hashSource id "t2" { activeIdentity with key := claimKey } = none) ∧
    (compareHash .ignored (some ⟨claimKey, "previous", "t1"⟩) = .unchanged) ∧
    (hashSource id "t2" { activeIdentity with kind := .model, key := claimKey } =
      some ⟨claimKey, "lean", "t2"⟩) := by decide
example : compareHash (.malformed "invalid section") (some oldHash) =
    .failed "invalid section" := by decide

theorem nonModelClaimsHaveNoProcessor (kind : ManifestKind) (outsideModel : kind ≠ .model) :
    defaultSectionOwner kind .formalClaim = none := by cases kind <;> simp_all [defaultSectionOwner]

example : defaultSectionOwner .project .identity = some .projectStructure := by decide
example : defaultSectionOwner .otherManifest .contract = none := by decide
example : defaultSectionOwner .seed .identity = none := by decide
example : (defaultSectionOwner .endpoint .contract = some .architecture) ∧
    (defaultSectionOwner .component .boundaries = none) ∧
    (defaultSectionOwner .solution .solution = some .architecture) ∧
    (defaultSectionOwner .component .solution = none) ∧
    (defaultSectionOwner .solution .identity = none) ∧
    (defaultSectionOwner .model .identity = none) ∧
    (defaultSectionOwner .endpoint .identity = some .projectStructure) ∧
    (defaultSectionOwner .project .contract = some .architecture) := by decide
example :
    let source := { activeIdentity with
      kind := .endpoint
      key := { key1 with part := .solution } }
    let prior := ⟨source.key, "old", "old-clock"⟩
    defaultSectionOwner .model .formalClaim = some .projectModel ∧
    defaultSectionOwner source.kind source.key.part = some .architecture ∧
    (hashSource id "now" source).map (fun row => compareHash (.present row) (some prior)) =
      some (.apply ⟨source.key, "lean", "now"⟩) ∧
    hashSource id "now" { source with templateDefinesSection := false } = none ∧
    compareHash (.removed source.key) (some prior) = .remove source.key := by decide

end Anechoic.Programmatic
