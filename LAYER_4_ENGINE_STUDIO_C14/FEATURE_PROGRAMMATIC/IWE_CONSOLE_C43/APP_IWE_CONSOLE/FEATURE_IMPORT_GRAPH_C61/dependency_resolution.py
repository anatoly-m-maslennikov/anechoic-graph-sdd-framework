"""Resolve native dependency facts against the captured Project inventory."""

from collections import defaultdict
from pathlib import PurePosixPath

from .dependency_manifests import go_manifest, relative
from .rust_resolution import resolve_rust

_FILE_KINDS = {"shell_file", "php_file", "cpp_file"}
_GO_STANDARD = {"bytes", "context", "fmt", "io", "os", "strings", "time"}
_CPP_STANDARD = {
    "<array>",
    "<cstddef>",
    "<cstdint>",
    "<iostream>",
    "<memory>",
    "<string>",
    "<vector>",
    "<utility>",
}


def _mode(site):
    return (site.name or "").partition(":")[0]


def _members(file, written, sources, kind):
    if kind == "shell_file" and "/" not in written:
        return set()
    return {
        path.as_posix()
        for base in (file.parent, PurePosixPath("."))
        if (path := relative(base, written)) is not None
        and path.as_posix() in sources
    }


def _provide_groups(sources):
    groups = defaultdict(set)
    for path, source in sources.items():
        if source.language not in {"java", "csharp", "php", "cpp"}:
            continue
        kind = f"{source.language}_provides"
        for site in source.imports:
            if site.name == kind:
                groups[kind, site.module].add(path)
    return groups


def _go(root, file, written):
    folder, module, dependencies = go_manifest(root, file)
    if module and (written == module or written.startswith(module + "/")):
        local = written.removeprefix(module).removeprefix("/")
        return relative(folder, local) if local else folder, None
    for name in sorted(dependencies, key=lambda name: (-len(name), name)):
        if written == name or written.startswith(name + "/"):
            return None, name
    if written in _GO_STANDARD:
        return None, written
    return None, None


def _terraform(file, written):
    if written.startswith(("./", "../")):
        return relative(file.parent, written), None
    if written.startswith(("git::", "https://", "http://", "s3::", "gcs::")):
        return None, written
    parts = written.split("/")
    if len(parts) == 3 and all(
        part.isascii() and part.replace("-", "").replace("_", "").isalnum()
        for part in parts
    ):
        return None, written
    return None, None


class Dependencies:
    def __init__(self, root, sources):
        self.root = root
        self.sources = sources
        self.provided = _provide_groups(sources)
        self.folders = defaultdict(set)
        for path, source in sources.items():
            if source.language in {"go", "hcl"}:
                self.folders[source.language].add(PurePosixPath(path).parent)

    def lookup(self, site, file, language, nodes):
        written = site.module
        mode = _mode(site)
        if mode.endswith("_provides"):
            return None
        if mode in _FILE_KINDS:
            paths = _members(file, written, self.sources, mode)
            return _files(written, paths)
        if mode.startswith("rust_"):
            paths, external = resolve_rust(
                self.root, file, written, site.name, self.sources
            )
            if not external:
                return _files(written, paths)
            return _external(written, external, language, nodes)
        if mode in {"go_import", "terraform_module"}:
            return self._package_lookup(mode, file, written, language, nodes)
        if mode in {"java_import", "csharp_using", "php_use"}:
            return self._namespace(written, language, nodes)
        if mode == "cpp_import":
            return _files(
                written, self.provided.get(("cpp_provides", written), ())
            )
        if mode == "cpp_system" and written in _CPP_STANDARD:
            return _external(written, written[1:-1], language, nodes)
        return written, None, "unresolved"

    def _package_lookup(self, mode, file, written, language, nodes):
        folder, external = (
            _go(self.root, file, written)
            if mode == "go_import"
            else _terraform(file, written)
        )
        if folder in self.folders[language]:
            return written, _package(folder, language, nodes), "internal"
        if external:
            return _external(written, external, language, nodes)
        return written, None, "unresolved"

    def _namespace(self, written, language, nodes):
        prefix = f"{language}_provides"
        if language == "java":
            path = written.removesuffix(".*")
            while path:
                if found := self.provided.get((prefix, path)):
                    return _files(written, found)
                if written.endswith(".*"):
                    folders = {
                        PurePosixPath(file).parent
                        for (kind, name), files in self.provided.items()
                        if kind == prefix and name.rpartition(".")[0] == path
                        for file in files
                    }
                    return _package_matches(written, folders, language, nodes)
                path = path.rpartition(".")[0]
        elif language == "csharp":
            path = written.removeprefix("global::")
            folders = {
                PurePosixPath(file).parent
                for file in self.provided.get((prefix, path), ())
            }
            return _package_matches(written, folders, language, nodes)
        elif language == "php":
            return _files(
                written, self.provided.get((prefix, written.lstrip("\\")), ())
            )
        return written, None, "unresolved"


def _files(written, paths):
    if len(paths) == 1:
        return written, f"module:{next(iter(paths))}", "internal"
    return written, None, "ambiguous" if paths else "unresolved"


def _package_matches(written, folders, language, nodes):
    if len(folders) == 1:
        folder = next(iter(folders))
        return written, _package(folder, language, nodes), "internal"
    return written, None, "ambiguous" if folders else "unresolved"


def _package(folder, language, nodes):
    relative_path = folder.as_posix()
    key = f"package:local:{relative_path}"
    nodes.setdefault(
        key, (key, "package", language, relative_path, None, None)
    )
    return key


def _external(written, name, language, nodes):
    key = f"package:external:{name}:{language}"
    nodes.setdefault(key, (key, "package", language, None, None, None))
    return written, key, "external"
