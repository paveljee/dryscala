"""Cold JVM, clean Scala compilations. Run --prepare once before timing offline."""
import argparse
from graphlib import TopologicalSorter
import json
import os
from pathlib import Path
import platform
import re
from statistics import median
import subprocess
import sys
import tarfile
import tempfile
from time import perf_counter_ns
import urllib.request
import zipfile

from samples import GITHUB, LIBRARIES
from dev import JAR, ROOT, sha, version as release
from toolchain import JVM, SCALA

HOME = Path(os.environ.get("DRYSCALA_HOME", ROOT / ".dryscala-local")).expanduser().resolve()
CACHE = HOME / "benchmark"
# The two Scala libraries come first. Compiler-only JARs stay off the user classpath.
COMPILER = [
    ("org.scala-lang", "scala3-library_3", SCALA, "a16e046f4a9df9e0d0e0bc54bf6298c94d7d867457f7b3b68291a88c568b92d0"),
    ("org.scala-lang", "scala-library", "2.13.16", "1ebb2b6f9e4eb4022497c19b1e1e825019c08514f962aaac197145f88ed730f1"),
    ("org.scala-lang", "scala3-compiler_3", SCALA, "e15fed89fb45248550c8227ea407c0eb496a6afb7bdf7abba4285d2fe55baf44"),
    ("org.scala-lang", "scala3-interfaces", SCALA, "f57f897043efda83576b5c18ce01df5a5a1c2033eeb26224fc2a8d1fb779f82c"),
    ("org.scala-lang", "tasty-core_3", SCALA, "0748cd71c48398888313cb3c00b8aad39bd02f94d43cbca657d52903517a1e5a"),
    ("org.scala-lang.modules", "scala-asm", "9.8.0-scala-1", "86af037580bdf9ce9c05f8b2afd734daf1a8564c38cd10ca5d08bf81508ad2e4"),
    ("org.scala-sbt", "compiler-interface", "1.10.7", "2bacc5761e03920a228e5c9d20b33d9c51d43aaf2f52e8f839ece630966eb880"),
]
MODULES = [
    ("org.typelevel", "jawn-parser_2.13", "1.0.0", "bee9868ee902c3681602e339f3263170a6c1de2d678587d48ecbe24e9681d182"),
    ("com.github.scopt", "scopt_2.13", "4.0.0", "815aa6a53612d0b2f09e52fb86c7eddf062334395eb18ac577749e6a0f768a3c"),
    ("org.typelevel", "paiges-core_2.13", "0.3.0", "bca3fd52d828bfa941ee47e8910d12ebcbb534fca8daa2f2136c728e4215e0b3"),
    ("org.scala-lang", "tasty-core_3", "3.3.7", "ee9ed10e4c0f3cfde863fe5588be5fdb276d71c7d48345a18a5940d9fbfcc5b6"),
    ("com.github.pureconfig", "pureconfig-core_3", "0.17.12", "a4bdc1aa944d1f39bf39ca5372c82cdf8face4adf470015b309eb02664b81758"),
    ("org.typelevel", "cats-kernel_2.13", "2.3.0", "a4acbf482177aefdd33529816990e4116e62f6451a6f8c7fc837ed97059879f2"),
    ("com.softwaremill.sttp.client4", "core_3", "4.0.27", "9ea83f5d250a7301eef0bb7bbc12e6b90256015c4b8d7dcabc3a5aff9837ef17"),
]
DEPENDENCIES = {
    "pureconfig-core_3": [
        ("com.typesafe", "config", "1.4.10", "be03af55c9cba835e8afaf6eb0a39ba71ed3208d54b3919fb0bc95ce0bde0002"),
    ],
    "core_3": [
        ("com.softwaremill.sttp.model", "core_3", "1.8.1", "8edd0ae764888c4afa296c638a3a97706cbce0d5f78839546e7b4d5b703a7194"),
        ("com.softwaremill.sttp.shared", "core_3", "1.5.3", "0fa02264c667cdc2bf3f8b0b43e438ed2c8756916a1aa38cfc50bc40d175134d"),
        ("com.softwaremill.sttp.shared", "ws_3", "1.5.3", "00d5c8c98aca67ddd6a628f4e0dddaf507b126eb1e45fb14590403187ca9047b"),
    ],
}


def artifact(spec, prepare, sources=False):
    group, name, version, digest = spec
    filename = f"{name}-{version}" + ("-sources.jar" if sources else ".jar")
    route = f"{group.replace('.', '/')}/{name}/{version}/{filename}"
    return verified("https://repo.maven.apache.org/maven2/" + route, digest, prepare)


def verified(url, digest, prepare, filename=None):
    filename = filename or url.rsplit("/", 1)[1]
    path = CACHE / filename
    if prepare and not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=90) as stream:
            data = stream.read()
        if sha(data) != digest:
            raise SystemExit(f"Unexpected download digest for {filename}")
        path.write_bytes(data)
    if not path.is_file() or sha(path.read_bytes()) != digest:
        raise SystemExit(f"Missing or invalid {path}. Move aside any damaged file and run --prepare.")
    return str(path)


def findings(log):
    result = []
    location = None
    for line in log.splitlines():
        header = re.search(r"^-- .*?: (.+\.scala:\d+:\d+)", line)
        if header:
            location = header[1]
        finding = re.search(r"\|\s*(\[DRY\d{3}\] .+)", line)
        if finding:
            if not location:
                raise SystemExit("Diagnostic without source location")
            result.append(f"{location} {finding[1]}")
    if len(result) != len(re.findall(r"\[DRY\d{3}\]", log)):
        raise SystemExit("Unexpected diagnostic format\n" + log)
    return result


ORIGINAL = [m[1] for m in MODULES] + ["munit-diff"]
DISCLOSED = [key for key in GITHUB if key not in ORIGINAL]


def sources(archive, module):
    if module in GITHUB:
        spec = GITHUB[module]
        prefix = f"{spec.source.prefix}/{spec.root}"
        data = {}
        with tarfile.open(archive, "r:gz") as src:
            for entry in src:
                if not (entry.isfile() and entry.name.startswith(prefix) and entry.name.endswith(".scala")):
                    continue
                name = entry.name[len(prefix):]
                if not spec.root and ("/" in name or name.endswith(".test.scala")):
                    continue
                if name in data:
                    raise SystemExit(f"Duplicate path in {module}: {name}")
                data[name] = src.extractfile(entry).read()
        if len(data) != spec.count:
            raise SystemExit(f"Unexpected source count for {module}: {len(data)}")
        return data
    with zipfile.ZipFile(archive) as src:
        return {n: src.read(n) for n in src.namelist() if n.endswith((".scala", ".java"))}


def measure(module, archive, compiler, classpath, env, version, jar, scan, literals, dependency=None):
    data = sources(archive, module)
    with tempfile.TemporaryDirectory() as scratch:
        files = sorted(data)
        scala = [f for f in files if f.endswith(".scala")]
        if not scala:
            raise SystemExit(f"No Scala sources found in {archive}")
        for name in files:
            path = Path(scratch) / name
            if not path.resolve().is_relative_to(Path(scratch).resolve()):
                raise SystemExit(f"Invalid path in pinned archive: {name}")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data[name])
        print(f"{module} ({len(files)} files)", file=sys.stderr, flush=True)
        base = ["java", "-XX:ActiveProcessorCount=3", "-Xmx2g", "-cp", os.pathsep.join(compiler),
                "dotty.tools.dotc.Main", "-color:never", "-classpath", os.pathsep.join(classpath)]
        if module == "core_3":
            base.append("-Ykind-projector")  # sttp client4 core
        if dependency is not None:
            # Downstream modules see compiled classes, never other modules' source trees.
            subprocess.run(base + ["-d", str(dependency)] + files, cwd=scratch, env=env,
                           stdout=sys.stderr, check=True)
            return
        plugin = [f"-Xplugin:{jar}", "-Xplugin-require:dryscala",
                  "-P:dryscala:status", f"-P:dryscala:literals={literals}"]
        expected = None
        records = []
        # Exclude one warm-up pair. Alternate order to balance timing drift.
        pairs = 0 if scan else 4
        for pair in range(-1, pairs):
            times = {}
            for mode in (("plain", "dryscala") if pair % 2 == 0 else ("dryscala", "plain")):
                enabled = mode == "dryscala"
                if scan and not enabled:
                    continue
                with tempfile.TemporaryDirectory(dir=scratch) as output:
                    cmd = base + ["-d", output] + (plugin if enabled else []) + files
                    start = perf_counter_ns()
                    run = subprocess.run(cmd, cwd=scratch, env=env, text=True,
                                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                    times[mode] = round((perf_counter_ns() - start) / 1e6, 3)
                if run.returncode:
                    raise SystemExit(run.stdout)
                diagnostics = findings(run.stdout)
                if enabled:
                    if f"DryScala {version} active on {len(scala)} compilation unit(s)" not in run.stdout:
                        raise SystemExit("Missing or incorrect plugin status\n" + run.stdout)
                    if expected is not None and diagnostics != expected:
                        raise SystemExit("Inconsistent diagnostics across repetitions")
                    expected = diagnostics
                elif diagnostics or "DryScala " in run.stdout:
                    raise SystemExit("Unexpected plugin in the baseline")
            if pair >= 0:
                records.append(times)
                print(f"  Pair {pair + 1}/{pairs} in ms {times}", file=sys.stderr, flush=True)
        counts = dict(files=len(scala), lines=sum(len(data[f].splitlines()) for f in scala))
        if scan:
            return dict(**counts, literals=literals, findings=expected)
        plain, checked = (median(t[m] for t in records) for m in ("plain", "dryscala"))
        return dict(**counts,
                    cpu_affinity=sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
                    pairs_ms=records, plain_median_ms=plain, dryscala_median_ms=checked,
                    overhead_percent=round(100 * (checked / plain - 1), 2), findings=expected)


def plan(selected):
    """Build each prerequisite once even if multiple roots share it."""
    graph = {key: spec.requires for key, spec in GITHUB.items()}
    required = set()
    order = tuple(TopologicalSorter(graph).static_order())
    for key in reversed(order):
        if key in selected or key in required:
            required.update(graph[key])
    return [k for k in order if k in selected or k in required], required


def record(name):
    raw = (ROOT / "docs" / f"{name}-runs.md").read_text(encoding="utf-8")
    return json.loads(raw.split("```json\n", 1)[1].split("\n```", 1)[0])


def compare(results, methods_only=False):
    """Compare exact reported locations and messages. Wall times vary by host."""
    expected = {**record("benchmark")["modules"], **record("disclosed")["modules"]}
    if not results:
        raise SystemExit("Nothing to compare")
    for key, row in results.items():
        ref = expected[key]
        if any(row[field] != ref[field] for field in ("files", "lines")):
            raise SystemExit(f"Source counts differ for {key}")
        messages = [m for m in ref["findings"] if not methods_only or "[DRY1" not in m]
        if messages != row["findings"]:
            raise SystemExit(f"Diagnostics differ for {key}. Rerun without --verify to inspect the JSON.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true", help="Download missing inputs, verify and exit")
    choose = parser.add_mutually_exclusive_group()
    choose.add_argument("--suite", choices=["original", "disclosed", "all"], default="original",
                        help="Default: original eight. Use disclosed for the new sample or all for both.")
    choose.add_argument("--module", action="append", choices=ORIGINAL + DISCLOSED)
    parser.add_argument("--plugin", type=Path, default=JAR)
    parser.add_argument("--scan", action="store_true", help="One plugin pass per module, no timing results")
    parser.add_argument("--methods-only", action="store_true", help="Skip literal checks in --scan")
    parser.add_argument("--verify", action="store_true", help="Require agreement with published findings")
    args = parser.parse_args()
    if args.prepare and args.verify:
        parser.error("Run --verify after --prepare")
    if args.methods_only and not args.scan:
        parser.error("--methods-only requires --scan")
    literals = "off" if args.methods_only else "reuse"
    plugin = args.plugin.resolve()
    compiler = [artifact(spec, args.prepare) for spec in COMPILER]
    selected = args.module or {"original": ORIGINAL, "disclosed": DISCLOSED,
                               "all": ORIGINAL + DISCLOSED}[args.suite]
    order, required = plan(selected)
    modules = {}
    for spec in MODULES:
        if spec[1] in selected:
            deps = [artifact(dep, args.prepare) for dep in DEPENDENCIES.get(spec[1], [])]
            modules[spec[1]] = artifact(spec, args.prepare, sources=True), compiler[:2] + deps
    for key in order:
        src = GITHUB[key].source
        path = verified(src.url, src.digest, args.prepare, src.prefix + ".tgz")
        deps = [artifact(dep, args.prepare) for dep in LIBRARIES.get(src, [])]
        modules[key] = path, compiler[:2] + deps
    if args.prepare:
        print(f"Verified benchmark inputs in {CACHE}")
        return
    if not plugin.exists():
        raise SystemExit("Run ./dev build first.")
    env = {k: v for k, v in os.environ.items() if k not in {"JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "JDK_JAVA_OPTIONS"}}
    java = subprocess.check_output(["java", "-version"], text=True, env=env, stderr=subprocess.STDOUT)
    if f'version "{JVM}.' not in java:
        raise SystemExit(f"Put a JDK {JVM} installation on PATH.")
    version = release()
    if args.scan:
        with zipfile.ZipFile(plugin) as bundle:
            manifest = bundle.read("META-INF/MANIFEST.MF").decode("utf-8")
        value = re.search(r"^Implementation-Version: ([0-9]+\.[0-9]+\.[0-9]+)\r?$", manifest, re.M)
        if not value:
            raise SystemExit("Expected a versioned DryScala plugin")
        version = value[1]
    digest = sha(plugin.read_bytes())
    results = {}
    with tempfile.TemporaryDirectory() as temp:
        built = {}
        for key, (path, libs) in modules.items():
            spec = GITHUB.get(key)
            prerequisites = [built[name] for name in spec.requires] if spec else []
            options = (key, path, compiler, prerequisites + libs, env, version, plugin, args.scan, literals)
            if key in selected:
                label = key if key in DISCLOSED else Path(path).name
                results[label] = measure(*options)
            if key in required:
                output = Path(temp).resolve() / key
                output.mkdir()
                measure(*options, dependency=output)
                built[key] = str(output)
    if digest != sha(plugin.read_bytes()):
        raise SystemExit("Plugin changed during benchmark")
    if args.verify:
        compare(results, args.methods_only)
        print(f"Verified {len(results)} modules against recorded findings", file=sys.stderr)
    print(json.dumps(dict(java=java.splitlines(), os=platform.system(), arch=platform.machine(),
                          scala=SCALA, dryscala=version, sha256=digest, modules=results), indent=2))


if __name__ == "__main__":
    main()
