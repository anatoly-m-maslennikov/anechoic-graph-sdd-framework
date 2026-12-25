"""Wire parsing for the live Specification Draft lifecycle slice."""

import re

from pydantic import ConfigDict
from pydantic.dataclasses import dataclass

CREATE_UPDATE = "atom_lifecycle_create_update_atom"
CHANGE_STATUS = "atom_lifecycle_change_atom_status"
ATOM_ID = re.compile(r"[A-Z][A-Z0-9]*-S-[1-9][0-9]*", re.ASCII)
SOURCE = re.compile(
    r"(?P<id>[A-Z][A-Z0-9]*-S-[1-9][0-9]*)(?:@(?P<version>[1-9][0-9]{0,19})(?P<draft>-draft)?)?",
    re.ASCII,
)
MAX_VERSION = (1 << 64) - 1


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class CreateDraft:
    owner: str
    tier: int
    viewpoint: str
    template: str
    summary: str
    content: str


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class EditDraft:
    atom_id: str
    version: int
    expected_updated_at: str
    summary: str | None
    content: str | None


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class DeriveDraft:
    atom_id: str
    version: int | None
    status: str | None
    copy: bool
    summary: str | None
    content: str | None


@dataclass(frozen=True, config=ConfigDict(strict=True, extra="forbid"))
class ReadyDraft:
    atom_id: str
    version: int


def require_text(value, field, *, multiline=False):
    if not isinstance(value, str) or not value.strip() or "\x00" in value:
        raise ValueError(f"Expected nonempty {field}")
    if not multiline and ("\n" in value or "\r" in value):
        raise ValueError(f"Expected one line for {field}")
    return value


def require_version(value):
    if type(value) is not int or not 1 <= value <= MAX_VERSION:
        raise ValueError("Expected an explicit admitted revision version")
    return value


def create_request(args):
    header = args.get("header")
    if not isinstance(header, dict) or header.keys() != {
        "atom_family",
        "container",
        "tier",
        "context",
    }:
        raise ValueError("Expected the authored Specification header fields")
    if (
        header["atom_family"] != "SPEC"
        or type(header["tier"]) is not int
        or header["tier"] < 0
    ):
        raise ValueError("Expected a Specification with an authored tier")
    container, context = header["container"], header["context"]
    if not isinstance(container, dict) or container.keys() != {"component"}:
        raise ValueError(
            "Select the Specification owner by Component identity"
        )
    if not isinstance(context, dict) or context.keys() != {
        "template",
        "viewpoint",
    }:
        raise ValueError("Expected a Template and Viewpoint")
    owner = require_text(container["component"], "Component identity")
    if re.fullmatch(r"C[0-9]+", owner, re.ASCII) is None:
        raise ValueError("Invalid Component identity")
    return CreateDraft(
        owner,
        header["tier"],
        require_text(context["viewpoint"], "Viewpoint"),
        require_text(context["template"], "Template"),
        require_text(args.get("summary"), "Summary"),
        require_text(args.get("content"), "content", multiline=True),
    )


def edit_request(args):
    selector = require_text(args.get("atom_id"), "Draft reference")
    match = SOURCE.fullmatch(selector)
    if match is None or not match["draft"] or args.get("header") is not None:
        raise ValueError(
            "Expected the exact Draft reference without a replacement header"
        )
    summary, content = args.get("summary"), args.get("content")
    if summary is None and content is None:
        raise ValueError("Edit requires Summary or content")
    return EditDraft(
        match["id"],
        require_version(int(match["version"])),
        require_text(
            args.get("expected_updated_at"), "last confirmed update marker"
        ),
        None if summary is None else require_text(summary, "Summary"),
        None
        if content is None
        else require_text(content, "content", multiline=True),
    )


def derive_request(args):
    selector = SOURCE.fullmatch(
        require_text(args.get("atom_id"), "source reference")
    )
    if (
        selector is None
        or args.get("header") is not None
        or args.get("expected_updated_at") is not None
    ):
        raise ValueError(
            "Expected a source reference without replacement header or edit marker"
        )
    version = (
        None
        if selector["version"] is None
        else require_version(int(selector["version"]))
    )
    status = (
        "active"
        if version is None
        else ("draft" if selector["draft"] else None)
    )
    summary, content = args.get("summary"), args.get("content")
    return DeriveDraft(
        selector["id"],
        version,
        status,
        args.get("copy", False),
        None if summary is None else require_text(summary, "Summary"),
        None
        if content is None
        else require_text(content, "content", multiline=True),
    )


def parse_request(tool, args):
    if not isinstance(args, dict):
        raise TypeError("Expected a tool argument object")
    if tool == CHANGE_STATUS:
        if (
            args.keys() != {"atom_id", "version", "target_status"}
            or args["target_status"] != "ready"
        ):
            raise ValueError("Expected an explicit Draft to Ready request")
        atom_id = require_text(args["atom_id"], "Atom ID")
        if ATOM_ID.fullmatch(atom_id) is None:
            raise ValueError(
                "Status change requires a bare Specification Atom ID"
            )
        return ReadyDraft(atom_id, require_version(args["version"]))
    supported = {
        "atom_id",
        "copy",
        "edit",
        "expected_updated_at",
        "remove_relations",
        "header",
        "summary",
        "content",
    }
    if tool != CREATE_UPDATE or args.keys() - supported:
        raise ValueError("Unsupported lifecycle tool or arguments")
    copy, edit = args.get("copy", False), args.get("edit", False)
    if (
        type(copy) is not bool
        or type(edit) is not bool
        or (copy and edit)
        or args.get("remove_relations") is not None
    ):
        raise ValueError(
            "Expected one authoring mode without relation changes"
        )
    if edit:
        return edit_request(args)
    if copy or args.get("atom_id") is not None:
        return derive_request(args)
    if args.get("expected_updated_at") is not None:
        raise ValueError("An update marker requires an exact Draft edit")
    return create_request(args)
