# Changelog

## [2.0.0]

**Upgrade note** — Use `warn` before enabling the blocking policy. The expanded arithmetic checks and reporting fix can reject code accepted in 1.0.0. This is a major release under the project's compatibility policy.

- Prove wrapped arithmetic with Scala’s `Int` and `Long` bounds.
- Skip generated default getters and trivial method copies by default. Use `--include-trivial` for the broader scan.
- Use `warn --ids` and accept a reviewed match with `--allow=TOKEN`. Stale, ambiguous and repeated exceptions fail the build.
- Restore findings at overlapping offsets in different files and nested source spans. Check both README examples and their diagnostic text in CI.
- Run `warn --methods-only` to skip comparisons against named literals.

### Benchmark on eight open-source modules

288 Scala files, 27,991 lines, 66 findings and 7 candidates for reuse. The sum of median compile times rose 3.4%. The default scan produced 141 findings in v1 and 66 in v2. The methods-only scan retained all 7 review candidates in 21 findings. The sample produced no arithmetic findings.

The [report](https://github.com/paveljee/dryscala/blob/v2.0.0/docs/benchmarks.md) covers historical Scala sources, projects with documented AI assistance and a separate serialization stress test. It includes judgments by location, limitations and [raw measurements](https://github.com/paveljee/dryscala/blob/v2.0.0/docs/benchmark-runs.md).

## [1.0.0]

First public release of DryScala for Scala 3.3.7 and Java 21.

- Compare typed function bodies, embedded expressions and named constants in a compilation.
- Detect equivalent polynomials in a supported subset of fixed-width Int and Long arithmetic.
- Check a Scala CLI project without editing it, or load the compiler plugin directly.
- Build from source with mise or Scala CLI. Preserve a private offline toolchain for repeat builds.

The public plugin ID is `dryscala`. All diagnostic identifiers begin with `DRY`. To move from a private prototype, remove its compiler flags before enabling this plugin.
