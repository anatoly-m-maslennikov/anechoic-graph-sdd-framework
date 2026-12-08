import project.anechoic_solution
import Intake
import Services

namespace Anechoic.Programmatic

structure ComponentManifest where
  identity : Identity
  allow : Work → Bool
  contract : ContractKind
  solution : Solution

def manifest (component : Component) : ComponentManifest :=
  { identity := identity component
    allow := permitsWork component
    contract := contractKind component
    solution := ⟨implementationLanguage component, lifetime component,
      process_lifetime (.component component), children component⟩ }

end Anechoic.Programmatic
