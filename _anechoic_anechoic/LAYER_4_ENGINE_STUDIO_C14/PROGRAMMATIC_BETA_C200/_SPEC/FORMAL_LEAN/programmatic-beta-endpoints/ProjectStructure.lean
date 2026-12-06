import Processors

namespace Anechoic.Programmatic.Endpoint

def compileStructure : Contract :=
  let inputPins : List (String × Shape) := [("model_sha256", digest), ("identity_set", digest)]
  contract .projectStructure "compileStructure" .compileStructure .internal [.component .engineRuntime]
    { required := formalDispatchFields ++ inputPins }
    (formalProcessorReceipt "project_structure" inputPins
      [("component_identities", boundTable), ("seed_identities", boundTable)])
    [success [.derived, .appliedHash], failure [.invalidBasis, .sourceRead, .validation, .sql], uncertainty]

def projectStructureEndpoints : List Contract := [compileStructure]

end Anechoic.Programmatic.Endpoint
