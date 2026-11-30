"""Read and revalidate a selected native Ticket."""

from hashlib import sha256

from .....ADAPTERS_C30.ADAPTERS_C30__shared import CEILINGS, ReadContext
from .....ADAPTERS_C30.carriers.content.content__shared import (
    frontmatter_bounds,
    parse_carrier,
)
from .....ADAPTERS_C30.sources.inventory.inventory__shared import (
    capture_native,
    revalidate_native,
)

from ...common import InputError, SourceChanged
from .._ticket_companion_checks import _check_ticket_tree
from ..native_update_selection import _branch
from .directory_effect import _read_tree


def _capture_ticket(v):
    selection, path, selected = v["selection"], v["path"], v["selected"]
    companion = path.with_suffix("")
    tree = (
        _read_tree(selection.root, companion)
        if v["close_tree"] and companion.is_dir()
        else None
    )
    previous = v["previous_capture"]
    capture = (
        v["capture_native_fn"](selection, domains=v["domains"])
        if previous is None
        else revalidate_native(selection, previous)
    )
    _check_capture(v, capture)
    if v["placement"]:
        _branch(
            selection, path, selected["status"], selected, capture.atoms
        )
    _check_ticket_tree(
        selection,
        path,
        selected,
        capture,
        tree,
        v["close_tree"],
        v["require_terminal"],
    )
    return tree, capture


def _check_capture(v, capture):
    selected = v["selected"]
    if capture.errors:
        raise SourceChanged("Native carrier capture is incomplete.")
    fresh = [
        row
        for row in capture.atoms
        if row.get("ref") == v["target"]["ref_id"]
        and row.get("status_group") == selected["status_group"]
    ]
    if len(fresh) != 1 or any(
        fresh[0].get(key) != selected.get(key)
        for key in (
            "source_path",
            "id",
            "ref",
            "_exact_ref",
            "version",
            "status",
            "status_group",
            "header_json",
            "_content_bytes",
        )
    ):
        raise SourceChanged(
            "Current Ticket source changed after selection."
        )


def _read_ticket_bytes(selection, path, digest, selected):
    reader = ReadContext(
        roots=[str(selection.control_root)], limits=dict(CEILINGS)
    )
    raw = reader.read(path)
    bounds = frontmatter_bounds(raw)
    if (
        bounds is None
        or sha256(raw).hexdigest() != digest
        or raw[bounds[2] :] != selected.get("_content_bytes")
    ):
        raise SourceChanged(
            "Current Ticket source changed after selection."
        )
    if parse_carrier(raw, path).metadata != selected.get("header_json"):
        raise SourceChanged(
            "Current Ticket header changed after selection."
        )
    return raw, bounds


def read_ticket(
    selection,
    target,
    selected,
    digest,
    path,
    *,
    close_tree=False,
    placement=False,
    require_terminal=False,
    previous_capture=None,
    domains=None,
    capture_native_fn=capture_native,
):
    try:
        tree, capture = _capture_ticket(locals())
        raw, bounds = _read_ticket_bytes(selection, path, digest, selected)
    except InputError:
        raise
    except SourceChanged:
        raise
    except (OSError, RuntimeError, TypeError, ValueError) as error:
        raise SourceChanged(
            "Native source is unavailable or changed."
        ) from error
    return raw, bounds, tree, capture
