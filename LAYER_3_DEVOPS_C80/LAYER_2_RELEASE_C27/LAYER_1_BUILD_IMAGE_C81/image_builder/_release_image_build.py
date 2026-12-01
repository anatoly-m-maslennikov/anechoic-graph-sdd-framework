"""Build a release image from a verified input inventory."""

import hashlib
import os
from pathlib import Path
import re
import stat
import tempfile
from time import monotonic
from uuid import uuid4

from ..image_identity.image_identity__shared import DOCKERFILE, ImageIdentity
from ..release_logs import write_release_log_metadata


_IMAGE = re.compile(r"sha256:[0-9a-f]{64}\Z")

_ENSURE_BUILD_SPACE = (
    "docker",
    "buildx",
    "prune",
    "--force",
    "--min-free-space",
    "2GB",
)
_PRUNE_BUILD_CACHE = (*_ENSURE_BUILD_SPACE, "--max-used-space", "4GB")


def _build_progress(output):
    if not output:
        return {}
    result = {"cache_hits": len(re.findall(r"(?m)^#\d+ CACHED$", output))}
    if export := re.search(r"(?m)^(#\d+) exporting to image$", output):
        done = re.search(rf"(?m)^{export[1]} DONE (\d+(?:\.\d+)?)s$", output)
        if done:
            result["export_seconds"] = float(done[1])
    return result


def _remove_finder_metadata(path: Path) -> bool:
    if path.name == ".DS_Store":
        try:
            if stat.S_ISREG(path.lstat().st_mode):
                path.unlink(missing_ok=True)
                return True
        except FileNotFoundError:
            return True
    return False


class ImageBuild:
    def _verify_context(self, context: Path, identity: ImageIdentity):
        expected = {
            relative: (digest, mode)
            for relative, digest, mode in identity.manifest
        }
        expected_directories = {
            parent.as_posix()
            for relative in expected
            for parent in Path(relative).parents
            if parent != Path(".")
        }
        seen, seen_directories = set(), set()

        def fail(error):
            raise error

        for current, directories, names in os.walk(
            context, topdown=False, followlinks=False, onerror=fail
        ):
            for name in directories:
                path = Path(current) / name
                relative = path.relative_to(context).as_posix()
                if path.is_symlink() or not path.is_dir():
                    raise RuntimeError("unsafe image context")
                if relative not in expected_directories:
                    path.rmdir()
                    continue
                seen_directories.add(relative)
            for name in names:
                path = Path(current) / name
                if _remove_finder_metadata(path):
                    continue
                relative = path.relative_to(context).as_posix()
                if (
                    path.is_symlink()
                    or not path.is_file()
                    or relative not in expected
                    or (
                        hashlib.sha256(path.read_bytes()).hexdigest(),
                        path.stat().st_mode & 0o777,
                    )
                    != expected[relative]
                ):
                    raise RuntimeError("image context changed")
                seen.add(relative)
        if seen != set(expected) or seen_directories != expected_directories:
            raise RuntimeError("image context changed")

    def _populate_context(self, context, identity):
        for relative, digest, mode in identity.manifest:
            data = self._source_map.get(
                Path(relative), self.source_root / relative
            ).read_bytes()
            if hashlib.sha256(data).hexdigest() != digest:
                raise RuntimeError("image inputs changed")
            destination = context / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            destination.chmod(mode)
        if self.identity(use_packaged_assets=True) != identity:
            raise RuntimeError("image inputs changed")

    def _run_build(self, context, buildx, iidfile, build_tag, label_args):
        started = monotonic()
        output = self._run(
            (
                "docker",
                "build",
                "--progress=plain",
                "--iidfile",
                str(iidfile),
                "--tag",
                build_tag,
                *label_args,
                "--platform",
                self.platform,
                "--build-arg",
                f"RUNTIME_UID={self.uid}",
                "--build-arg",
                f"RUNTIME_GID={self.gid}",
                "--file",
                str(context / DOCKERFILE),
                str(context),
            ),
            cwd=context,
            buildx=buildx,
            build_progress=True,
        )
        self.build_timings.update(
            docker_build_seconds=round(monotonic() - started, 3),
            **_build_progress(output),
        )

    def _staging_parent(self):
        parent = self.build_temp_root
        temporary = self.project_root / ".anechoic_tmp"
        if (
            parent is None
            or not parent.is_absolute()
            or parent.is_symlink()
            or temporary.is_symlink()
            or not parent.is_dir()
            or not temporary.is_dir()
            or parent.resolve() != parent
            or not parent.is_relative_to(temporary.resolve())
        ):
            raise RuntimeError("unsafe image staging")
        return parent

    def _build(self, identity: ImageIdentity) -> str:
        parent = self._staging_parent()
        with tempfile.TemporaryDirectory(
            prefix="release-image-", dir=parent
        ) as staging:
            stage = Path(staging)
            context, buildx = stage / "context", stage / "buildx"
            context.mkdir(mode=0o700)
            buildx.mkdir(mode=0o700)
            started = monotonic()
            self._populate_context(context, identity)
            labels = self._expected_labels(identity)
            label_args = tuple(
                arg
                for key, value in labels.items()
                for arg in ("--label", f"{key}={value}")
            )
            iidfile = stage / "image.id"
            build_tag = f"anechoic-runtime:build-{uuid4().hex}"
            guarded = monotonic()
            self._run(_ENSURE_BUILD_SPACE, cwd=context, buildx=buildx)
            checked = monotonic()
            self._verify_context(context, identity)
            self.build_timings.update(
                space_check_seconds=round(checked - guarded, 3),
                context_seconds=round(
                    monotonic() - checked + guarded - started, 3
                ),
            )
            if self.build_log_run is not None:
                self.build_log_name = build_tag.split(":", 1)[1] + ".log"
            try:
                self._run_build(
                    context, buildx, iidfile, build_tag, label_args
                )
            except BaseException as error:
                if self.build_log_name is not None:
                    error.add_note(
                        f"Image build log: {self.build_log_run}/{self.build_log_name}"
                    )
                raise
            if (
                iidfile.is_symlink()
                or not iidfile.is_file()
                or iidfile.stat().st_size > 1024
            ):
                raise RuntimeError("builder image identity unavailable")
            image = iidfile.read_text(encoding="ascii").strip()
            if _IMAGE.fullmatch(image) is None:
                raise RuntimeError("invalid builder image identity")
            self._inspect(image, identity)
            if self.build_log_name is not None:
                write_release_log_metadata(
                    self.project_root,
                    self.build_log_run,
                    self.build_log_name,
                    {"image_id": image, "fingerprint": identity.fingerprint},
                )
            self._verify_context(context, identity)
            if self.identity(use_packaged_assets=True) != identity:
                raise RuntimeError("image inputs changed")
            self._tag(image, "test")
            self._run(("docker", "image", "rm", build_tag))
            return image
