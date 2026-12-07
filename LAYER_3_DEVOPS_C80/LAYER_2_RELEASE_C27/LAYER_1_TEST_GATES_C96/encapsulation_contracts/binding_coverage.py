"""Report which Python Spec Bindings have encapsulation evidence."""

from collections import Counter
from pathlib import Path


def binding_inventory(paths, resolve):
    owners = {(path.as_posix(), "module") for path in paths}
    owners.update(
        (folder.as_posix(), "package")
        for path in paths
        for folder in path.parents
    )
    nodes = [
        [name, kind, "", name, None, None] for name, kind in sorted(owners)
    ]
    return resolve(
        {"operation": "traces", "nodes": nodes, "include_capture": True}
    )["bindings"]


def _source_bindings(path, by_owner):
    source = Path(path)
    return [
        entry
        for owner in (source, *source.parents)
        for entry in by_owner.get(owner.as_posix(), ())
    ]


def _status(findings):
    if any(row[3] == "violation" for row in findings):
        return "violation"
    return "unverified" if findings else "verified"


def coverage_rows(bindings, checks):
    by_owner = {}
    for sidecar, item in bindings.items():
        by_owner.setdefault(item["owner"], []).append(
            {
                "owner": item["owner"],
                "sidecar": sidecar,
                "pins": item["pins"],
                "status": item["status"],
            }
        )
    results = []
    for contract, findings in checks:
        sources = {
            path: _source_bindings(path, by_owner) for path in contract.sources
        }
        code_status = _status(findings)
        bound = all(
            any(item["status"] == "valid" for item in entries)
            for entries in sources.values()
        )
        valid = all(
            item["status"] != "invalid"
            for entries in sources.values()
            for item in entries
        )
        results.append(
            {
                "name": contract.name,
                "sources": sources,
                "code_status": code_status,
                "status": (
                    "unverified"
                    if code_status == "verified" and not (bound and valid)
                    else code_status
                ),
                "findings": findings,
            }
        )
    return results


def coverage_summary(bindings, rows):
    all_owners = {
        item["owner"]
        for item in bindings.values()
        if item["status"] == "valid"
    }
    checked_owners = {
        item["owner"]
        for row in rows
        for entries in row["sources"].values()
        for item in entries
        if item["status"] == "valid"
    }
    statuses = Counter(row["status"] for row in rows)
    return {
        "bound_python_owners": len(all_owners),
        "owners_with_declared_checks": len(checked_owners),
        "owners_without_declared_checks": len(all_owners - checked_owners),
        "verified": statuses["verified"],
        "violations": statuses["violation"],
        "unverified": statuses["unverified"],
    }


def binding_rows(bindings, rows):
    checks = {}
    for row in rows:
        for entries in row["sources"].values():
            for entry in entries:
                checks.setdefault(entry["sidecar"], set()).add(row["name"])
    return [
        {
            "sidecar": sidecar,
            "owner": item["owner"],
            "pins": item["pins"],
            "binding_status": item["status"],
            "declared_checks": sorted(checks.get(sidecar, ())),
        }
        for sidecar, item in sorted(bindings.items())
    ]
