import HashChecks

namespace Anechoic.Programmatic

example : commitBuild sectionOwner installed newBasis (.ok "published-2") "t2" [.apply newHash] .committed =
    .committed ⟨some newBasis, some "published-2", [newHash], some "project"⟩ := by decide

example : commitBuild sectionOwner installed { newBasis with sectionHashes := [], confirmedRemovals := [key1] }
    (.ok "published-2") "t2" [.remove key1] .committed =
    .committed ⟨some { newBasis with sectionHashes := [], confirmedRemovals := [key1] }, some "published-2", [], some "project"⟩ := by decide

example : commitBuild sectionOwner installed { newBasis with processor := .architecture }
    (.ok "published-2") "t2" [.apply newHash] .committed =
    .refused installed "Build output or formal inputs are invalid" := by decide

example : commitBuild sectionOwner installed newBasis (.ok "published-2") "t2" [.apply newHash] (.failed "parse") =
    .refused installed "parse" := by decide

example : commitBuild sectionOwner installed newBasis (.ok "published-2") "t2" [.apply newHash] (.unknown "lost") =
    .unknown "lost" := by decide

example : recoverPending true newBasis (some ⟨newBasis, .failed "invalid"⟩) = false := by decide
example : recoverPending true newBasis (some ⟨newBasis, .unknown "lost"⟩) = false := by decide
example : recoverPending true newBasis (some ⟨oldBasis, .failed "invalid"⟩) = true := by decide

def queuedBasis (basis : BuildBasis) : BuildBasis :=
  { basis with processor := .implementationAnalysis }

def implementationQueue : WorkQueue :=
  { scope := ⟨"project", "runtime", "instance"⟩, processor := .implementationAnalysis }

def runningOld : WorkQueue := dispatchNext (enqueueInputChange implementationQueue (queuedBasis oldBasis))

def queuedNew : WorkQueue := enqueueInputChange runningOld (queuedBasis newBasis)

example : (runningOld.inFlight.bind
    (fun invocation => dispatchInvocation implementationQueue invocation)) = none := by decide

example : retainedGenerationPins queuedNew = ["synced-1", "synced-2"] := by decide

example : (dispatchNext queuedNew).inFlight = runningOld.inFlight := by decide
example : enqueueInputChange queuedNew (queuedBasis newBasis) = queuedNew := by decide
example : enqueueInputChange runningOld (queuedBasis oldBasis) = runningOld := by decide
example : enqueueInputChange implementationQueue { queuedBasis oldBasis with project := "other" } = implementationQueue := by decide
example : (runningOld.inFlight.bind
    (fun invocation => settleInvocation queuedNew invocation (.failed "invalid"))).map
    (fun queue => (dispatchNext queue).inFlight.map Invocation.basis) = some (some (queuedBasis newBasis)) := by decide

example : (runningOld.inFlight.bind fun oldInvocation =>
    (settleInvocation runningOld oldInvocation (.failed "invalid")).bind fun settled =>
      settleInvocation (dispatchNext (enqueueExplicit settled (queuedBasis oldBasis))) oldInvocation .committed) =
    none := by decide

example : (runningOld.inFlight.bind fun invocation => settleInvocation runningOld invocation .pending) =
    none := by decide

example : recoverInputChange implementationQueue true (queuedBasis oldBasis)
    [⟨(queuedBasis newBasis), .committed⟩, ⟨(queuedBasis oldBasis), .failed "invalid"⟩] = implementationQueue := by decide

example : recoverInputChange implementationQueue true (queuedBasis newBasis) [⟨(queuedBasis oldBasis), .failed "invalid"⟩] =
    enqueueInputChange implementationQueue (queuedBasis newBasis) := by decide

example : commitBuild sectionOwner installed newBasis (.ok "published-2") "t2" [] .committed =
    .refused installed "Build output or formal inputs are invalid" := by decide

theorem preservesRetainedStaging (eligible retained : List String) (generation : String)
    (pinned : generation ∈ retained) : generation ∉ removableStaging eligible retained := by
  simp [removableStaging, pinned]

end Anechoic.Programmatic
