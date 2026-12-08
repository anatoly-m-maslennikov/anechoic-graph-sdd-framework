---
atom_family: SPEC
atom_id: AN-S-3179
container:
  component: C9
tier: 3
context:
  viewpoint: SWD
state:
  status: "archived"
  version: 7
  updated_at: "2026-11-23T01:48:06.191805+00:00"
---

## Summary

Design Package entry Modules

## Claim

### Prose Claim

A Package is a logical group of owned Modules or nested Packages. In a file-based
Realization, a directory carries the Package. Use the declared ownership to
identify the Package, its parent, and its siblings. Evaluate each Package
separately. A folder with only child Packages does not need an entry Module for
their code.

A Component Package is the Realization Package of a Component. An ordinary
Package becomes a Component Seed when it gets a Component Seed Manifest.

Declare Module or symbol exports in `boundaries.code.exports`. Unlisted entries
are private to the owning Package. When the export map is absent, use the Module
marker. An explicit export with omitted visibility is shared.

For an ordinary nested Package, use the owning Component Manifest.
Qualify each entry by the Package path relative to the Component.
Use that qualified entry in the caller's import rule.

- `private` allows the owning Package.
- `shared` also allows the immediate parent and siblings.
- `public` allows any caller at the export boundary.

An export can add named callers to its visibility. Each cross-Package import
must satisfy the export and the applicable `boundaries.code.imports` rules.
Imports default to direct children, siblings, and public entries. A list adds
named dependencies. An `only` list restricts imports, and an empty `only` list
allows zero cross-Package imports. Keep inherited restrictions in effect.

At the first divergence in Component ancestry, when both siblings have numeric
layers, require the provider's layer to be lower. Allowlists preserve this order.

Give each Package with direct authored code exactly one direct
`__shared` entry Module. Apply the rule to Component Packages, Component
Seeds, ordinary nested Packages, and Test Packages. Put the entry Module
and implementation Modules in the same Package directory.

Use the defining Package's entry for cross-Package imports by default.
Declare shared, public, and named exports on the entry Module.
For a direct import from an implementation Module, declare the exact
Module or symbol in the applicable imports and exports. Apply all
visibility, inherited import restrictions, and layer order.

Record declared direct imports in the Realization Graph review. A
repeated dependency can indicate a Package or Component that belongs at
a higher structural level with its own Contract.

Import a symbol from the Package that defines it. The
entry may expose a symbol from its own implementation Modules. A caller
that lacks access can use an operation the permitted Package owns.
That operation keeps foreign symbols inside its implementation.

## Details

In `orders/`, `orders__shared` can expose shared Order operations and
declare public exports for the operations in the Contract. `price_rules`
stays Package-local. A child Package such as `orders/validation/` has
its own `validation__shared` entry Module.

This classification applies across programming languages. A language adapter
resolves its own Module names and imports before applying the same Package
access rules.

## References

AN-S-2596, AN-S-3102, AN-S-3103, AN-S-2971, AN-S-3013, AN-S-3015,
AN-S-3016, and AN-T-2944.
