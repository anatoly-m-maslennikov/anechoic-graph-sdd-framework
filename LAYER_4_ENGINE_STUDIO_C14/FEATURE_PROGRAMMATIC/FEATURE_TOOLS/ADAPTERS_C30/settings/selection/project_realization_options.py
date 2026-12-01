"""Read Realization Graph options from the admitted Project Manifest."""

import keyword
from pathlib import Path

type RealizationOptions = tuple[
    tuple[str, ...] | None, tuple[str, ...], dict[str, tuple[str, ...]]
]


def realization_options(root, workbench: dict):
    config = workbench.get("import_graph", {})
    if config is False:
        return None
    if not isinstance(config, dict):
        raise ValueError(
            "runtime.iwe_console.import_graph must be a mapping or false"
        )
    result = []
    for name, default in (("python_roots", None), ("include", [])):
        values = config.get(name, default)
        if name == "python_roots" and name not in config:
            result.append(None)
            continue
        if not isinstance(values, list) or any(
            not isinstance(value, str) or not value for value in values
        ):
            raise ValueError(
                f"import_graph.{name} must be a list of Project-relative paths"
            )
        for value in values:
            path = Path(value)
            if (
                path.is_absolute()
                or ".." in path.parts
                or not (root / path).resolve().is_relative_to(root.resolve())
            ):
                raise ValueError(
                    f"import_graph.{name} paths must be inside the Project"
                )
            if name == "include" and (
                path == Path(".") or (root / path).is_dir()
            ):
                raise ValueError(
                    "import_graph.include paths must name source files"
                )
        result.append(tuple(values))
    validated = _image_import_options(root, config)
    return result[0], result[1], validated


def _image_import_options(root, config):
    image_imports = config.get("python_image_imports", {})
    if not isinstance(image_imports, dict):
        raise ValueError("import_graph.python_image_imports must be a mapping")
    validated = {}
    for value, modules in image_imports.items():
        if not isinstance(value, str) or not value:
            raise ValueError(
                "import_graph.python_image_imports keys must name Python "
                "source files"
            )
        path = Path(value)
        if (
            path.is_absolute()
            or ".." in path.parts
            or not (root / path).resolve().is_relative_to(root.resolve())
        ):
            raise ValueError(
                "import_graph.python_image_imports paths must be inside the "
                "Project"
            )
        if (
            path.as_posix() != value
            or path.suffix != ".py"
            or (root / path).is_dir()
        ):
            raise ValueError(
                "import_graph.python_image_imports keys must name Python "
                "source files"
            )
        if not _valid_modules(modules):
            raise ValueError(
                "import_graph.python_image_imports values must be lists of "
                "dotted Python module names"
            )
        validated[value] = tuple(modules)
    return validated


def _valid_modules(modules):
    return isinstance(modules, list) and all(
        isinstance(module, str)
        and bool(module)
        and all(
            part.isidentifier() and not keyword.iskeyword(part)
            for part in module.split(".")
        )
        for module in modules
    )
