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
        probe("simple", "simple", "201 201 201 201")
        probe("trivial copies", "trivial")
        # These two files have overlapping offsets. Every match must be reported.
        probe("full scan", "simple trivial", " ".join(["201"] * 9), ["trivial=include"])
        probe("bounds", "bounds", "305 305 305 305", ["proof=limits.Limits"])
        probe("lookalikes and effects", "shadow")
        # Two invalid declarations also contain separate unregistered literals.
        probe("literals", "strict", "101 101 101 102 103 104 105", ["literals=strict"])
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
        review(dev, app, cli)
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


def review(dev, app, cli):
    example = dev.ROOT / "examples/arithmetic/Arithmetic.scala"
    shutil.copyfile(example, app / example.name)
    readme = (dev.ROOT / "README.md").read_text()
    dev.require(example.read_text() in readme, "README example differs from the tested source")
    text = dev.execute([*cli, "warn", "--ids", example.name], app)
    diagnostics = re.findall(r"(\[DRY[0-9]{3}\] .+?) \[allow=", text)
    dev.require(len(diagnostics) == 2 and "\n".join(diagnostics) in readme, text)
    tokens = re.findall(r"\[allow=(DRY\d{3}-[0-9a-f]{32})\]", text)
    dev.require([t[:6] for t in tokens] == ["DRY301", "DRY305"], text)
    first, second = ["--allow=" + token for token in tokens]
    check = [*cli, "check"]
    remaining = dev.execute([*check, first, example.name], app, expect=1, contains="[DRY305]")
    dev.require("[DRY301]" not in remaining, remaining)
    dev.execute([*check, first, second, example.name], app, contains="DryScala accepted")
    dev.execute([*check, first, first, example.name], app, expect=2, contains="Duplicate --allow")
    dev.execute([*check, "--allow=all", example.name], app, expect=2)
    path = app / example.name
    path.write_text(path.read_text().replace("expanded", "renamed"))
    dev.execute([*check, first, example.name], app, expect=1, contains="[DRY001]")
    path.write_text("object Config { val Timeout = 4242 }\ndef waitTime = 4242\n")
    dev.execute([*check, example.name], app, expect=1, contains="[DRY101]")
    dev.execute([*check, "--methods-only", example.name], app, contains="active on")
    path.unlink()
    # Two same-named files in different packages have the same literal at
    # the same position. A token captured in isolation must not silence both.
    values = app / "Values.scala"
    values.write_text("package limits\nobject Values { val Timeout = 4242 }\n")
    for package in ["one", "two"]:
        (app / package).mkdir()
        (app / package / "Same.scala").write_text(
            f"package {package}\nclass Local {{ val number = 4242 }}\n")
    single = dev.execute([*cli, "warn", "--ids", values.name, "one"], app, contains="[DRY101]")
    token = re.search(r"allow=(DRY101-[0-9a-f]+)", single)
    dev.require(token, single)
    dev.execute([*check, "--allow=" + token[1], "."], app, expect=1, contains="[DRY001]")
    for package in ["one", "two"]:
        shutil.rmtree(app / package)
    values.unlink()
    print("PASS arithmetic example, narrow exceptions and methods-only mode", flush=True)
