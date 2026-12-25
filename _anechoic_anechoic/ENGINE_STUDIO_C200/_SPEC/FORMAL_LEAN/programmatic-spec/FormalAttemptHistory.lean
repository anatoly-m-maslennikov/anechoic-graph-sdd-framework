import Intake

namespace Anechoic.Programmatic

/-- The owner returns the complete current attempt history from the admitted Project DB.
    A missing history is an execution failure. An empty verified history means no prior attempt. -/
structure FormalAttemptHistory where
  scope : RuntimeScope
  database : DatabaseTarget
  processor : Component
  records : List AttemptRecord

def restoreFormalHistory (boot : BootInput) (queue : WorkQueue)
    (read : Except String FormalAttemptHistory) : Except String WorkQueue := do
  let history ← read
  if boot.scope != queue.scope || history.scope != queue.scope || history.database != boot.database ||
      history.processor != queue.processor || !queue.pending.isEmpty || queue.inFlight.isSome ||
      !history.records.all (fun record => queueAdmits queue record.basis &&
        record.basis.formalInputs.isSome && record.outcome != .pending) then
    throw "Invalid Processor attempt history"
  return { queue with settled := history.records, formalHistoryReady := true }

/-- The Processor confirms a new durable dispatch record before executing the invocation.
    An unsettled record loads after restart as unknown and is never replayed automatically. -/
structure FormalStartWitness where
  invocation : Invocation
  owner : Component
  database : DatabaseTarget
  commit : String
  deriving DecidableEq, Repr

def confirmsFormalStart (boot : BootInput) (next : Invocation) (witness : FormalStartWitness) : Bool :=
  witness.invocation == next && next.scope == boot.scope && witness.owner == next.basis.processor &&
    witness.database == boot.database && !witness.commit.isEmpty

end Anechoic.Programmatic
