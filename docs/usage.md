# Using DryScala

DryScala is a compiler plugin for **Scala 3.3.7**. It runs after type checking and before code generation. The wrapper selects Scala 3.3.7 and Java 21 even if project directives request another version. Check compatibility before adopting it. No service or runtime library is needed.

## Upgrade from 1.0.0

Run `warn` first. Version 2 recognizes direct Scala `Int` and `Long` MinValue and MaxValue references in arithmetic proofs. This can turn previously clean builds into failures. Default structural checks now skip generated default argument getters and some trivial bodies, including empty Unit implementations, literal booleans and identity methods. Add `--include-trivial` to review those too. Neither mode turns a typed match into a guarantee that replacing code preserves behavior.

## Try it without changing a project

Download the drop-in archive and SHA256SUMS from the same release. In that directory, verify just the archive before extracting. For Linux you can replace `shasum -a 256` with `sha256sum`.

```bash
archive=$(ls dryscala-*-dropin.tgz)
grep -F "  $archive" SHA256SUMS | shasum -a 256 -c - &&
  tar -xzf "$archive"
```

Use a directory containing one matching archive. From the application root, run the extracted launcher via an absolute path. It resolves its JAR relative to itself. With a standalone Scala CLI on PATH, use

```bash
dry=/absolute/path/to/dryscala-dropin/bin/dryscala
"$dry" warn .
"$dry" check .
"$dry" jvm . -M main -- help
"$dry" native . -o bin/app
```

For a project using mise, prefix the commands with `mise exec --`. Use `.` for cross-file comparisons and `-M` to select one of several main classes. A single file narrows the comparison set. CLI project dependencies and compiler options can follow the inputs. Pass application arguments after `--`.

- `warn` reports possible reuse while allowing ordinary findings. Scala errors still fail.
- `check` compiles and rejects findings. JVM and Native use the same policy.
- `version` checks the local JAR digest and prints the release version.
- `DRYSCALA_OFFLINE=1` selects offline resolution. Warm the dependencies in that same environment first.

Stop invoking the launcher to remove the integration. No sources or build definitions are edited. Scala CLI may create its usual build caches. Running a different compiler command can bypass these checks. Use a required CI job for enforcement.

## Accept one intentional match

Review options go **immediately after the command**, before inputs. Use the same files for both runs. For example, in a checkout of this release with the plugin built, run

```bash
bin/dryscala warn --ids examples/arithmetic/Arithmetic.scala
```

Each eligible finding includes `[allow=DRY…]`. Copy just the token after `allow=`. With `token` set to the value for the square match, this command still rejects the constant result.

```bash
bin/dryscala check --allow="$token" examples/arithmetic/Arithmetic.scala
```

Repeat `--allow=TOKEN` as needed. Commit each exception with a reason in the build configuration. The compiler reports accepted tokens. A token uses the diagnostic, message, file basename, line, column, source line and matched text. It includes a 128-bit SHA-256 prefix. Moving or editing code can invalidate it. Review again when a token goes stale. Ambiguous tokens, duplicate options and unused exceptions fail compilation. Identical locations in same-named files can be ambiguous. Configuration and proof failures cannot be waived. Use full clean compilations with exceptions because incremental builds may omit the matching source.

`--methods-only` skips the entire literal checker for codebases with many independent numeric constants. It keeps structural, embedded-expression and arithmetic diagnostics. `--include-trivial` enables the broader structural scan. The corresponding compiler options are `-P:dryscala:literals=off`, `-P:dryscala:trivial=include`, `-P:dryscala:ids` and `-P:dryscala:allow=TOKEN`. Choose one literals option. The wrapper supplies it for you.

## Vendor the plugin and reuse an existing mise task

Save the verified drop-in in vendor/. From the application root, choose an empty destination and a new local config. This example deliberately stops if either already exists.

```bash
(
  set -eu
  test ! -e mise.local.toml
  mkdir vendor/.dryscala
  tar -xzf vendor/dryscala-*-dropin.tgz -C vendor/.dryscala --strip-components 1
  cp vendor/.dryscala/bin/mise-task.toml mise.local.toml
  mise run build -- version
  mise run build -- check .
)
```

The example assumes one matching archive. If you already have a local config, merge the sample task by hand. The local task overrides the project's build command. Removing just that task restores the previous command. If you created mise.local.toml solely for this example, move it aside. Keep a backup of any customizations. For a team-wide gate, use the supplied task in the tracked mise.toml and commit the vendor directory or provision the pinned release in CI.

The launcher excludes opt/, bin/ and its own vendor paths. Run a fresh build with all relevant sources in one invocation. The plugin only sees the Scala compilation units that reach its phase. Separate subprojects, dependencies in precompiled JARs and files skipped by incremental compilation are outside that comparison.

## Direct compiler integration

Use the standalone JAR when your build already invokes the Scala 3.3.7 compiler. Add these scalac arguments, adapting the absolute path.

```text
-Xplugin:/absolute/path/to/dryscala.jar
-Xplugin-require:dryscala
-P:dryscala:status
-P:dryscala:error
-P:dryscala:literals=reuse
```

For example, in an sbt project with Scala 3.3.7, put the JAR in tools/dryscala.jar and add this block to build.sbt. Keep the JAR off the application classpath.

```scala
Compile / scalacOptions ++= Seq(
  "-Xplugin:" + (baseDirectory.value / "tools" / "dryscala.jar").getAbsolutePath,
  "-Xplugin-require:dryscala",
  "-P:dryscala:status",
  "-P:dryscala:error",
  "-P:dryscala:literals=reuse"
)
```

Use a clean compile. Remove the options and JAR to detach. The sbt snippet is an integration example. The automated integration suite exercises Scala CLI.

## Interpreting diagnostics

| Code | What to review |
|---|---|
| DRY001 | Invalid option or rejected exception |
| DRY101, DRY104 | A literal matches an eligible named value or another constant |
| DRY102, DRY103, DRY105 | Registry and literal rules in strict mode |
| DRY201 | Matching typed bodies after accounting for local and parameter names |
| DRY211 | An embedded calculation matches an existing helper |
| DRY301 | Matching supported arithmetic in parameter order |
| DRY302, DRY303 | Unsupported or absent methods in a requested arithmetic proof scope |
| DRY305 | A supported expression has a constant result |

Structural matches and literal matches require judgment about purpose, visibility, state, side effects and initialization. The default literal index includes eligible public, immutable, non-lazy literal definitions on static objects and at top level. Common literals such as 0 and 1 require registry entries. With direct compiler integration you can set literals to strict or off, select a fully qualified registry with `-P:dryscala:registry=demo.Constants`, or request a proof scope with `-P:dryscala:proof=demo.Formulas`. Scope errors block compilation even in warning mode.

Arithmetic comparisons cover a bounded fragment of homogeneous, pure Int or Long polynomials. Normalization accounts for fixed-width overflow. Input order matters. Predicate normalization is narrower. Unsupported operations and budget limits can leave duplicates undetected. A clean build cannot prove the absence of all duplication.
