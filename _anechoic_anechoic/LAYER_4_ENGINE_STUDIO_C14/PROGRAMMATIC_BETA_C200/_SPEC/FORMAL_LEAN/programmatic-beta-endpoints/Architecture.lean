import Processors

namespace Anechoic.Programmatic.Endpoint

def publishToBeGraph : Contract :=
  let inputPins : List (String × Shape) := [("model_sha256", digest), ("structure_sha256", digest), ("declaration_set", digest)]
  contract .architecture "publishToBeGraph" .publishToBeGraph .internal [.component .engineRuntime]
    { required := formalDispatchFields ++ inputPins }
    (formalProcessorReceipt "architecture" inputPins
      [("formal_spec", boundTable),
       ("warnings", .array (.record [("source", .text), ("diagnostic", .text)] []))])
    [success [.derived, .appliedHash, .buildRecords], failure [.invalidBasis, .sourceRead, .sql], uncertainty]

def architectureEndpoints : List Contract := [publishToBeGraph]

end Anechoic.Programmatic.Endpoint
