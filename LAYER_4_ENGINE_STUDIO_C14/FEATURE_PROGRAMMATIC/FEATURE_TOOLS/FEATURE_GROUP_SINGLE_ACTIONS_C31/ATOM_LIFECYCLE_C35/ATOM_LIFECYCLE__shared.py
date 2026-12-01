"""Compile and validate Atom declarations and placement."""

from . import common as common_module
from . import effects as effects_module
from .sources import source__shared as source_module
from .carriers.atom_population import compile_atom_population_model
from .carriers.carrier__shared import render_carrier
from .common import InputError, SourceChanged, result
from .carriers.content.content_constraints__shared import (
    compile_content_constraints,
    load_content_constraints,
)
from .effects import Result
from .carriers.header.header_constraints__shared import (
    compile_header_constraints,
    load_header_constraints,
)
from .carriers.header_ordering import (
    compile_header_ordering,
    load_header_ordering,
    validate_header_order,
)
from .carriers.header_relation_rules import (
    compile_header_relation_rules,
    load_header_relation_rules,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.carriers.header.header__shared import (
    ticket_status_options,
)
from .sources.placement.placement__shared import (
    _predecessor_status,
    _role_root,
    derive_destination,
)
from .sources.placement.placement_model import (
    active_placement,
    bind_placement,
    compile_placement,
    load_placement,
)
from .sources.placement.placement_sources import (
    bootstrap_rows,
    inventory,
    pin,
    read_selected,
    validate_selection,
)
from .carriers.role_form_schema import (
    RoleFormSchema,
    compile_role_form,
    load_role_form,
)
from .sources.source__shared import select_source, select_sources
from .sources.source_binding import SourceSelectionError, bind_query_reader
from .status_model import (
    StatusModel,
    _staged_declarations,
    compile_status_model,
    load_status_model,
    status_memberships,
)

__all__ = [
    "InputError",
    "Result",
    "RoleFormSchema",
    "SourceChanged",
    "SourceSelectionError",
    "StatusModel",
    "_predecessor_status",
    "_role_root",
    "_staged_declarations",
    "active_placement",
    "bind_placement",
    "bind_query_reader",
    "bootstrap_rows",
    "common_module",
    "compile_atom_population_model",
    "compile_content_constraints",
    "compile_header_constraints",
    "compile_header_ordering",
    "compile_header_relation_rules",
    "compile_placement",
    "compile_role_form",
    "compile_status_model",
    "derive_destination",
    "effects_module",
    "inventory",
    "load_content_constraints",
    "load_header_constraints",
    "load_header_ordering",
    "load_header_relation_rules",
    "load_placement",
    "load_role_form",
    "load_status_model",
    "pin",
    "read_selected",
    "render_carrier",
    "result",
    "select_source",
    "select_sources",
    "source_module",
    "status_memberships",
    "ticket_status_options",
    "validate_header_order",
    "validate_selection",
]
