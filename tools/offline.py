#!/usr/bin/env python3
"""Create a private, relocatable snapshot of the developer toolchain."""
import argparse
import hashlib
import os
import platform
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

from toolchain import CLI, MISE

ROOT = Path(__file__).resolve().parents[1]
HOME = Path(os.environ.get("DRYSCALA_HOME", ROOT / ".dryscala-local")).expanduser().resolve()
BIN = HOME / "bin"
MISE_ENV = {
    "MISE_OFFLINE": "true",
    "MISE_AUTO_INSTALL": "false",
    "MISE_EXEC_AUTO_INSTALL": "false",
    "MISE_TASK_RUN_AUTO_INSTALL": "false",
    "MISE_DISABLE_UPDATE_WARNING": "true",
    "MISE_SELF_UPDATE_AUTO": "false",
}


def check_binary(path, name):
    if not path.is_file() or not os.access(path, os.X_OK):
        raise SystemExit(f"Missing executable: {path}")
    with path.open("rb") as f:
        if f.read(4) not in (b"\x7fELF", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf"):
            raise SystemExit(f"{name} must be a standalone Linux or macOS binary")
    if name == "mise":
        args, expected = ["--no-config", "version"], MISE
    else:
        args, expected = ["--power", "version", "--offline", "--cli-version"], CLI
    output = subprocess.check_output([str(path), *args], text=True, env={**os.environ, **MISE_ENV})
    if output.split()[:1] != [expected]:
        raise SystemExit(f"Expected {name} {expected} at {path}")


def add_cache(tar, directory):
    """Keep Coursier file dates and valid JDK relative symlinks."""
    base = directory.resolve()

    def select(item):
        if item.name.endswith((".lock", ".part", ".tmp")):
            return None
        if item.issym():
            relative = Path(item.name).relative_to(Path(".dryscala-local/coursier") / directory.name)
            target = base / relative.parent / item.linkname
            if os.path.isabs(item.linkname) or not target.resolve().is_relative_to(base):
                raise ValueError(f"Unsafe cache link: {item.name}")
        elif not (item.isfile() or item.isdir() or item.islnk()):
            raise ValueError(f"Non-portable cache entry: {item.name}")
        item.uid = item.gid = 0
        item.uname = item.gname = ""
        return item

    tar.add(base, f".dryscala-local/coursier/{directory.name}", filter=select)


def freeze(with_mise):
    cache = HOME / "coursier"
    if not (cache / "cache").is_dir() or not any((cache / "cache").rglob("*.jar")):
        raise SystemExit("No local Coursier cache. Run ./dev ci first.")
    tools = {}
    for name in (["scala-cli", "mise"] if with_mise else ["scala-cli"]):
        location = shutil.which(name)
        if not location:
            raise SystemExit(f"Put {name} on PATH before freezing")
        tools[name] = Path(location).resolve()
        check_binary(tools[name], name)

    output = ROOT / ".dryscala-archives"
    output.mkdir(mode=0o700, exist_ok=True)
    version = (ROOT / "VERSION").read_text().strip()
    label = f"dryscala-{version}-{platform.system().lower()}-{platform.machine()}"
    filename = label + ("-mise" if with_mise else "") + "-offline.tgz"
    path = output / filename
    sidecar = output / (filename + ".sha256")
    if path.exists() or sidecar.exists():
        raise SystemExit(f"Move the previous archive and checksum before freezing again: {path}")
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        archive = Path(tmp) / filename
        with tarfile.open(archive, "w:gz", compresslevel=1) as tar:
            for name, binary in tools.items():
                tar.add(binary, f".dryscala-local/bin/{name}")
            for name in ("cache", "archives", "jvm"):
                directory = cache / name
                if directory.is_dir():
                    add_cache(tar, directory)
        digest = hashlib.sha256()
        with archive.open("rb") as src:
            for chunk in iter(lambda: src.read(1024 * 1024), b""):
                digest.update(chunk)
        archive.chmod(0o600)
        os.link(archive, path)
        sidecar.write_text(f"{digest.hexdigest()}  {filename}\n")
    print(f"Private toolchain snapshot: {path}\nSHA-256: {digest.hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-mise", action="store_true", help=f"Include mise {MISE}")
    try:
        freeze(parser.parse_args().with_mise)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Snapshot failed: {error}\n")
