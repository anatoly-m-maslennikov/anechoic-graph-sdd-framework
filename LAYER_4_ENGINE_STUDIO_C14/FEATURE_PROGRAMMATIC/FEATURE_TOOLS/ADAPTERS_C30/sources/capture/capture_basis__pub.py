"""Describe full and addressed captures from the committed source basis."""

from .native_capture_merge__pub import delta_prior


def _binding(selection):
    return {
        "root": str(selection.root),
        "control_root": selection.control_relative.as_posix(),
        "manifest_path": selection.manifest_path.relative_to(
            selection.root
        ).as_posix(),
        "manifest_sha256": selection.manifest_sha256,
        "project_prefix": selection.project_prefix,
    }


def _delta_allowed(previous, paths):
    return (
        previous is not None
        and paths is not None
        and not any(
            issue["code"].startswith("duplicate_")
            for issue in previous.ingestion_issues
        )
    )


def capture_request(selection, domains):
    return {
        "operation": "capture",
        "binding": _binding(selection),
        "domains": None
        if domains is None
        else {family: sorted(values) for family, values in domains.items()},
    }


def projection_capture_request(
    selection, *, previous=None, paths=None, domains=None
):
    if previous is not None and domains is None:
        domains = previous.status_domains
    if (
        previous is not None
        and previous.status_domains != domains
        and (previous.atoms or previous.errors)
    ):
        raise ValueError(
            "Incremental capture requires the same admitted Status domains"
        )
    request = capture_request(selection, domains)
    if _delta_allowed(previous, paths):
        request.update(
            operation="capture_delta",
            paths=sorted(map(str, paths)),
            prior=delta_prior(
                previous, selection.root, selection.manifest_path, paths
            ),
        )
    return request
