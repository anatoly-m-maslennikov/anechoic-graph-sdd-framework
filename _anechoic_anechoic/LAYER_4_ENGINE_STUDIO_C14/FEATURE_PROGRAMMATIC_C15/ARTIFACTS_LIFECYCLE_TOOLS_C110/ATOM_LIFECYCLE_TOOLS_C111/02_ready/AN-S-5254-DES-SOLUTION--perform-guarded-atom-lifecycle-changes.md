---
atom_family: SPEC
atom_id: AN-S-5254
container:
  component: C111
tier: 0
context:
  template: solution
  lens: DES
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5254@1-draft
  ANSWERS:
  - AN-S-5250@2
state:
  status: ready
  version: 2
  updated_at: '2026-12-02T23:54:55+00:00'
---
## Summary

Perform guarded Atom lifecycle changes

## Claim

### Formal Claim

```lean
import Lean

namespace GuardedAtomLifecycleSolution

def lifecycleRuleSource : String := "AN-T-4172@1"

structure MutationAdmission where
  admittedByModel : Bool
  exactCarrierVerified : Bool
  requiredValidationSatisfied : Bool
  projectGuardHeld : Bool

def mayApply (evidence : MutationAdmission) : Bool :=
  evidence.admittedByModel && evidence.exactCarrierVerified &&
    evidence.requiredValidationSatisfied && evidence.projectGuardHeld

structure SourceCommit where
  committed : Bool
  carriersVerified : Bool
  deriving DecidableEq

def sourceReceiptAvailable (result : SourceCommit) : Bool :=
  result.committed && result.carriersVerified

theorem readbackAloneDoesNotEstablishSourceCommit :
    sourceReceiptAvailable ⟨false, true⟩ = false := rfl

inductive RecoveryAction where
  | continueUnderGuard
  | restoreAndRefuse
  | refuseUntilRecovery
  deriving DecidableEq

def selectRecoveryAction (priorInterrupted recoveredCurrentState failedBatch : Bool) :
    RecoveryAction :=
  if priorInterrupted && !recoveredCurrentState then .refuseUntilRecovery
  else if failedBatch then .restoreAndRefuse
  else .continueUnderGuard

theorem interruptedMutationRequiresRecovery :
    selectRecoveryAction true false false = .refuseUntilRecovery := rfl

theorem failedWriteOrReadbackRequiresRestore :
    selectRecoveryAction false true true = .restoreAndRefuse := rfl

def nextRevision (versions : List Nat) : Nat := versions.foldr max 0 + 1

theorem versionBound (versions : List Nat) (v : Nat) (found : v ∈ versions) :
    v ≤ versions.foldr max 0 := by
  induction versions with
  | nil => simp at found
  | cons first rest ih =>
    simp only [List.mem_cons] at found
    rcases found with same | later
    · subst v
      exact Nat.le_max_left first (rest.foldr max 0)
    · exact Nat.le_trans (ih later) (Nat.le_max_right first (rest.foldr max 0))

theorem revisionIsFresh (versions : List Nat) : nextRevision versions ∉ versions := by
  intro collision
  have upper := versionBound versions (nextRevision versions) collision
  unfold nextRevision at upper
  omega

inductive Operation where
  | create
  | revise
  | copy
  | edit
  deriving DecidableEq

def requiresSource : Operation → Bool
  | .create => false
  | .revise | .copy | .edit => true

def requiresExactDraft : Operation → Bool
  | .edit => true
  | .create | .revise | .copy => false

def editUpdatedAt (contentChanged : Bool) (prior current : Nat) : Nat :=
  if contentChanged then current else prior

structure DraftEditInput where
  exactDraft : Bool
  admittedTypedDraft : Bool
  actualUpdatedAt : Nat
  expectedUpdatedAt : Option Nat

def draftEditAdmitted (input : DraftEditInput) : Bool :=
  input.exactDraft && input.admittedTypedDraft &&
    (input.expectedUpdatedAt.all (· == input.actualUpdatedAt))

theorem untypedLegacyDraftRequiresMigration :
    draftEditAdmitted ⟨true, false, 2, none⟩ = false := rfl

theorem staleDraftEditRefuses :
    draftEditAdmitted ⟨true, true, 2, some 1⟩ = false := rfl

inductive CarrierEvidence where
  | verifiedCarrier
  | coveredIndex
  | incompleteIndex
  deriving DecidableEq

def mayMutateCarrier (evidence : CarrierEvidence) : Bool :=
  evidence == .verifiedCarrier

theorem indexedRowDoesNotReplaceGuardedCarrierRead :
    mayMutateCarrier .coveredIndex = false := rfl

def archiveRetryAllowed (increases : Nat) (exactRefFree destinationFree : Bool) : Bool :=
  decide (0 < increases ∧ increases ≤ 100) && exactRefFree && destinationFree

structure AtomRevisionRef where
  atomId : String
  version : Nat
  deriving DecidableEq

structure ArchiveRetryReceipt where
  original : AtomRevisionRef
  archived : AtomRevisionRef
  deriving DecidableEq

def increaseArchiveVersion (reference : AtomRevisionRef) (amount : Nat) : AtomRevisionRef :=
  {reference with version := reference.version + amount}

def planArchiveRetry (original : AtomRevisionRef)
    (exactRefFree destinationFree : AtomRevisionRef → Bool) : Option ArchiveRetryReceipt := do
  let increase ← ((List.range 100).map (fun offset => offset + 1)).find? fun amount =>
    let candidate := increaseArchiveVersion original amount
    archiveRetryAllowed amount (exactRefFree candidate) (destinationFree candidate)
  return ⟨original, increaseArchiveVersion original increase⟩

theorem editRequiresExactDraft : requiresExactDraft .edit = true := by decide

theorem noOpPreservesUpdatedAt (prior proposed : Nat) :
    editUpdatedAt false prior proposed = prior := rfl

theorem archiveRetryRespectsBothOccupancies :
    archiveRetryAllowed 1 false true = false ∧
    archiveRetryAllowed 1 true false = false := by decide

theorem archiveStopsAfterHundredIncreases :
    archiveRetryAllowed 101 true true = false := by decide

theorem archiveChoosesFirstVersionFreeInBothPlaces :
    planArchiveRetry ⟨"123", 3⟩ (fun candidate => candidate.version != 4)
      (fun candidate => candidate.version != 5) =
      some ⟨⟨"123", 3⟩, ⟨"123", 6⟩⟩ := by decide

theorem archiveAcceptsHundredthIncrease :
    planArchiveRetry ⟨"123", 3⟩ (fun candidate => candidate.version >= 103) (fun _ => true) =
      some ⟨⟨"123", 3⟩, ⟨"123", 103⟩⟩ := by decide

theorem archiveRefusesWhenOnlyLaterVersionIsFree :
    planArchiveRetry ⟨"123", 3⟩ (fun candidate => candidate.version >= 104) (fun _ => true) =
      none := by decide

inductive DescendantTaskStatus where
  | done
  | canceled
  | unfinished
  deriving DecidableEq

def epicArchiveAllowed (modelAdmits : Bool) (descendants : List DescendantTaskStatus) : Bool :=
  modelAdmits && decide (.unfinished ∉ descendants)

theorem unfinishedDescendantBlocksEpicArchive (modelAdmits : Bool)
    (descendants : List DescendantTaskStatus) (unfinished : .unfinished ∈ descendants) :
    epicArchiveAllowed modelAdmits descendants = false := by
  simp [epicArchiveAllowed, unfinished]

theorem terminalDescendantsPermitModelAdmittedEpicArchive :
    epicArchiveAllowed true [.done, .canceled] = true := by decide

inductive EpicClosureStatus where
  | done
  | canceled
  deriving DecidableEq

structure DescendantTask where
  depth : Nat
  status : DescendantTaskStatus
  deriving DecidableEq

structure EpicClosurePlan where
  epicStatus : EpicClosureStatus
  descendants : List DescendantTask
  deriving DecidableEq

def closeDescendant (task : DescendantTask) : DescendantTask :=
  match task.status with
  | .unfinished => {task with status := .canceled}
  | .done | .canceled => task

def planEpicClosure (target : EpicClosureStatus) (descendants : List DescendantTask) :
    EpicClosurePlan :=
  ⟨target, descendants.map closeDescendant⟩

theorem closingCancelsUnfinishedAtAnyDepth (depth : Nat) :
    closeDescendant ⟨depth, .unfinished⟩ = ⟨depth, .canceled⟩ := rfl

theorem closingPreservesTerminalDescendantStatuses (depth : Nat) :
    closeDescendant ⟨depth, .done⟩ = ⟨depth, .done⟩ ∧
    closeDescendant ⟨depth, .canceled⟩ = ⟨depth, .canceled⟩ := by constructor <;> rfl

theorem closingEpicPlansItsDescendantEffectsTogether (target : EpicClosureStatus) :
    planEpicClosure target [⟨1, .done⟩, ⟨3, .unfinished⟩, ⟨4, .canceled⟩] =
      ⟨target, [⟨1, .done⟩, ⟨3, .canceled⟩, ⟨4, .canceled⟩]⟩ := rfl

structure EpicChildPlacement where
  childAtomId : String
  childVersion : Nat
  childStatus : String
  containerAtomId : String
  pathWithinCompanion : String
  deriving DecidableEq

def inheritEpicChild (predecessorId successorId : String)
    (child : EpicChildPlacement) : EpicChildPlacement :=
  if child.containerAtomId = predecessorId then
    {child with containerAtomId := successorId}
  else child

structure EpicReplacementPlan where
  archivedEpic : AtomRevisionRef
  successorEpic : AtomRevisionRef
  inheritedChildren : List EpicChildPlacement
  deriving DecidableEq

def planEpicReplacement (predecessor successor : AtomRevisionRef)
    (children : List EpicChildPlacement) (destinationAvailable : EpicChildPlacement → Bool) :
    Option EpicReplacementPlan :=
  let inherited := children.map (inheritEpicChild predecessor.atomId successor.atomId)
  if inherited.all destinationAvailable then some ⟨predecessor, successor, inherited⟩
  else none

theorem occupiedChildDestinationBlocksEpicReplacement
    (predecessor successor : AtomRevisionRef) (children : List EpicChildPlacement)
    (destinationAvailable : EpicChildPlacement → Bool)
    (blocked : (children.map (inheritEpicChild predecessor.atomId successor.atomId)).all
      destinationAvailable = false) :
    planEpicReplacement predecessor successor children destinationAvailable = none := by
  simp [planEpicReplacement, blocked]

theorem inheritedChildPreservesVersionAndStatus (predecessorId successorId : String)
    (child : EpicChildPlacement) :
    (inheritEpicChild predecessorId successorId child).childVersion = child.childVersion ∧
    (inheritEpicChild predecessorId successorId child).childStatus = child.childStatus := by
  unfold inheritEpicChild
  split <;> exact ⟨rfl, rfl⟩

theorem nestedChildKeepsContainer (predecessorId successorId : String)
    (child : EpicChildPlacement) (nested : child.containerAtomId ≠ predecessorId) :
    inheritEpicChild predecessorId successorId child = child := by
  simp [inheritEpicChild, nested]

theorem sameIdReplacementInheritsCompanionTree :
    planEpicReplacement ⟨"123", 1⟩ ⟨"123", 2⟩
      [⟨"201", 1, "in_queue", "123", "201"⟩] (fun _ => true) =
      some ⟨⟨"123", 1⟩, ⟨"123", 2⟩, [⟨"201", 1, "in_queue", "123", "201"⟩]⟩ := by decide

theorem differentIdReplacementRebindsOnlyDirectChildren :
    planEpicReplacement ⟨"123", 1⟩ ⟨"124", 1⟩
      [⟨"201", 2, "active", "123", "201"⟩, ⟨"202", 1, "done", "201", "201/202"⟩]
      (fun _ => true) =
      some ⟨⟨"123", 1⟩, ⟨"124", 1⟩,
        [⟨"201", 2, "active", "124", "201"⟩, ⟨"202", 1, "done", "201", "201/202"⟩]⟩ := by decide

theorem oneBlockedChildRefusesEntirePromotion :
    planEpicReplacement ⟨"123", 1⟩ ⟨"124", 1⟩
      [⟨"201", 2, "active", "123", "201"⟩, ⟨"202", 1, "done", "201", "201/202"⟩]
      (fun child => child.pathWithinCompanion != "201/202") = none := by decide

def distinctDestinations : List String → Bool
  | [] => true
  | first :: remaining => !remaining.contains first && distinctDestinations remaining

def planCompanionInheritance (successor : AtomRevisionRef)
    (predecessors : List (AtomRevisionRef × List EpicChildPlacement))
    (destinationAvailable : EpicChildPlacement → Bool)
    (destination : EpicChildPlacement → String) : Option (List EpicReplacementPlan) := do
  let plans ← predecessors.mapM fun (predecessor, children) =>
    planEpicReplacement predecessor successor children destinationAvailable
  let destinations := plans.flatMap fun plan => plan.inheritedChildren.map destination
  if distinctDestinations destinations then some plans else none

theorem inheritedDestinationsMustAlsoBeMutuallyFree :
    planCompanionInheritance ⟨"124", 1⟩
      [(⟨"123", 1⟩, [⟨"201", 1, "active", "123", "201"⟩]),
       (⟨"125", 1⟩, [⟨"202", 1, "done", "125", "201"⟩])]
      (fun _ => true) EpicChildPlacement.pathWithinCompanion = none := by decide

end GuardedAtomLifecycleSolution
```

## Semantics

This keeps ID-only lookup unambiguous. “Is replaced by” reads the relationship from the predecessor’s side.
