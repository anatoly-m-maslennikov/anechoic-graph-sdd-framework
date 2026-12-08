---
atom_family: SPEC
atom_id: AN-S-5255
container:
  component: C00
tier: 1
context:
  template: applicable_principle
  viewpoint: SWD
state:
  status: draft
  version: 1
  updated_at: '2026-12-02T09:20:31.564231+00:00'
---
## Summary

Prefer proven implementations for common Studio capabilities

## Claim

### Prose Claim

Apply AN-S-1951 in Studio. Before adding or replacing common infrastructure, check for a suitable implementation in the Project, the platform, or a maintained external library or service. Use the proven implementation if it meets the Component contract and reduces the work Studio must maintain.

Record the decision in the Component Spec. Name the implementation and the code it can replace. Record the behavior and authority that stay with Studio, and the evidence for compatibility. Give a specific reason when Studio needs custom code.

## Details

### Review criteria

Check the actual callers, supported hosts and packaged runtime, dependency version and license, failure and recovery behavior, and Project isolation. Prefer the smallest change that removes duplicated code. Adoption requires the normal Component Spec and implementation workflow.

### Parallel Beta Components

Use a new Beta Component alongside the current Component when reuse
changes process topology, the owner of durable state or recovery, or a
published interface. Give the candidate a distinct Component identity and
an explicit selection path. Isolate its state and compare both paths on
the same Project fixtures before proposing cutover. Use the precedent in
AN-T-2976. An implementation-only change can stay within the Component
when its contract and ownership are preserved.

### Initial candidates for AN-T-4202

- **Database Server (C71).** Evaluate DuckDB 2.0 Quack and the pinned Rust `duckdb` crate before maintaining custom SQL transport. Keep Project binding, admitted generation, read-only query limits, and retained results in the C71 contract. Check DuckPGQ and queries during refresh on a disposable Project database. [Quack](https://duckdb.org/docs/2.0/quack/overview)
- **API Backend (C91).** Reuse Starlette, Uvicorn, and the existing descriptor-derived OpenAPI export. Evaluate generated Workbench client types and extend existing Schemathesis checks. Keep Tool admission and invocation semantics on the live Backend. Coordinate with AN-T-4076. [openapi-typescript](https://openapi-ts.dev/introduction) · [Schemathesis](https://schemathesis.readthedocs.io/en/stable/)
- **MCP gateway (C21).** Reuse the official Python MCP SDK for stdio and Streamable HTTP. Evaluate the official Rust SDK if the gateway moves to Rust. Verify that both Tool discovery and calls use the selected Project's live Backend. [Python SDK](https://github.com/modelcontextprotocol/python-sdk) · [Rust SDK](https://github.com/modelcontextprotocol/rust-sdk)
- **Orchestrator (C68).** Evaluate reusing C91's Starlette and Uvicorn Unix-socket serving pattern. Preserve request limits, socket permissions, worker lifecycle, and generation admission and recovery. Evaluate durable workflow services only if a demonstrated recovery requirement warrants the extra service. [Uvicorn](https://uvicorn.dev/settings/#socket-binding)
- **Atom loader (C30).** Reuse the existing Rust `notify` watcher and DuckDB Appender. Check whether a maintained debouncer removes custom rename or batching code. Preserve per-Project scope, path exclusions, missed-event reconciliation, and Atom staging rules. Coordinate watcher work with AN-T-4200. [notify-debouncer-full](https://docs.rs/notify-debouncer-full/latest/notify_debouncer_full/) · [DuckDB Appender](https://duckdb.org/docs/2.0/data/appender)
- **Source Capture loader (C61).** Reuse the shared watcher event source and existing Tree-sitter grammars. Review file traversal and staging helpers for duplication. Preserve Source Capture admission, source locations, and graph inputs. Check full and incremental results on the same fixtures. [Tree-sitter](https://tree-sitter.github.io/tree-sitter/)
