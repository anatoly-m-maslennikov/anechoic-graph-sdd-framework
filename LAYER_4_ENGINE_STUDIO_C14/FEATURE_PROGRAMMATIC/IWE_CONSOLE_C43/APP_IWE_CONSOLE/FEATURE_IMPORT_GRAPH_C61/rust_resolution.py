"""Resolve witnessed Rust module paths and direct Cargo dependencies."""

from .dependency_manifests import cargo_manifest, relative


def _parts(value, separator):
    return tuple(
        name.strip().removeprefix("r#")
        for name in value.split(separator)
        if name.strip()
    )


def _module_matches(folder, name, sources):
    if not name or name in {".", ".."} or "/" in name:
        return set()
    choices = (folder / f"{name}.rs", folder / name / "mod.rs")
    return {
        path.as_posix()
        for path in choices
        if (source := sources.get(path.as_posix())) is not None
        and source.language == "rust"
    }


def _targets(folder, manifest):
    lib = manifest.get("lib")
    library = lib.get("path") if isinstance(lib, dict) else None
    choices = {folder / "src/lib.rs", folder / "src/main.rs"}
    if isinstance(library, str) and (path := relative(folder, library)):
        choices.discard(folder / "src/lib.rs")
        choices.add(path)
    for key in ("bin", "example", "test", "bench"):
        entries = manifest.get(key)
        if not isinstance(entries, list):
            continue
        for entry in entries:
            name = entry.get("path") if isinstance(entry, dict) else None
            if isinstance(name, str) and (path := relative(folder, name)):
                choices.add(path)
    return choices


def _is_entry(file, folder):
    if folder is None or not file.is_relative_to(folder):
        return False
    pieces = file.relative_to(folder).parts
    return (len(pieces) == 3 and pieces[:2] == ("src", "bin")) or (
        len(pieces) == 2 and pieces[0] in {"examples", "benches", "tests"}
    )


def _module_dir(file, folder, targets):
    if (
        file.name in {"lib.rs", "main.rs", "mod.rs"}
        or file in targets
        or _is_entry(file, folder)
    ):
        return file.parent
    return file.with_suffix("")


def _module_prefix(base, parts, sources):
    """Resolve the module prefix when the path ends in a symbol."""
    for count in range(len(parts), 0, -1):
        found = _module_matches(
            base.joinpath(*parts[: count - 1]), parts[count - 1], sources
        )
        if found:
            return found
    return set()


def _declared_crate(name, manifest):
    if name in {"std", "core", "alloc", "proc_macro"}:
        return {}, name
    for section in ("dependencies", "dev-dependencies"):
        dependencies = manifest.get(section)
        if not isinstance(dependencies, dict):
            continue
        for alias, value in dependencies.items():
            if alias.replace("-", "_") == name:
                declared = (
                    {"version": value} if isinstance(value, str) else value
                )
                if isinstance(declared, dict):
                    return declared, declared.get("package", alias)
    return None, None


def _crate_dependency(name, root, folder, manifest, sources):
    declared, package = _declared_crate(name, manifest)
    if declared is None or not isinstance(package, str):
        return set(), None
    path = declared.get("path")
    if isinstance(path, str) and folder is not None:
        base = relative(folder, path)
        if base is not None:
            _, config = cargo_manifest(root, base / "src.rs")
            lib = config.get("lib")
            filename = (
                lib.get("path", "src/lib.rs")
                if isinstance(lib, dict)
                else "src/lib.rs"
            )
            if (
                isinstance(filename, str)
                and (target := relative(base, filename))
                and target.as_posix() in sources
                and sources[target.as_posix()].language == "rust"
            ):
                return {target.as_posix()}, None
        return set(), None
    if name in {"std", "core", "alloc", "proc_macro"} or any(
        key in declared for key in ("version", "git")
    ):
        return set(), package
    return set(), None


def resolve_rust(root, file, written, kind, sources):
    mode, _, scope = kind.partition(":")
    folder, manifest = cargo_manifest(root, file)
    targets = _targets(folder, manifest) if folder is not None else set()
    current = _module_dir(file, folder, targets)
    inline = _parts(scope, "/")
    current = current.joinpath(*inline)
    if mode == "rust_mod":
        return _module_matches(
            current, written.removeprefix("r#"), sources
        ), None
    if mode == "rust_path":
        path = relative(current if inline else file.parent, written)
        found = (
            {path.as_posix()} if path and path.as_posix() in sources else set()
        )
        return found, None
    parts = _parts(written, "::")
    if not parts or any(
        part in {".", ".."} or "/" in part or "\\" in part for part in parts
    ):
        return set(), None
    first, *remaining = parts
    if first == "crate":
        bases = (
            {file.parent}
            if file.name in {"lib.rs", "main.rs"}
            or file in targets
            or _is_entry(file, folder)
            else {
                item.parent for item in targets if item.as_posix() in sources
            }
        )
        found = set().union(
            *(_module_prefix(base, remaining, sources) for base in bases)
        )
        return found, None
    if first in {"self", "super"}:
        base = current
        if first == "super":
            base = base.parent
            while remaining and remaining[0] == "super":
                remaining.pop(0)
                base = base.parent
        return _module_prefix(base, remaining, sources), None
    paths, external = _crate_dependency(first, root, folder, manifest, sources)
    if mode == "rust_use" and any(
        site.name == f"rust_mod:{scope}"
        and site.module.removeprefix("r#") == first
        for site in sources[file.as_posix()].imports
    ):
        local = _module_prefix(current, parts, sources)
        if local:
            return (set(), None) if paths or external else (local, None)
    return paths, external
