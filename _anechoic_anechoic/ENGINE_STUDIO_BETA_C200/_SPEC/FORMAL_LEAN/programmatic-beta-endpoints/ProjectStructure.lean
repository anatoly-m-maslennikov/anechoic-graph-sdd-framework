import Processors

namespace Anechoic.Programmatic.Endpoint

def compileStructure : Contract :=
  let inputPins : List (String × Shape) := [("model_sha256", digest), ("identity_set", digest)]
  contract .projectStructure "compileStructure" .compileStructure .internal [.component .engineRuntime]
    { required := formalDispatchFields ++ inputPins }
    (formalProcessorReceipt "project_structure" inputPins
      [("project_identity", boundTable), ("component_identities", boundTable),
       ("endpoint_identities", boundTable),
       ("warnings", .array (.record [("source", .text), ("diagnostic", .text)] []))])
    [success [.derived, .appliedHash, .buildRecords], failure [.invalidBasis, .sourceRead, .sql], uncertainty]

def projectStructureEndpoints : List Contract := [compileStructure]

end Anechoic.Programmatic.Endpoint
