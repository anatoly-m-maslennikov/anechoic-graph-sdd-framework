# CLI Interface

The CLI Interface is the shell client of the Programmatic Beta API Backend (C206), alongside MCP (C207) and IWE Console (C208). It exposes the backend's admitted tool catalog and calls without owning Project admission or lifecycle behavior.

## Entry points

- **Global `ane` on `PATH`:** requires an explicit `--project-id` for Project-scoped requests. It does not infer a Project from the working directory.
- **`<project>/.anechoic_runtime/cli`:** a generated, credential-free wrapper. On each invocation it locates the Project root relative to itself, reads the Project ID from the root Project Declaration, and delegates to `ane` with that ID. The wrapper does not use the caller's working directory to select a Project.

## Backend boundary

The CLI resolves the supplied ID to an admitted binding for the running Beta API Backend. The backend remains responsible for authorizing and dispatching the request. A missing or invalid declaration, ambiguous ID, or unavailable binding must produce an error rather than select another Project. The CLI must not retry a write whose outcome is unknown.

The wrapper, Project Declaration, and command line must not contain runtime credentials. The CLI does not start another engine or bypass the API Backend to access storage or invoke lifecycle code.

## Status

Component scaffold only. Component registration, executable packaging, wrapper generation, and runtime binding discovery are not implemented here.
