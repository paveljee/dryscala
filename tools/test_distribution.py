"""Run release and Git update exercises on disposable checkouts."""
from collections import Counter
import io
from statistics import median
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile

import benchmark
import dev
from distribution import archive, checksums, files, payload, read_source

DIST = dev.ROOT / "dist"
V = dev.version()
BASE = "dryscala-" + V


def location(message):
    return message.split()[0].rsplit(":", 1)[0].split("/")[-1]


class Releases(unittest.TestCase):
    def test_assets(self):
        names = [BASE + ext for ext in [".jar", ".tgz", "-dropin.tgz"]]
        self.assertEqual((DIST / "SHA256SUMS").read_bytes(), checksums({n: (DIST/n).read_bytes() for n in names}))
        self.assertEqual(read_source(DIST/names[1]), payload(files()))
        with zipfile.ZipFile(DIST/names[0]) as jar:
            self.assertIn(f"Implementation-Version: {V}\r\n".encode(), jar.read("META-INF/MANIFEST.MF"))
            self.assertEqual(jar.read("plugin.properties").strip(), b"pluginClass=dryscala.DryScala")
        with tarfile.open(DIST/names[2]) as tar:
            self.assertEqual(tar.extractfile("dryscala-dropin/lib/dryscala.jar").read(), dev.JAR.read_bytes())
            self.assertEqual(tar.getmember("dryscala-dropin/bin/dryscala").mode, 0o755)

    def test_benchmark_records(self):
        # The gate checks evidence offline. Fresh JVM timings are host-specific.
        for name, report, count in (("benchmark", "benchmarks", 8), ("disclosed", "disclosed", 10)):
            with self.subTest(name=name):
                data = benchmark.record(name)
                text = (dev.ROOT / f"docs/{report}.md").read_text(encoding="utf-8")
                self.assertRegex(data["sha256"], r"^[0-9a-f]{64}$")
                self.assertEqual(len(data["modules"]), count)
                for key, mod in data["modules"].items():
                    with self.subTest(module=key):
                        self.check_row(key, mod, text)
                if name == "disclosed":
                    self.assertEqual(set(data["modules"]), set(benchmark.DISCLOSED))
                    mods = list(data["modules"].values())
                    plain = sum(m["plain_median_ms"] for m in mods) / 1000
                    checked = sum(m["dryscala_median_ms"] for m in mods) / 1000
                    self.assertIn(f'| **Total** | {sum(m["files"] for m in mods)} | '
                                  f'{sum(m["lines"] for m in mods):,} | {plain:.2f} | {checked:.2f} | '
                                  f'{100*(checked/plain - 1):+.1f}% | {sum(len(m["findings"]) for m in mods)} | '
                                  f'{sum(m["methods_only_count"] for m in mods)} | '
                                  f'{sum(len(m["candidate_locations"]) for m in mods)} |', text)

    def check_row(self, key, mod, text):
        pairs = mod["pairs_ms"]
        self.assertEqual(len(pairs), 4)
        for mode in ["plain", "dryscala"]:
            self.assertAlmostEqual(median(pair[mode] for pair in pairs), mod[mode + "_median_ms"])
        delta = 100 * (mod["dryscala_median_ms"] / mod["plain_median_ms"] - 1)
        self.assertEqual(round(delta, 2), mod["overhead_percent"])
        entries = mod["findings"]
        candidates = mod["candidate_locations"]
        self.assertEqual(len(candidates), len(set(candidates)))
        for loc in candidates:
            self.assertEqual(sum(location(f) == loc for f in entries), 1)
        self.assertEqual(sum("[DRY1" not in f for f in entries), mod["methods_only_count"])
        heading = "| "
        prior = ""
        if key in benchmark.DISCLOSED:
            spec = benchmark.GITHUB[key]
            self.assertEqual((mod["revision"], mod["repo"], mod["root"], mod["files"]),
                             (spec.source.revision, spec.source.repo, spec.root or ".", spec.count))
            heading += f"{key} | "
        else:
            prior = f'{mod["v1_count"]} | '
        self.assertIn(f'{heading}{mod["files"]} | {mod["lines"]:,} | '
                      f'{mod["plain_median_ms"]/1000:.2f} | {mod["dryscala_median_ms"]/1000:.2f} | '
                      f'{mod["overhead_percent"]:+.1f}% | {prior}{len(entries)} | '
                      f'{mod["methods_only_count"]} | {len(candidates)} |', text)

    def test_benchmark_replay(self):
        order, needed = benchmark.plan(["stretto-consensus"])
        self.assertEqual(needed, {"stretto-core", "stretto-ledger", "stretto-kes"})
        self.assertEqual(order[-1], "stretto-consensus")
        self.assertLess(order.index("stretto-core"), order.index("stretto-ledger"))
        self.assertEqual(benchmark.plan(["expense-api"])[0], ["expense-common", "expense-api"])
        self.assertFalse(set(benchmark.DISCLOSED).intersection(benchmark.ORIGINAL))
        data = benchmark.record("disclosed")["modules"]
        row = data["expense-api"]
        benchmark.compare(data)
        filtered = [msg for msg in row["findings"] if "[DRY1" not in msg]
        benchmark.compare({"expense-api": dict(row, findings=filtered)}, methods_only=True)
        for changes in (dict(lines=0), dict(files=0), dict(findings=filtered),
                        dict(findings=list(reversed(row["findings"])))):
            with self.assertRaises(SystemExit):
                benchmark.compare({"expense-api": dict(row, **changes)})

    def test_review_totals(self):
        text = (dev.ROOT / "docs/disclosed.md").read_text(encoding="utf-8")
        def reviewed(name):
            counts = Counter()
            totals = Counter()
            for row in benchmark.record(name)["modules"].values():
                for entry in row["findings"]:
                    code = entry.split()[1][1:-1]
                    totals[code] += 1
                    if location(entry) in row["candidate_locations"]:
                        counts[code] += 1
            return {code: f"{counts[code]}/{total}" for code, total in totals.items()}

        original = reviewed("benchmark")
        expanded = reviewed("disclosed")
        for code in set(original) | set(expanded):
            line, = [s for s in text.splitlines() if s.startswith(f"| `{code}`")]
            self.assertTrue(line.endswith(f"| {original[code]} | {expanded[code]} |"), line)

    def test_bad_archives(self):
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "bad.tgz"
            for name in ("dryscala/../dev", "/etc/file", "dryscala/.git/config", "dryscala/tools/trick.py"):
                with tarfile.open(bad, "w:gz") as tar:
                    item = tarfile.TarInfo(name)
                    if name.endswith(".py"):
                        item.type = tarfile.SYMTYPE
                        item.linkname = "/tmp"
                    tar.addfile(item, io.BytesIO())
                with self.assertRaises(ValueError):
                    read_source(bad)

    def test_clean_update(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "repo"
            current = payload(files())
            for name, content in current.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
            def call(*cmd, fails=False):
                result = subprocess.run(cmd, env=env, cwd=root, capture_output=True, text=True)
                self.assertEqual(result.returncode != 0, fails, result.stderr)
                return result.stdout.strip()
            call("git", "init", "-b", "main")
            call("git", "add", "-A")
            call("git", "-c", "user.name=Test", "-c", "user.email=test@example.org", "commit", "-m", "initial")
            command = [sys.executable, "tools/dev.py"]
            call(*command, "update", str(DIST / (BASE + ".tgz")), fails=True)
            next_v = dev.increments(V)["patch"]
            call(*command, "bump", "patch")
            call(*command, "version-check", fails=True)
            log = root/"CHANGELOG.md"
            log.write_text(log.read_text().replace("WRITE RELEASE NOTES", "- Test release"))
            call(*command, "version-check", "v" + V)
            call(*command, "version-check", "v" + next_v, fails=True)
            incoming = Path(td) / "update.tgz"
            contents = {n: (root/n).read_bytes() for n in current}
            incoming.write_bytes(archive("dryscala", contents))
            call(*command, "update", str(incoming), fails=True)
            call("git", "restore", ".")
            call(*command, "update", str(incoming))
            self.assertEqual(call("git", "branch", "--show-current"), "release/v" + next_v)
            self.assertEqual(call(*command, "version-check"), next_v)
            self.assertFalse((root/"lib/dryscala.jar").exists())


if __name__ == "__main__":
    unittest.main()
