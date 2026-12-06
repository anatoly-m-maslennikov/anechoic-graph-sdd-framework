import LifecycleFileOutcome

namespace Anechoic.Programmatic.Endpoint

/-- Confirmed mutations remain in place. Return one error and the exact confirmed prefix. -/
def acceptsMvpFileError (spec : Contract) (call : LifecycleCall) (plan : List LifecycleStep)
    (confirmed : List CommittedLifecycleStep) (error : ExplicitError) : Bool :=
  call.matches spec && confirmed.length < plan.length &&
    (plan.take confirmed.length).all (fun step => step.admitted call spec) &&
    confirmsPrefix call spec plan confirmed &&
    allowsTerminalError spec confirmed (if error.fault == .outcomeUnknown then .unknown else .failed) error

end Anechoic.Programmatic.Endpoint
