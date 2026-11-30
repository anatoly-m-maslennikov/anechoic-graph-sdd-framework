"""Names exported by the Atom Lifecycle worker."""

LIFECYCLE_WORKER = "FEATURE_PROGRAMMATIC.FEATURE_TOOLS.native_lifecycle_cli"
LIFECYCLE_TOOLS = frozenset(
    {
        "atom_lifecycle_direct_update",
        "atom_lifecycle_create_draft",
        "atom_lifecycle_change_status",
        "atom_lifecycle_archive",
        "atom_lifecycle_promote_draft",
        "atom_lifecycle_update",
        "atom_lifecycle_create_asset",
    }
)
