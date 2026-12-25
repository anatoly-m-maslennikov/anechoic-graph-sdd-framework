"""Check that a carrier Header agrees with its filename revision marker."""


def checked_identity(header, filename):
    state = header.get("state") or {}
    version = state.get("version")
    status = state.get("status")
    reference = filename.ref
    if (
        header.get("atom_id") != reference.atom_id
        or type(version) is not int
        or version < 1
        or not isinstance(status, str)
        or (status == "draft") != reference.draft
        or (status in {"draft", "archived"}) != (reference.version is not None)
        or (reference.version is not None and version != reference.version)
    ):
        raise ValueError(
            f"Carrier identity disagrees with filename: {filename.path}"
        )
    return version, status
