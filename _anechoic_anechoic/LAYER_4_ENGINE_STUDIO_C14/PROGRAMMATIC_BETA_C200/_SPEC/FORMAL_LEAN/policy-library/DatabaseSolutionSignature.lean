import DbServerSolution
import DbAdapterSolution

namespace Anechoic.LocalDatabase.SolutionSignature

open FormalSpec FormalSpec.Api Anechoic.DbServer.Solution Anechoic.DbAdapter.Solution

def server (contract : IpcContract access) : Type :=
  Exchange → NativeOperations → contract.input.parameters → contract.output

def open_connection (contract : AccessMode → IpcContract access) : Type :=
  Exchange → NativeOperations → ConnectionRegistry → (mode : AccessMode) →
    (contract mode).input.parameters → ConnectionRegistry × (contract mode).output

def execute_sql (contract : AccessMode → IpcContract access) : Type :=
  Exchange → NativeOperations → ConnectionRegistry → List NativeWrite → (mode : AccessMode) →
    (contract mode).input.parameters → Option (List NativeWrite × (contract mode).output)

def adapter (contract : ImportContract access) : Type :=
  Exchange → ServerCalls → contract.input.parameters → contract.output

end Anechoic.LocalDatabase.SolutionSignature
