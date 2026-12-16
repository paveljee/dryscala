"""Local developer entry point, with or without mise. Standard library only."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile

from toolchain import CLI, JVM, SCALA

ROOT = Path(__file__).resolve().parents[1]
JAR = ROOT / "lib/dryscala.jar"
SOURCE = ROOT / "src/main/scala/dryscala"
GENERATED = SOURCE / "ReleaseVersion.scala"
SEMVER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
OFFLINE = False
DEP = ["--dep", f"org.scala-lang:scala3-compiler_3:{SCALA}", "--suppress-outdated-dependency-warning"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def version():
    value = (ROOT / "VERSION").read_text()
    require(value.endswith("\n") and SEMVER.fullmatch(value[:-1]), "Expected a stable X.Y.Z version on one line")
    return value[:-1]


def source(v):
    return ('package dryscala\n\n/** Generated from VERSION. */\nobject ReleaseVersion {\n'
            f'  final val value = "{v}"\n}}\n')


def increments(v):
    require(SEMVER.fullmatch(v), "Expected a stable release tag vX.Y.Z")
    x, y, z = map(int, v.split("."))
    return {"major": f"{x+1}.0.0", "minor": f"{x}.{y+1}.0", "patch": f"{x}.{y}.{z+1}"}


def metadata(previous=None):
    v = version()
    require(GENERATED.read_text() == source(v), "Generated Scala version differs. Use ./dev bump.")
    log = (ROOT / "CHANGELOG.md").read_text()
    headings = re.findall(r"^## \[([^\]]+)\]$", log, re.M)
    require(headings and headings[0] == v, "Newest changelog entry must match VERSION")
    for new, old in zip(headings, headings[1:]):
        require(new in increments(old).values(), f"Invalid changelog increment {old} -> {new}")
    require(log.split(f"## [{v}]", 1)[1].split("\n## ", 1)[0].strip()
            and "WRITE RELEASE NOTES" not in log, "Complete the changelog entry")
    if previous is not None:
        require(previous.startswith("v") and v in increments(previous[1:]).values(),
                "Expected one patch, minor or major increment from the preceding tag")
        require(len(headings) > 1 and headings[1] == previous[1:], "Changelog does not follow previous tag")
    require(f'scala-cli = "{CLI}"' in (ROOT / "mise.toml").read_text(), "mise pin differs from toolchain")
    require(f"--scala {SCALA} --jvm {JVM}" in (ROOT / "bin/dryscala").read_text(), "Wrapper compiler pin drift")
    return v


def bump(level):
    old = metadata()
    new = increments(old)[level]
    log = ROOT / "CHANGELOG.md"
    entries = log.read_text()
    anchor = f"## [{old}]"
    log.write_text(entries.replace(anchor, f"## [{new}]\n\nWRITE RELEASE NOTES\n\n{anchor}", 1))
    (ROOT / "VERSION").write_text(new + "\n")
    GENERATED.write_text(source(new))
    print(f"{old} -> {new}. Complete CHANGELOG.md and run ./dev ci --native.")


def configure(offline):
    global OFFLINE
    OFFLINE = offline
    home = Path(os.environ.get("DRYSCALA_HOME", ROOT / ".dryscala-local")).expanduser().resolve()
    os.environ["DRYSCALA_HOME"] = str(home)
    for key, folder in [("CACHE", "cache"), ("ARCHIVE_CACHE", "archives"), ("JVM_CACHE", "jvm")]:
        os.environ["COURSIER_" + key] = str(home / "coursier" / folder)
    if offline:
        os.environ.update(DRYSCALA_OFFLINE="1", MISE_OFFLINE="true", MISE_AUTO_INSTALL="false",
                          MISE_DISABLE_UPDATE_WARNING="true", COURSIER_TTL="Inf")
        os.environ["PATH"] = str(home / "bin") + os.pathsep + os.environ["PATH"]
    require(shutil.which("scala-cli"), f"Use mise exec -- ./dev or put Scala CLI {CLI} on PATH.")
    current = subprocess.check_output(["scala-cli", "--power", "version", *(["--offline"] if offline else []), "--cli-version"], text=True).strip()
    require(current == CLI, f"Expected Scala CLI {CLI}, found {current}. Use mise exec -- ./dev.")


def scala(command, *args):
    return ["scala-cli", "--power", command, "--server=false", "--scala", SCALA, "--jvm", JVM,
            *(["--offline", "--suppress-experimental-warning"] if OFFLINE else []), *args]


def execute(args, cwd=ROOT, *, expect=0, contains=None):
    result = subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode != expect or (contains and contains not in result.stdout):
        print(result.stdout, file=sys.stderr)
        raise ValueError(f"exit {result.returncode}, expected {expect} and {contains!r} from {' '.join(map(str,args))}")
    return result.stdout


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical_jar(src, dst, v):
    manifest = ("Manifest-Version: 1.0\r\nImplementation-Title: DryScala\r\n"
                f"Implementation-Version: {v}\r\n\r\n").encode("ascii")
    with zipfile.ZipFile(src) as raw, zipfile.ZipFile(dst, "w") as jar:
        entries = {"META-INF/MANIFEST.MF": manifest, "META-INF/LICENSE": (ROOT/"LICENSE").read_bytes(),
                   "META-INF/NOTICE": (ROOT/"NOTICE").read_bytes()}
        entries.update({n: raw.read(n) for n in sorted(raw.namelist()) if n.startswith("dryscala/") or n == "plugin.properties"})
        require("dryscala/DryScala.class" in entries and "plugin.properties" in entries, "Incomplete plugin JAR")
        for name, data in entries.items():
            # Stored entries avoid platform-specific compression and timestamps.
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            jar.writestr(info, data)


def build(compare=False):
    v = metadata()
    JAR.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=JAR.parent) as t:
        tmp = Path(t)
        for path in ("scala", "resources"):
            shutil.copytree(ROOT/"src/main"/path, tmp/path, ignore=shutil.ignore_patterns(".*"))
        execute(scala("package", "scala", "--library", "--resource-dir", "resources",
                      *DEP, "-o", "raw.jar"), tmp)
        canonical_jar(tmp/"raw.jar", tmp/JAR.name, v)
        data = (tmp/JAR.name).read_bytes()
        if compare:
            require(data == JAR.read_bytes(), "Clean builds produced different JARs")
            print("PASS identical clean rebuild", flush=True)
            return
        os.replace(tmp/JAR.name, JAR)
        JAR.with_suffix(".jar.sha256").write_text(f"{sha(data)}  {JAR.name}\n")
    (JAR.parent/"VERSION").write_text(v + "\n")
    print(f"Built DryScala {v}  {sha(data)}", flush=True)


def suite(native):
    from check import test
    test(sys.modules[__name__], native)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--offline", action="store_true", help="Use local tools and cached Scala dependencies")
    sub = p.add_subparsers(dest="cmd", required=True)
    for mode in ("build", "dist", "version"):
        sub.add_parser(mode)
    for mode in ("test", "ci"):
        sub.add_parser(mode).add_argument("--native", action="store_true")
    sub.add_parser("version-check").add_argument("previous", nargs="?")
    sub.add_parser("bump").add_argument("level", choices=("patch", "minor", "major"))
    sub.add_parser("freeze").add_argument("--with-mise", action="store_true")
    sub.add_parser("update").add_argument("archive", type=Path)
    args = p.parse_args()
    if args.cmd == "version":
        print(version())
    elif args.cmd == "version-check":
        print(metadata(args.previous))
    elif args.cmd == "bump":
        bump(args.level)
    elif args.cmd == "update":
        from distribution import update
        update(args.archive.resolve())
    else:
        configure(args.offline or os.environ.get("DRYSCALA_OFFLINE") == "1")
        if args.cmd == "freeze":
            cmd = [sys.executable, "tools/offline.py"]
            subprocess.run(cmd + (["--with-mise"] if args.with_mise else []), check=True)
            return
        build()
        if args.cmd in ("ci", "test"):
            if args.cmd == "ci":
                build(compare=True)
            suite(args.native)
        if args.cmd in ("dist", "ci"):
            from distribution import package
            package()
            if args.cmd == "ci":
                subprocess.run([sys.executable, "tools/test_distribution.py"], check=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError, tarfile.TarError, zipfile.BadZipFile) as exc:
        sys.exit(f"DryScala: {exc}")
