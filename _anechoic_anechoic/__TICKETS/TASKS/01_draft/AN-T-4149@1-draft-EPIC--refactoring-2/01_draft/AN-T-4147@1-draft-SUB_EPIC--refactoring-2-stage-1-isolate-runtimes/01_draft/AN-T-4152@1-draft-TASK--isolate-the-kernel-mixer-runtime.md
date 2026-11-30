---
atom_family: TKT
atom_id: AN-T-4152
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T15:01:28+00:00'
---

## Summary

Isolate the Kernel Mixer Runtime

## Work

Isolate C59 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep native query, Atom refresh and publication behavior. Replace
direct imports of Tools and Adapters across the Runtime boundary.

## Runtime contract

C59 Kernel Mixer is a peer-closed Runtime at layer 1 under C15.
C62 Manifest Runtime and C66 Orchestrator run inside C59. Each is a
peer-open Component at layer 0. Runtime calls and Component imports
have separate rules. AN-T-4141 checks the direction of realized calls.

C59 owns the live Project DuckDB database, the source capture used for
queries, and the active publication generation and its checkpoint. It
publishes a generation with its checkpoint in one transaction. A failed
publication leaves the previous generation queryable.

The entry point is `FEATURE_PROGRAMMATIC.KERNEL_MIXER_C59.kernel_process`
in the Studio Python environment. C45 starts it for one Project with a
private Unix socket, the Project instance ID, and the Manifest digest.
Closure of the caller's input pipe stops the Runtime.

- **Health** (`GET /health`) reports Ready, the process ID, and the
  admitted Project and Manifest binding.
- **Workbench** (`POST /database`) admits a Project-bound request with
  a named operation, positional arguments, and keyword arguments. It
  serves query, schema, saved View, rebuild, and Atom Document requests.
- **Worker Runs** (`GET /jobs/worker-runs`) returns the C66 job records
  for the bound Project.
- **Atom Lifecycle** (`lifecycle` on Workbench) preserves the tool result
  and refreshes the projection from the reported file effects. Lifecycle
  tool Runtimes own file writes and the scoped reads that support them.
  C59 pins the Structure and streams its retained capture to the
  worker. Project Spec Draft allocation needs only the highest Spec
  number from the index and ingestion issues. The worker checks the
  Project Manifest, uses the attested Model through C75, and runs the
  existing source revalidation and write guards. An unconfirmed write
  makes the projection unavailable and requires a restart.
- **Manifest Compiler** is a child process call. C75 produces the Model
  and Structure artifacts. C62 publishes the Structure. C75 binds the
  attested Model in a child process and returns declared facts and
  validation results to C59.
- **Legacy Formal Claims** are compiled in a separate child process.
  The Kernel sends Declaration Markdown and Model class bindings.
  It uses the returned statements to compile the legacy SQL schema.
- **Code Access** checks the supplied paths, ownership and resolved
  imports in a C75 child. C59 publishes the returned findings.
- **Realization staging** calls C61 over a private JSON-lines stream.
  C61 uses the supplied source records and admitted Structure path to
  capture and resolve the Python graph, declarations, findings, and
  bindings. It returns changed and removed source records with the rows.
  C59 publishes them and updates the cache in one transaction.
- **Realization traces and measurements** use the same C61 process.
  C59 sends affected graph nodes for sidecar refresh and source paths
  for file measurements. C59 joins measurements to current Spec
  sizes and publishes the binding and audit rows.
- **Boundary lint** uses the C61 process for source capture and
  analysis. Its CLI retains its Project selection and compiler calls.

C59 owns the read adapters used for its source inventory, capture, and
watcher. The Kernel publishes source errors and applies the admitted
Model. The Realization Graph stays on the Python path for this Task.

## Offline Workbench verification

C59 owns the offline source reader, relation projection, schema and
registry generators, and audit worker under `offline_workbench`.
Their tests and image-input rules follow the new paths. The Console
backend's shared interface loads only the Kernel Workbench protocol.

The offline suite passed 278 cases, including deterministic asset
generation, incremental source and relation handling, Console startup
imports, and agreement on retired image inputs. C59 and C45 Code Access
passed.

The previous-image Model selector belongs to C59. It runs in the
admitted predecessor image with read-only codec mounts. For a beta
predecessor, it calls a separate C67 process over JSON. All eight
selection parity and image staging cases passed. C59, C45, and C67 Code
Access passed.

## Kernel startup verification

The C30 native selection adapter binds the Project root and active
Manifest. The Kernel uses the shared blocking error type and measures
Spec carriers in the snapshot adapter. A fresh Python process loads the
Kernel entry point with its own Packages and shared adapters.

The 54 Project selection, admission, error, and MCP stdio cases passed.
Another 27 Kernel, snapshot, and measurement cases passed. C59 Code
Access passed. Two import grants in the Adapter image test remain open.

## Formal Claim and Workbench contract verification

The legacy compiler preserved typed Model class bindings and declaration
provenance across the process boundary. A refused request did not stop
the next valid request. The Kernel entry point loaded without the
Formal Model Engine. The Console backend entry point loaded only the
Kernel Workbench protocol, which now also declares result delivery modes.

The focused suite passed 52 tests. The schema parity cases use the
sealed Model fixture at its relocated path under C15.

Code Access passed for C59 and C45 with the admitted Project Structure.
The Manifest grants name the Packages that consume each contract.
Lean state checks were unavailable in this environment.

## Atom Lifecycle worker verification

The MCP process test exercised Axiom, Applicable Principle, and
Project Contract Draft creation and publication. The worker rejected
a changed Model descriptor before writing. The Kernel test verified
that losing a write response invalidates its query projection.

All seven C59 Atom Lifecycle routes now use the worker. The retained
capture travels in JSON-lines records, including exact Markdown bytes,
Header values, and version witnesses. The worker reconstructs that
capture to apply the existing write guards. Tests cover Ticket
updates, assets, Spec archiving, and a duplicate introduced after
capture. The Structure stayed pinned when its file changed during
transfer. The C59 entry point loaded without the lifecycle package.

One beta Ticket status test refused its Model and Structure inputs
before dispatching the Atom Lifecycle CLI.

## Realization staging verification

The Workbench tests exercised cold startup, reuse of the persisted source
cache on restart, watcher refresh, import resolution, boundary findings
and read-error recovery with the C61 process running. The seven Graph
provider tests also passed.

The trace and measurement tests verified owner-scoped sidecar reads,
rollback on audit failure, and exact implementation, Test Package,
Test Asset and Spec counts. The C59 entry point and Boundary Lint
import without loading C43. The C61 lint operation accepted a valid
Component and refused one absent from the supplied Structure.

Active Solution AN-S-5194@3 answers Manifest AN-S-3047@36 under C15.
The prior Solution revision is archived. All 20 native import graph
cases passed with the updated pins, including enabled, disabled, and
rollback rebuilds. Two other Formal Spec cases still use old C21 pins.

## Local Release receipt

C63 run `stage1-4152-main` installed Studio `0.4.4.78` and verified
MCP Ready on the primary Project port `7777`. The accepted and image
build source is `b1c99b0b79d6a83fc6e1730915dcd8bccc68551d`.
The production image is
`sha256:b499ed8bfa7ffd7064b884026498c86a2504a0a503dae927b9106e45e9064c9a`.

Preflight, all 68 Static tests, all 71 MCP cases, all 123 Playwright
cases, and all 18 packaged smoke tests passed. The packaged smoke
reused the Dev E2E database. Static reported zero Python launch findings
under AN-S-5244@2.

After Ready, Workbench SQL returned 55,979 Atoms. This includes 50,254
Archived Atoms, 4,931 Current Atoms, and 794 Drafts. The production
index reported zero ingestion issues. OrbStack verified the exact
image was healthy on port 7777.

C63 wrote `.anechoic_runtime/simple_local_release/reports/stage1-4152-main.md`
under the primary Project root. C63 reported
`completed_with_cleanup_pending` again after the cleanup retry.
The receipt lists the retained resources.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
