"""Report changes to public projections."""


class ProjectionObservability:
    def _record_projection_change(self, change, started):
        self._info_edit(
            "delete", "atoms", change.deleted_atoms, started, change.reference
        )
        self._info_edit(
            "delete", "scope_units", change.deleted_scopes, started
        )
        self._info_edit(
            "insert", "atoms", change.inserted_atoms, started, change.reference
        )
        self._info_edit(
            "insert", "scope_units", change.inserted_scopes, started
        )
        self._info_edit(
            "update", "graph", change.graph_rows, started, change.reference
        )
        return bool(
            change.deleted_atoms
            or change.deleted_scopes
            or change.inserted_atoms
            or change.inserted_scopes
            or change.graph_rows
        )
