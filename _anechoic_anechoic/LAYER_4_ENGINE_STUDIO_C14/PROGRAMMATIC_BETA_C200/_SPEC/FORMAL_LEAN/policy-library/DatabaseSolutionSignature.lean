import SolutionEntry
import DbServerSolution
import DbAdapterSolution

namespace Anechoic.LocalDatabase.SolutionSignature

open FormalSpec FormalSpec.Api Anechoic.DbServer.Solution Anechoic.DbAdapter.Solution
open Lean Elab Command Meta

def server (contract : IpcContract access) : Type :=
  Exchange → NativeOperations → contract.input.parameters → contract.output

def open_connection (contract : AccessMode → IpcContract access) : Type :=
  Exchange → NativeOperations → ConnectionRegistry → (mode : AccessMode) →
    (contract mode).input.parameters → ConnectionRegistry × (contract mode).output

def execute_sql (contract : AccessMode → IpcContract access) : Type :=
  Exchange → NativeOperations → ConnectionRegistry → (mode : AccessMode) →
    (contract mode).input.parameters → (contract mode).output

def adapter (contract : ImportContract access) : Type :=
  Exchange → ServerCalls → contract.input.parameters → contract.output

def check_exact_type (solution signature : Name) : CommandElabM Unit :=
  liftTermElabM do
    let actual ← inferType (← mkConstWithFreshMVarLevels solution)
    let signature ← mkConstWithFreshMVarLevels signature
    forallTelescopeReducing (← inferType signature) fun arguments _ => do
      let expected := mkAppN signature arguments
      unless ← isDefEq actual expected do
        throwError "Solution has type {actual}, expected {← whnf expected}"

end Anechoic.LocalDatabase.SolutionSignature
