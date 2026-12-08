import Processors

namespace Anechoic.Programmatic.Endpoint

def publishToBeGraph : Contract :=
  let inputPins : List (String × Shape) := [("model_sha256", digest), ("structure_sha256", digest), ("declaration_set", digest)]
  contract .architecture "publishToBeGraph" .publishToBeGraph .internal [.component .engineRuntime]
    { required := formalDispatchFields ++ inputPins }
    (formalProcessorReceipt "architecture" inputPins
      [("boundaries", boundTable), ("api_contracts", boundTable), ("formal_solutions", boundTable),
       ("to_be_graph", boundTable), ("validation_results", boundTable)])
    [success [.derived, .appliedHash, .graph], failure [.invalidBasis, .sourceRead, .validation, .sql], uncertainty]

def architectureEndpoints : List Contract := [publishToBeGraph]

end Anechoic.Programmatic.Endpoint
