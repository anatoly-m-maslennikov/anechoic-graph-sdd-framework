"""Inventory the files in a selected carrier's companion directory."""

from pathlib import Path
import os


def enclosing_carrier(reader, child_path, owner_id):
    prefixes = (owner_id + "-", owner_id + "@")
    for folder in child_path.parents:
        if folder == reader.root:
            break
        if not folder.name.startswith(prefixes):
            continue
        try:
            parent = reader.read(folder.with_name(folder.name + ".md"))
        except FileNotFoundError:
            continue
        if parent.header.get("atom_id") == owner_id:
            return parent
    return None


def companion_files(directory, atom_filename):
    if directory.is_symlink():
        raise ValueError(
            f"Companion directory cannot be a symlink: {directory}"
        )
    if not directory.exists():
        return []
    result = []
    scan = [directory]
    while scan:
        with os.scandir(scan.pop()) as entries:
            for entry in entries:
                if entry.is_dir(follow_symlinks=False):
                    scan.append(entry.path)
                elif entry.is_file(follow_symlinks=False):
                    result.append(
                        (
                            Path(entry.path),
                            bool(atom_filename.fullmatch(entry.name)),
                        )
                    )
                else:
                    raise ValueError(
                        f"Unsupported companion entry: {entry.path}"
                    )
    return sorted(result, key=lambda item: (len(item[0].parts), item[0]))
