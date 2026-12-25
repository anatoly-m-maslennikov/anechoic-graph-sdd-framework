import CanonOwnedTables

namespace Anechoic.Programmatic.Endpoint.CanonExecutionMode

open CanonOwnedTables (Builder)

inductive Mode where
  | bootstrapFiles | regularDatabase
  deriving DecidableEq, Repr

/-- Authority here is supplied by the admission boundary, not by authored input. -/
inductive Transport where
  | files (workspace : String)
  | database (project : String) (runtime : String) (database : String)
  deriving DecidableEq, Repr

structure Route where
  input : Transport
  output : Transport
  deriving DecidableEq, Repr

def admits (mode : Mode) (route : Route) : Bool :=
  route.input == route.output && (match mode, route.input with
    | .bootstrapFiles, .files workspace => !workspace.trimAscii.isEmpty
    | .regularDatabase, .database project runtime database =>
      [project, runtime, database].all fun key => !key.trimAscii.isEmpty
    | _, _ => false)

def admitsPipeline (mode : Mode) (stages : List (Builder × Route)) : Bool :=
  match stages with
  | [(.model, model), (.structure, structureRoute), (.formalSpec, formalSpec)] =>
    admits mode model && model == structureRoute && model == formalSpec
  | _ => false

def dependencies : Builder → List Builder
  | .model => []
  | .structure => [.model]
  | .formalSpec => [.model, .structure]

/-- Database write authorization is required in regular mode only. The DB
    receipt is not a valid outcome for a local artifact build. -/
def dbWrites (mode : Mode) (builder : Builder) : List String :=
  match mode with
  | .bootstrapFiles => []
  | .regularDatabase => builder.tables

inductive ResultBoundary where
  | localArtifact | databaseCommit | knownFailure | unknownDatabaseCommit
  deriving DecidableEq, Repr

def acceptsResult (mode : Mode) : ResultBoundary → Bool
  | .localArtifact => mode == .bootstrapFiles
  | .databaseCommit | .unknownDatabaseCommit => mode == .regularDatabase
  | .knownFailure => true

end Anechoic.Programmatic.Endpoint.CanonExecutionMode
