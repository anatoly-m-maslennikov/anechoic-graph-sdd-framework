import project.anechoic_structure

namespace Anechoic.Programmatic

inductive MethodRule where
  | module_statement_limit
  | formal_statement_limit
  | official_logging_api
  | no_direct_operation_deadline
  deriving DecidableEq, Repr

structure MethodStandard where
  owner : Component
  rule : MethodRule
  deriving DecidableEq, Repr

def method_standards : List MethodStandard :=
  [.module_statement_limit, .formal_statement_limit, .official_logging_api,
   .no_direct_operation_deadline].map (MethodStandard.mk .programmaticBeta)

private def owns (owner component : Component) : Nat → Bool
  | 0 => owner == component
  | fuel + 1 => owner == component ||
    ((parent component).map (fun container => owns owner container fuel)).getD false

def MethodStandard.applies_to (standard : MethodStandard) (component : Component) : Bool :=
  owns standard.owner component components.length

def formal_statement_limit : Nat := 25

#guard components.all fun component =>
  method_standards.all fun standard => standard.applies_to component
#guard (MethodStandard.mk .tools .official_logging_api).applies_to .atomLifecycle
#guard !(MethodStandard.mk .tools .official_logging_api).applies_to .projectModel
#guard !(MethodStandard.mk .tools .official_logging_api).applies_to .programmaticBeta

end Anechoic.Programmatic
