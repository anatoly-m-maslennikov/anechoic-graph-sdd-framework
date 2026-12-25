import LoaderContracts

namespace Anechoic.Programmatic.Endpoint

/-- Read admitted files through File Adapter and parse their source formats.
    Stage Atoms, Manifests, Templates, and other ANECHOIC source independently
    of the Project schema. Write STG and assigned parse issue rows through DB Adapter. -/
def load_anechoic : Contract :=
  contract .anechoicLoader "load_anechoic" .stageAnechoic .internal [.component .engineRuntime, .component .sourceLoaders]
    { required := loaderRequestFields .anechoic }
    (stagingReceiptShape .anechoic)
    [success [.staging, .diagnostics], failure [.sourceRead, .invalidBasis, .sql], uncertainty]

def settleAnechoicLoad : RuntimeState → LoaderBatch → LoaderIssueTable → LoaderCommit → Option RuntimeState :=
  settleLoaderCommit .anechoic

def start_loaders : Contract :=
  contract .sourceLoaders "start_loaders" .manageSourceLoaders .internal [.component .engineRuntime]
    { required := [("project_folder", .text), ("anechoic_folder", .text), ("project_prefix", .text)] }
    (stagingReceiptShape .anechoic)
    [success [], failure [.invalidBasis, .sourceRead, .sql], uncertainty]

def stop_loaders : Contract :=
  contract .sourceLoaders "stop_loaders" .manageSourceLoaders .internal [.component .engineRuntime]
    { required := [("project_folder", .text)] } (.record [] [])
    [success [], failure [.invalidBasis, .io], uncertainty]

def anechoicLoaderEndpoints : List Contract := [load_anechoic]

end Anechoic.Programmatic.Endpoint
