---
atom_family: SPEC
atom_id: AN-S-1381
container:
  component: C21
tier: 1
context:
  viewpoint: DES
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1381@27
state:
  status: draft
  version: 28
  updated_at: '2026-12-02T09:18:58.459214+00:00'
---

## Summary

Delegate MCP calls to canonical Tools

## Claim

### Prose Claim

MCP maps Backend's JSON catalog to MCP Tools. Forward admitted calls under AN-S-3366. Backend owns Tool selection, validation, and dispatch under AN-S-1384.

Apply AN-S-5173 to direct Tool invocation.

## Details

MCP can read the Project Manifest and runtime settings through declared
interfaces for binding and startup.

Use the same Backend Tool definitions for catalog and dispatch. Preserve
Tool authority, failure behavior, and effect boundaries across transport.

### Reuse the MCP transport SDK

For AN-T-4205, use the official Python MCP SDK for stdio and Streamable
HTTP. Keep the existing Backend catalog and dispatch as the authority.
Check catalog and invocation across Projects with different admitted
Tools. A Rust gateway that replaces C21 is a parallel Beta candidate
using the official Rust MCP SDK.
