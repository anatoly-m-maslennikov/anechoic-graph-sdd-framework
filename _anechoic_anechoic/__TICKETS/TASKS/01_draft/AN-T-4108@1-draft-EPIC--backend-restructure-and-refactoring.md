---
atom_family: TKT
atom_id: AN-T-4108
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: "2026-11-29T00:28:49Z"
---

## Summary

Backend restructure and refactoring

## Objective

Separate Studio runtimes by responsibility. Connect them through
versioned call interfaces and enforce zero imports between runtime
implementations. Keep the DB Server as the owner of the live DuckDB.

## Work

1. **Define the purpose, boundaries and contracts of each runtime and
   component.** Record what each one owns and which calls it provides
   and uses. Capture the design in AN-T-4109.
2. **Run each runtime independently.** Give the DB Server, Input
   Stage, Canon builders, tools and API Gateway their own entry
   points and process lifecycles. Host the Orchestrator in the API
   Gateway Runtime. Start with the existing implementations.
3. **Remove all imports between runtimes.** Replace them with versioned
   calls and structured job results. Build each runtime independently
   in CI. Check import and package dependencies, including between
   runtimes written in the same language.
4. **Port the DB Server to Rust first.** Preserve the query, batch load
   and publication contracts verified in the earlier steps.
   Profile the resulting Studio path before selecting any further
   Rust work.

Keep the Orchestrator focused on scheduling and job state within the
API Gateway Runtime. Keep protocol handling and dispatch in the API
Gateway. Split the Orchestrator into its own Runtime if needed.
Consider a Rust port only if profiling shows that the component
itself limits the measured workload.

## Acceptance

Each runtime builds independently. Contract tests exercise the actual
process boundaries. A failed publication leaves the previous generation
queryable. A successful publication makes the generation and its
checkpoint visible together.

Run the same contract tests against the current DB Server and the Rust
DB Server. Preserve IWE Web and MCP queries and lifecycle behavior.

Verify cold startup, watcher-triggered refresh, a lifecycle write and
queries from both client interfaces on the same Project. Record
foreground Ready and Archive completion separately.

## Related work

AN-T-4107 covers the existing Studio Atom capture handoff. AN-T-4101
covers the Realization Graph hot path. AN-T-4100 covers Rust to Lean.
