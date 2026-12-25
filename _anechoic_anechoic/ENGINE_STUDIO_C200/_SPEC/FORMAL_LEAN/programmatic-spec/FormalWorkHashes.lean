import Processing
import FormalActivationInputs

namespace Anechoic.Programmatic

def FormalWork.matchesDeclared (work : FormalWork) (hashes : FormalDeclaredHashes) : Bool :=
  match work with
  | .model manifests templates =>
    manifests == hashes.modelManifests && templates == hashes.templates
  | .structure _ identities => identities == hashes.componentIdentities
  | .architecture _ _ declarations => declarations == hashes.architectureDeclarations

end Anechoic.Programmatic
