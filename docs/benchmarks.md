# DryScala 2.0.0 on eight Scala projects

**288 Scala files, 27,991 lines, 66 findings and 7 candidates for reuse.** We compiled one published or pinned production module per repository. All selected Scala sources were compiled unchanged together within their module. We did not run entire multi-project builds, applications or upstream tests.

The [follow-up on six AI-written projects](disclosed.md) includes a repeat scan of these eight modules and a comparison with and without the largest sources of warnings.

## Results

| Module | Files | Lines | Plain s | v2 s | Change | v1 hits | v2 hits | Methods only | Candidates |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Cats Kernel 2.3.0 | 93 | 7,510 | 21.05 | 22.00 | +4.5% | 16 | 10 | 10 | 1 |
| scopt 4.0.0 | 10 | 1,551 | 6.91 | 7.40 | +7.0% | 8 | 5 | 5 | 3 |
| Jawn Parser 1.0.0 | 14 | 1,711 | 5.81 | 6.33 | +9.0% | 21 | 3 | 1 | 1 |
| Paiges Core 0.3.0 | 6 | 1,612 | 6.32 | 6.62 | +4.8% | 2 | 1 | 1 | 1 |
| PureConfig Core 0.17.12 | 41 | 5,025 | 11.63 | 12.49 | +7.4% | 1 | 0 | 0 | 0 |
| sttp Client Core 4.0.27 | 101 | 8,415 | 16.41 | 15.84 | -3.5% | 47 | 4 | 4 | 1 |
| MUnit Diff bdba0b4 | 15 | 786 | 4.59 | 4.94 | +7.5% | 3 | 0 | 0 | 0 |
| TASTy Core 3.3.7 | 8 | 1,381 | 5.40 | 5.16 | -4.4% | 43 | 43 | 0 | 0 |
| **Total** | 288 | 27,991 | 78.12 | 80.78 | +3.4% | 141 | 66 | 21 | 7 |

The first four modules are historical releases. The next three include AI-credited changes. TASTy is a separate stress test. Candidate counts refer to v2.

Each row reports median wall time over four fresh JVMs per configuration. The change is the ratio of those medians minus one. The total uses the ratio of the sums of module medians. Short runs on a shared host can move either way. A negative result is not evidence of a speedup.

The [raw record](benchmark-runs.md) contains every measured pair, finding, source position, runtime version and JAR digest. The [runner](../tools/benchmark.py) pins the source and dependency checksums. No upstream source bundles ship in DryScala.

## What counted as useful?

The unit of review is one reported location. A **candidate** names an existing operation or a shared piece of logic that appears worth reviewing in that context. A repeated name, equal number, required override or one-line delegation alone is insufficient. One extraction could resolve several locations. OpenAI Codex reviewed the flagged code and the proposed targets. We did not ask upstream maintainers to validate these judgments.

Of 66 findings, 59 (89.4%) were judged unhelpful for reuse. All 45 literal matches fell into that group. A separate run with `--methods-only` kept all 7 candidates in 21 findings, leaving 14 (66.7%) judged unhelpful. No module produced a polynomial equivalence or constant-result diagnostic. The arithmetic examples are regression tests, not benchmark discoveries.

This is a review of reported matches. A formal false-positive rate would also require a known set of true negatives. We have no complete ground truth for missed duplication or evidence that a proposed edit is behavior-preserving. These results describe this sample only.

### Decisions by source location

- **Cats Kernel** — Review `ListInstances.scala` line 102. The reverse monoid supplies a combining function at line 99 and repeats it in a fold. The other two body matches return `Nil` or the empty string for separate contracts. The seven embedded comparisons in Boolean, Int and Long instances use primitive operations. Calling overridable comparison methods instead could change dispatch. Keep those independent. The source archive includes generated tuple instances.
- **Jawn** — Review `ByteBufferParser.scala` line 35. Its neighboring `byte(i)` already performs the indexed read. In `ChannelParser.scala` and `AsyncParser.scala`, a unit conversion and a compaction threshold happen to equal the default buffer size. Tying them to the buffer policy would create a new dependency.
- **Paiges** — Review `Doc.scala` line 138. The symbolic alias can delegate to the existing string overload of `space` at line 116. Both public names can stay.
- **scopt** — Review `ORunner.scala` lines 95 and 100 for the short-option formatting repeated from line 90, and line 399 for the same occurrence predicate as line 390. Keep the two small `OptionParser.scala` adapters. They implement separate public APIs and already use a shared constructor or helper.
- **sttp** — Review `SpecifyAuthScheme.scala` line 15. After encoding a credential, `basic` repeats the header construction already in `basicToken` at line 18. Check subclass behavior before delegating. The other three hits wrap the same stream type, close a resource under different backend contracts or already use a shared media-type constant. None of these findings establishes who wrote the code.
- **Scala TASTy Core** — No suggested literal substitution warranted reuse. Serialization tags, masks, widths, version fields, array growth and header bytes have independent meanings. For example, the integer 128 in a variable-length encoding test also happens to identify the PACKAGE tag. Linking the two would be a mistake. Treat this module as a stress test of value matching.
- **MUnit Diff and PureConfig Core** — No findings in the measured modules. This supplies no upper bound on missed duplicates.

## How the projects were selected

We chose established open-source libraries that compile as published on Scala 3.3.7, aiming for different sizes and domains. GitHub star counts are approximate observations on 16 December 2026. They describe the repositories, not the modules or the amount of AI assistance.

**Historical comparison.** We used 2019–2020 source releases as a proxy for human-led development before today's coding assistants. This avoids guessing how much AI a project uses now. These four Scala 2.13 source artifacts compile under Scala 3.3.7 without source edits. The output does not measure the historical Scala 2 toolchain.

- [Cats 2.3.0](https://github.com/typelevel/cats/tree/bb001046f5af6ec9d1f98287a4b9a534e7eaa1ec) · 5,481 stars · November 2020
- [scopt 4.0.0](https://github.com/scopt/scopt/tree/a1218a4f7d5ead9ff368215176ca9809e796aded) · 1,445 stars · November 2020
- [Jawn 1.0.0](https://github.com/typelevel/jawn/tree/111a8656729d971dd6e9e12e79a192287fa57630) · 436 stars · January 2020
- [Paiges 0.3.0](https://github.com/typelevel/paiges/tree/15ccdc7835ed892ffd691e126daede23295bf7c2) · 189 stars · September 2019

**Documented AI assistance.** These projects have merged changes crediting Claude. For each module we matched Git blob hashes of sampled files to files in those commits. This establishes a link to the measured source. Co-authorship does not identify which lines a model wrote or measure the share of AI-generated code.

- [PureConfig 0.17.12](https://github.com/pureconfig/pureconfig/tree/v0.17.12) · 1,540 stars. Two product derivation files match [the defaults implementation](https://github.com/pureconfig/pureconfig/commit/b1c33a8866ab4a081379daeee44599ca2591cf8f). See also [a later contribution](https://github.com/pureconfig/pureconfig/commit/b7732706f6b262b20553b127d7d61f23294b7438).
- [sttp 4.0.27](https://github.com/softwaremill/sttp/tree/v4.0.27/core/src/main) · 1,507 stars. Seven files match commits covering [buffers](https://github.com/softwaremill/sttp/commit/29b759b0e73d95adf9c073bc8009a94ce30ae167), [internal helpers](https://github.com/softwaremill/sttp/commit/8e5efd8957f75e885587c3d56b3e632ce13eb2ba) and [cookies](https://github.com/softwaremill/sttp/commit/a9168df8df33cd25d717f096ee069ec0dea69def).
- [MUnit Diff](https://github.com/scalameta/munit/tree/bdba0b423fb14583152f7a261ec49ff2c1a399e9/munit-diff/shared/src/main/scala) · 474 stars. `DiffOptions.scala` matches [a credited change](https://github.com/scalameta/munit/commit/382081d8ec11c0f165d608249fd58fa8b0e4a7fe). See also [another diff change](https://github.com/scalameta/munit/commit/ee51052db7446d361986412d531265760bab90ee).

**Separate stress test.** [Scala 3.3.7](https://github.com/scala/scala3/tree/07335bb6431fd21eae49628be6a55c8660d06ba6/tasty) · 6,348 stars. The [project](https://github.com/scala/scala3/commit/1a8b9ef9ccd5995b6541b2c7407c30c15ce1fe39) has [documented AI assistance](https://github.com/scala/scala3/commit/f6ace59e7934178ba1c8bba65a3b61d03558559e), but those commits postdate the selected TASTy source. We left it out of both groups.

The groups differ in domain, age, size and language version. Some inputs informed improvements to the default filters during development. This exercise cannot isolate AI's impact on code quality.

## Reproduce

Use JDK 21 on PATH and Python 3.9+ in this release's source directory. Use its bundled JAR or rebuild it with `./dev build`.

```bash
python3 tools/benchmark.py --prepare
python3 tools/benchmark.py > results.json
```

Preparation fetches and verifies pinned inputs from Maven Central and GitHub. For a shorter run, add `--module scopt_2.13` to both commands. Copy the benchmark cache separately when archiving an offline setup. It lives under `$DRYSCALA_HOME/benchmark`, defaulting to `.dryscala-local/benchmark`. The timed command needs no network.

For the two untimed comparison columns, run the following commands with a verified local copy of the [1.0.0 JAR](https://github.com/paveljee/dryscala/releases/tag/v1.0.0). The old JAR is optional. Its digest is recorded with the results.

```bash
python3 tools/benchmark.py --scan --methods-only > methods.json
python3 tools/benchmark.py --scan --plugin /path/to/dryscala-1.0.0.jar > v1.json
```

The v1 and v2 counts refer to diagnostics actually emitted by the compiler. For example, 1.0.0 flagged repeated compiler-generated defaults in sttp. The new default skips those methods. Version 2 filters some trivial bodies and fixes hidden diagnostics across source spans. A change in count alone cannot establish an improvement in precision.

We used Linux x86-64 with an AMD EPYC 9V74 guest and Temurin JDK 21. Each invocation starts a new JVM with three active processors and a 2 GiB heap limit, uses a fresh output directory and runs the Scala 3.3.7 compiler directly. The baseline and plugin runs receive the same source list, dependencies and compiler settings. The plugin runs require DryScala, enable status reporting and use the default literal policy in warning mode. sttp also needs `-Ykind-projector` and one Java source for type information. The line counts cover physical Scala lines, including comments and blanks.

We discarded one warm-up pair per module. In the four timed pairs the baseline went first twice and DryScala went first twice, in alternating order. Wall time includes JVM startup, compilation and diagnostic output. Timings exclude downloads, extraction and setup. Each enabled run had to confirm the full Scala file count and reproduce the same ordered diagnostics. Each baseline had to compile without the plugin.

The recorded run used two concurrent groups of processes pinned to disjoint CPU sets. Cats, PureConfig, Paiges and MUnit ran sequentially on CPUs 0–2. sttp, Jawn, scopt and TASTy ran sequentially on CPUs 3–5. Local test work used CPUs 6–8. Memory, disk and the underlying host were shared. The command above runs serially by default. Expect timing differences across hosts.
