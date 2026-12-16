"""Run release and Git update exercises on disposable checkouts."""
import io
import json
from statistics import median
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile

import dev
from distribution import archive, checksums, files, payload, read_source

DIST = dev.ROOT / "dist"
V = dev.version()
BASE = "dryscala-" + V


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

    def test_benchmark_record(self):
        # Validate committed evidence offline. Timings themselves are host-specific.
        report = (dev.ROOT / "docs/benchmarks.md").read_text()
        raw = (dev.ROOT / "docs/benchmark-runs.md").read_text()
        data = json.loads(raw.split("```json\n", 1)[1].split("\n```", 1)[0])
        self.assertRegex(data["sha256"], r"^[0-9a-f]{64}$")
        self.assertEqual(len(data["modules"]), 8)
        for mod in data["modules"].values():
            pairs = mod["pairs_ms"]
            self.assertEqual(len(pairs), 4)
            for mode in ["plain", "dryscala"]:
                self.assertAlmostEqual(median(pair[mode] for pair in pairs), mod[mode + "_median_ms"])
            delta = 100 * (mod["dryscala_median_ms"] / mod["plain_median_ms"] - 1)
            self.assertEqual(round(delta, 2), mod["overhead_percent"])
            findings = mod["findings"]
            for location in mod["candidate_locations"]:
                self.assertEqual(sum(location + ":" in f.split()[0] for f in findings), 1)
            self.assertEqual(sum("[DRY1" not in f for f in findings), mod["methods_only_count"])
            self.assertIn(f'| {mod["files"]} | {mod["lines"]:,} | '
                          f'{mod["plain_median_ms"]/1000:.2f} | {mod["dryscala_median_ms"]/1000:.2f} | '
                          f'{mod["overhead_percent"]:+.1f}% | {mod["v1_count"]} | {len(findings)} | '
                          f'{mod["methods_only_count"]} | {len(mod["candidate_locations"])} |', report)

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
