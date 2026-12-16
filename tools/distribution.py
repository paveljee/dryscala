"""Portable archives and a source-only, reviewable Git update path."""
import gzip
import io
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import tarfile
import tempfile

from dev import ROOT, JAR, metadata, version, increments, sha, require, source

BINARIES = {"lib/VERSION", "lib/dryscala.jar", "lib/dryscala.jar.sha256"}
EXECUTABLES = {"dev", "bin/dryscala", "tools/offline-mise", "tools/github.sh"}
ROOT_FILES = {"dev", "VERSION", "LICENSE", "NOTICE", "CHANGELOG.md", "README.md", "mise.toml",
              "CONTRIBUTING.md", "SECURITY.md", ".gitignore", ".gitattributes"}
FOLDERS = {"tools", "tests", "src", "bin", "docs", "examples", ".github"}
SUFFIXES = {".py", ".sh", ".yaml", ".yml", ".properties", ".scala", ".md", ".toml"}


def managed(name):
    parts = PurePosixPath(name).parts
    if not parts or name != "/".join(parts) or ".." in parts or ".git" in parts:
        return False
    if not re.fullmatch(r"[A-Za-z0-9_.\-/]+", name):
        return False
    if name in ROOT_FILES or name in EXECUTABLES or name == ".github/CODEOWNERS":
        return True
    return (parts[0] in FOLDERS and not any(p.startswith(".") for p in parts[1:])
            and PurePosixPath(name).suffix in SUFFIXES)


def files():
    keys = set(ROOT_FILES)
    for folder in FOLDERS:
        for path in (ROOT / folder).rglob("*"):
            name = path.relative_to(ROOT).as_posix()
            if managed(name) and path.is_file():
                keys.add(name)
    return keys


def payload(keys):
    data = {}
    for name in sorted(keys):
        p = ROOT / name
        require(not p.is_symlink() and p.resolve().is_relative_to(ROOT), f"Unsafe release path {p}")
        data[name] = p.read_bytes()
    return data


def dropin():
    return payload({"VERSION", "LICENSE", "NOTICE", "bin/dryscala", "bin/mise-task.toml",
                    "docs/usage.md", *BINARIES})


def checksums(data):
    return "".join(f"{sha(data[name])}  {name}\n" for name in sorted(data)).encode()


def archive(prefix, contents):
    output = io.BytesIO()
    with gzip.GzipFile(filename="", fileobj=output, mode="wb", mtime=0, compresslevel=9) as gz:
        with tarfile.open(fileobj=gz, mode="w", format=tarfile.PAX_FORMAT) as tar:
            for name, data in sorted({**contents, "MANIFEST.sha256": checksums(contents)}.items()):
                entry = tarfile.TarInfo(f"{prefix}/{name}")
                entry.size = len(data)
                entry.mode = 0o755 if name in EXECUTABLES else 0o644
                entry.mtime = 0
                tar.addfile(entry, io.BytesIO(data))
    return output.getvalue()


def package():
    v = metadata()
    base = "dryscala-" + v
    data = {
        base + ".jar": JAR.read_bytes(),
        base + ".tgz": archive("dryscala", payload(files() | BINARIES)),
        base + "-dropin.tgz": archive("dryscala-dropin", dropin())
    }
    directory = ROOT / "dist"
    directory.mkdir(exist_ok=True)
    data["SHA256SUMS"] = checksums(data)
    with tempfile.TemporaryDirectory(dir=directory) as tmp:
        for name, content in data.items():
            part = Path(tmp) / name
            part.write_bytes(content)
            os.replace(part, directory / name)
    print(data["SHA256SUMS"].decode(), end="")


def read_source(archive_path):
    data = {}
    total = 0
    with tarfile.open(archive_path, mode="r|gz") as tar:
        for entry in tar:
            prefix, _, name = entry.name.partition("/")
            total += entry.size
            if (prefix != "dryscala" or name in data or not entry.isfile() or entry.size < 0 or
                    total > 64 * 1024 * 1024 or len(data) >= 2000 or
                    not (managed(name) or name == "MANIFEST.sha256" or name in BINARIES)):
                raise ValueError(f"Unexpected update member {entry.name!r}")
            data[name] = tar.extractfile(entry).read()
    require(data.pop("MANIFEST.sha256", None) == checksums(data), "Update manifest mismatch")
    require(ROOT_FILES <= data.keys() and EXECUTABLES <= data.keys(), "Incomplete source package")
    for name in BINARIES:
        data.pop(name, None)
    return data


def update(archive_path):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    require(Path(git("rev-parse", "--show-toplevel")).resolve() == ROOT, "Use the DryScala repository root")
    require(not git("status", "--porcelain"), "Commit or stash local changes first")
    data = read_source(archive_path)
    old = version()
    new = data["VERSION"].decode().strip()
    require(new in increments(old).values(), f"Expected one release step from {old}")
    require(data.get("src/main/scala/dryscala/ReleaseVersion.scala") == source(new).encode(),
            "Generated Scala version mismatch")
    tracked = set(git("ls-files", "-z").split("\0"))
    removed = {name for name in tracked if managed(name)} - data.keys()
    for name in set(data) | removed:
        dest = ROOT / name
        require(dest.resolve() == dest and not dest.is_symlink(), f"Symlink in {name}")
        require(not dest.exists() or (name in tracked and dest.is_file()), f"Untracked conflict at {name}")
    # No package code is executed. All replaced files remain in the previous commit.
    git("switch", "-c", f"release/v{new}")
    for name, content in data.items():
        dest = ROOT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)
        dest.chmod(0o755 if name in EXECUTABLES else 0o644)
    for name in removed:
        (ROOT / name).unlink()
    print(f"Prepared release/v{new}. Review git status and git diff before committing.")
