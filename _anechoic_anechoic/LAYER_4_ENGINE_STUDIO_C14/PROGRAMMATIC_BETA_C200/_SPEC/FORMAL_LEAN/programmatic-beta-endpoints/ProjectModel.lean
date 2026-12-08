import Processors

namespace Anechoic.Programmatic.Endpoint

/-- The Model Manifest set pins the entity, relation, and Occurrent declarations. -/
def compileModelAndTemplates : Contract :=
  let sourcePins : List (String × Shape) := [("model_manifest_set", digest), ("template_set", digest)]
  contract .projectModel "compileModelAndTemplates" .compileModelAndTemplates .internal [.component .engineRuntime]
    { required := formalDispatchFields ++ sourcePins }
    (formalProcessorReceipt "project_model" sourcePins
      [("compiled_model", boundTable), ("resolved_templates", boundTable)])
    [success [.derived, .appliedHash], failure [.invalidBasis, .sourceRead, .validation, .sql], uncertainty]

def projectModelEndpoints : List Contract := [compileModelAndTemplates]

end Anechoic.Programmatic.Endpoint
