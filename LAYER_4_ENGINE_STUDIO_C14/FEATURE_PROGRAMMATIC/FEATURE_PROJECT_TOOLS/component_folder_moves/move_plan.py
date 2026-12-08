"""Preview a patch for numbered Component folder moves on an exact Git revision."""

from pathlib import Path, PurePosixPath
import re
import subprocess
from tempfile import TemporaryDirectory

from .path_edits import _renames, rewrite
from .python_anchors import adjust_anchors


_FOLDER = re.compile(r"LAYER_([0-9]+)_([A-Z0-9_]+)_(C[0-9]+)")


def _move(value):
    before, delimiter, after = value.partition("=")
    source, destination = map(PurePosixPath, (before, after))
    source_name, destination_name = map(
        _FOLDER.fullmatch, (source.name, destination.name)
    )
    if (
        not delimiter
        or source.is_absolute()
        or destination.is_absolute()
        or source.as_posix() != before
        or destination.as_posix() != after
        or any(
            part in {"..", "."} for part in (*source.parts, *destination.parts)
        )
        or source.is_relative_to(destination)
        or destination.is_relative_to(source)
        or not source_name
        or not destination_name
        or source_name[3] != destination_name[3]
        or source_name[3] == "C00"
    ):
        raise ValueError(
            "Expected a numbered Component move that preserves its ID"
        )
    return source, destination


def _git(root, *args, statuses=(0,)):
    result = subprocess.run(
        ("git", "-C", str(root), *map(str, args)),
        capture_output=True,
        check=False,
    )
    if result.returncode not in statuses:
        raise ValueError(result.stderr.decode(errors="replace").strip())
    return result.stdout


def _paths(output):
    return [
        PurePosixPath(item.decode()) for item in output.split(b"\0") if item
    ]


def _destination(path, directory_moves):
    for source, destination in directory_moves:
        if path.is_relative_to(source):
            prefix = source.name + "__"
            updated = (
                destination.name + part[len(source.name) :]
                if part.startswith(prefix)
                else part
                for part in path.relative_to(source).parts
            )
            return destination.joinpath(*updated)
    return path


def _file_moves(stage, tracked, moves):
    destinations = {}
    occupied = set()
    for path in tracked:
        destination = _destination(path, moves)
        if destination == path:
            continue
        if (stage / destination).exists() or destination in occupied:
            raise ValueError(
                f"Move destination is already occupied: {destination}"
            )
        if (
            stage / destination.parent
        ).resolve() != stage / destination.parent:
            raise ValueError(f"Move destination uses a symlink: {destination}")
        destinations[path] = destination
        occupied.add(destination)
    if not all(
        any(path.is_relative_to(source) for path in tracked)
        for source, _ in moves
    ):
        raise ValueError("A requested Component has no tracked source files")
    return destinations


def _preview(stage, moves):
    tracked = _paths(_git(stage, "ls-files", "-z"))
    if len({source for source, _ in moves}) != len(moves):
        raise ValueError("Repeated Component move source")
    moves = tuple(sorted(moves, key=lambda pair: -len(pair[0].parts)))
    names = _renames(moves)
    if any(
        (stage / source).resolve() != stage / source or (stage / dest).exists()
        for source, dest in moves
    ):
        raise ValueError(
            "Move needs a regular source and an empty destination"
        )
    destinations = _file_moves(stage, tracked, moves)
    flags = tuple(argument for name in names for argument in ("-e", name))
    matches = _paths(
        _git(stage, "grep", "-z", "-I", "-l", "-F", *flags, statuses=(0, 1))
    )
    moved_directories = {
        parent: target
        for path in destinations
        for parent in path.parents
        if (target := _destination(parent, moves)) != parent
    }
    edits, retained = rewrite(
        stage, matches, names, destinations | moved_directories
    )
    anchor_edits, anchor_review = adjust_anchors(
        stage, destinations, moved_directories
    )
    for source, destination in destinations.items():
        (stage / destination).parent.mkdir(parents=True, exist_ok=True)
        (stage / source).rename(stage / destination)
    _git(stage, "add", "-A")
    _git(stage, "diff", "--cached", "--check")
    return {
        "moved_files": len(destinations),
        "edited_paths": sorted(
            _destination(path, moves).as_posix()
            for path in set(edits) | anchor_edits
        ),
        "review_paths": sorted(set(retained) | anchor_review),
    }, _git(stage, "diff", "--cached", "--binary", "--no-renames")


def preview(root, revision, moves):
    commit = (
        _git(
            root,
            "rev-parse",
            "--verify",
            "--end-of-options",
            f"{revision}^{{commit}}",
        )
        .decode()
        .strip()
    )
    with TemporaryDirectory(prefix="anechoic-component-move-") as directory:
        stage = Path(directory).resolve()
        _git(
            root,
            "clone",
            "--shared",
            "--no-checkout",
            "--quiet",
            str(root),
            str(stage),
        )
        _git(stage, "checkout", "--detach", "--quiet", commit)
        result, patch = _preview(stage, moves)
    return {"base": commit, **result}, patch
