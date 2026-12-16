"""Regression tests against real Scala compiler processes and packaged applications."""
from pathlib import Path
import re
import shutil
import tempfile


def test(dev, native):
    v = dev.version()
    active = f"DryScala {v} active on "
    plugin = [f"--scalac-option=-Xplugin:{dev.JAR}",
              "--scalac-option=-Xplugin-require:dryscala", "--scalac-option=-P:dryscala:status"]
    copies = "101 101 201 211 211 301"

    with tempfile.TemporaryDirectory(prefix="dryscala suite ") as scratch:
        scratch = Path(scratch)
        fixtures = scratch / "fixtures"
        shutil.copytree(dev.ROOT / "tests/fixtures", fixtures, ignore=shutil.ignore_patterns(".*"))

        def probe(name, paths, expected="", options=(), exit_code=0):
            flags = [f"--scalac-option=-P:dryscala:{s}" for s in options]
            files = [str(fixtures / p) for p in paths.split()]
            log = dev.execute(dev.scala("compile", *files, *plugin, *flags), scratch,
                              expect=exit_code, contains=active if expected != "001" else "[DRY001]")
            codes = sorted(re.findall(r"\[DRY([0-9]{3})\]", log))
            dev.require(codes == expected.split(), f"{name}: expected {expected}, found {codes}\n{log}")
            print("PASS", name, *codes, flush=True)

        probe("copies", "copy/Use.scala copy/Library.scala", copies)
        probe("fixed", "copy/Library.scala clean/Use.scala")
        probe("blocking", "copy/Library.scala copy/Use.scala", copies, ["error"], 1)
        probe("controls", "negative")
        probe("effects", "effects", "211")
        probe("branches", "branch", "201")
        probe("simple", "simple", "201 201 201 201 201")
        probe("literals", "strict", "101 102 103 104 105", ["literals=strict"])
        probe("scope", "proof", "301 302 305", ["proof=demo.Proof"], 1)
        probe("missing scope", "negative/Controls.scala", "303", ["proof=absent", "error"], 1)
        probe("bad option", "clean/Use.scala copy/Library.scala", "001", ["literals=invalid"], 1)
        math = scratch / "math"
        math.mkdir()
        shutil.copyfile(dev.SOURCE/"Math.scala", math/"Math.scala")
        shutil.copyfile(dev.ROOT/"src/test/scala/MathCheck.scala", math/"MathCheck.scala")
        dev.execute(dev.scala("run", str(math)), scratch, contains="4216 exhaustive truth tables")
        print("PASS arithmetic and boundary checks", flush=True)
        src = scratch / "compiler"
        shutil.copytree(dev.SOURCE, src, ignore=shutil.ignore_patterns(".*"))
        dev.execute(dev.scala("compile", str(src), *dev.DEP, *plugin, "--scalac-option=-P:dryscala:error"),
                    scratch, contains=active)
        print("PASS plugin self-check", flush=True)
        app = scratch / "app with spaces"
        app.mkdir()
        tool = app / "vendor/.dryscala"
        from distribution import dropin
        for path, data in dropin().items():
            dest = tool / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        cli = ["bash", str(tool / "bin/dryscala")]
        dev.execute([*cli, "version"], app, contains=f"DryScala {v}")
        source = app / "main.scala"
        source.write_text('@main def main(args: String*) = println(args.mkString("|"))\n')
        dev.execute([*cli, "jvm", ".", "--", "two words", "--server=true"], app, contains="two words|--server=true")
        if native:
            dev.execute([*cli, "native", ".", "-o", "demo"], app, contains=active)
            dev.execute(["./demo", "hello", "world"], app, contains="hello|world")
        source.write_text(source.read_text() + """
object Prices:
  def subtotal(price: Int, qty: Int) = price * qty
  def bill(p: Int, q: Int, shipping: Int) = p * q + shipping
""")
        dev.execute([*cli, "warn", "."], app, contains="[DRY211]")
        for mode in ("check", "jvm", *(["native"] if native else [])):
            dev.execute([*cli, mode, "."], app, expect=1, contains="[DRY211]")
        dev.require(not (app / "bin/app").exists(), "Rejected native build produced a binary")
        dev.execute([*cli, "check", ".", "--server=true"], app, expect=2)
        (tool / "lib/dryscala.jar").write_bytes(b"broken")
        dev.execute([*cli, "check", "."], app, expect=2, contains="checksum mismatch")
        print("PASS CLI, checksum, warning and blocking modes" + (" including Native" if native else ""), flush=True)
