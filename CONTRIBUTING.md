# Contributing

Fork the repository and create a topic branch. Use a pinned Scala CLI on PATH or prefix commands with `mise exec --`. The Python tooling uses only the standard library.

```bash
./dev build
bin/dryscala check examples/checkout
./dev test
./dev ci --native
```

Use `./dev ci` when working without a Native toolchain. The full gate also packages the release. `./dev dist` builds local artifacts for inspection. GitHub publishes only after the required verification job succeeds.

## Where to start

- `src/main/scala/dryscala/Policy.scala` registers the typed compiler phase and diagnostics.
- `Literals.scala` indexes named values. `Structure.scala` and `Duplicates.scala` compare typed trees.
- `Algebra.scala` and `Math.scala` handle the bounded arithmetic fragment.
- `tests/fixtures` contains deliberate violations and controls. Compile through the harness in `tools/check.py`. Compiling the entire repository as one Scala project includes conflicting fixtures.
- `bin/dryscala` is the opt-in launcher. `tools/` contains the independent build, release and archival tools.

For a rule change, add a minimal failing fixture and a passing control. Include expected diagnostic codes and a safe fix. Preserve symbol binding, overflow, evaluation order and effects. Do not promote a structural match to a claim about behavior without a proof. Keep the top-level README short and update the detailed docs alongside any behavior change.

## Evidence

The test suite checks the README example and compiler messages against the running plugin. Update both when behavior changes. CI builds the plugin and uses that JAR to compile its own production sources in error mode. Intentional violations live in the separate fixtures.

The [original](docs/benchmarks.md) and [expanded](docs/disclosed.md) benchmarks share a pinned cache and runner. Use `--suite all --scan --verify` after preparation to compare all recorded diagnostics. CI checks the records offline without downloading upstream projects. Keep historical reports tied to their tested JAR. For another measurement, record a new version, the compiler and plugin hashes, unchanged source coordinates, raw pairs and the reasoning behind each review label. Timing depends on the host, so it is not a release threshold.

## Pull requests

Explain the change, its trade-offs, relevant tests and compatibility. Never commit dependency caches, generated binaries, credentials or private code. Maintainers handle release increments. The [publishing guide](docs/publishing.md) defines the public compatibility boundary. Contributions are under the project's [Apache-2.0 license](LICENSE).
