# What did DryScala find in AI-written Scala?

**We saw more reuse opportunities in the new sample.** We found 34 locations worth reviewing in 19,482 lines across six new projects. In the [original eight modules](benchmarks.md) we found 7 in 27,991 lines. One older version of Scalex contributed 21 of the new candidates. Removing it leaves 13 in 16,822 lines.

The narrower comparison is less dramatic. In the three projects that explicitly use the term *vibe coding*, we found **4 candidates in 7,186 lines**, or 0.56 per thousand. The four historical libraries yielded 0.48 per thousand. Four locations are too few to establish a difference in code quality.

## Comparison

We reran all eight original modules with DryScala 2.1.0. Source counts and all 66 ordered diagnostics matched the 2.0.0 record exactly. Detection rules are unchanged. A candidate is a **reported location** where a specific reuse decision seems worth reviewing. Several locations can call for one change.

| Source group | Scala lines | Findings | Candidates | Candidates per 1,000 lines |
|---|---:|---:|---:|---:|
| Original · four historical libraries | 12,384 | 19 | 6 | 0.48 |
| Original · three libraries with AI credits | 14,226 | 4 | 1 | 0.07 |
| Original · TASTy serialization stress test | 1,381 | 43 | 0 | 0.00 |
| **Original eight** | **27,991** | **66** | **7** | **0.25** |
| New · three self-described vibe-coded projects | 7,186 | 7 | 4 | 0.56 |
| New · two agent-written applications | 9,771 | 65 | 27 | 2.76 |
| New · one reviewed AI port | 2,525 | 6 | 3 | 1.19 |
| **New six** | **19,482** | **78** | **34** | **1.75** |

Two projects dominate the raw totals in opposite ways. Without TASTy the original review yield rises from 7/66 to 7/23. Without Scalex the new yield is 13/30. The sample mixes apps, libraries, different module sizes and several development eras. It cannot tell us whether AI caused duplication or how much duplication went undetected.

### Did the developer bypass an existing helper?

The closest rule to that question, `DRY211`, found **two useful matches in each sample**. The growth came mainly from repeated bodies. Many of these suggest extracting something new. If the goal is to recommend a specific function already available to call, the larger candidate count overstates the improvement.

| Rule | Original candidates / reports | New candidates / reports |
|---|---:|---:|
| `DRY211` · expression matching an existing method | 2/9 | 2/3 |
| `DRY201` · matching typed bodies, including lambdas | 5/12 | 26/57 |
| `DRY101` · literal matching a named value | 0/41 | 2/5 |
| `DRY104` · duplicate constant | 0/4 | 4/13 |

The new `DRY211` matches worth reviewing are Scalex's symbol lookup and SGE's node lookup. The third, in SSBudget, would couple unrelated financial operations. Some `DRY201` reports also point directly to a named method, as in SGE's array growth policy.

## Who wrote what?

We looked for explicit project-wide disclosures in GitHub READMEs and maintainer posts. A model configuration file, a project using AI as a feature or a few credited commits were insufficient. We prioritized the disclosure over stars. This is a convenience sample of unchanged production roots that compile under Scala 3.3.7. We did not grade the developers or assume the code was poor.

Stars are GitHub observations on 16 December 2026. **Files** gives sampled Scala files over all `.scala` files at the pinned revision, including tests in the denominator. Links in the first column go to the sampled snapshots. The last column gives the primary GitHub author in up to 100 commits ending at each pin. A single account is evidence of concentrated authorship. It cannot establish sole maintainership or a generated-line percentage.

| Project | Stars | Files | Measured scope and primary evidence | Primary account |
|---|---:|---:|---|---|
| [SSBudget](https://github.com/Krever/ssbudget/tree/cb25032e90444d983b776ddbc165844acc21e735) | 10 | 36/255 | Shared production module. The [README](https://github.com/Krever/ssbudget/blob/cb25032e90444d983b776ddbc165844acc21e735/README.md#L27-L31) describes the whole app as 100% vibe-coded with Claude Code. | Krever 100/100 |
| [jig](https://github.com/lbialy/jig/tree/3d25d6172a3abdf857f2118db74bc10f3afa323b) | 4 | 11/15 | All root production Scala files including directives. The [author](https://github.com/lbialy/jig/blob/3d25d6172a3abdf857f2118db74bc10f3afa323b/README.md#L260-L263) calls the library a vibe-coding demonstration. | lbialy 23/23 |
| [Stretto](https://github.com/clawdano/stretto/tree/004e68de5797e17d8a9732cfcd01da036b9edd1a) | 2 | 23/110 | Core, KES, ledger and consensus. The [project](https://github.com/clawdano/stretto/blob/004e68de5797e17d8a9732cfcd01da036b9edd1a/README.md#vibe-coded) uses the label and describes Claude assistance. All 62 commit messages credit Claude. No generation percentage was claimed. | clawdano 62/62 |
| [Scalex](https://github.com/nguyenyou/scalex/tree/9208dba9ac31f3ac7cebddefa5510bfcf29226f5) | 113 | 1/2 | The entire production file at this revision. The [owner](https://github.com/nguyenyou/scalex/issues/148) describes agent-written and agent-maintained code. All 77 commits through the pin credit Claude. | nguyenyou 77/77 |
| [Expense Tracker](https://github.com/AlexITC/expense-tracker/tree/4e62016de7223d1331bba9301358bedcbe8e85e0) | 5 | 169/867 | Common and API shared production roots. The [maintainer](https://github.com/AlexITC/expense-tracker/blob/4e62016de7223d1331bba9301358bedcbe8e85e0/README.md#L16-L20) describes directing AI and reviewing its work. | AlexITC 100/100 |
| [SGE](https://github.com/kubuszok/sge/tree/bb9c561cfa8350b4d55b3e7b48484a10b9280bad) | 12 | 25/1,221 | [Graphs](https://github.com/kubuszok/sge/commit/261e7cbf64fd762b581d89254c02788234b418ec). The [maintainer](https://github.com/kubuszok/sge/blob/bb9c561cfa8350b4d55b3e7b48484a10b9280bad/README.md#ai-assisted-development) reports a primarily AI-generated Java port with human review, tests and audit. | MateuszKubuszok 85/100, scala-steward 15/100 |

Scalex needs a date caveat. Recent code uses named tuples that our compiler rejects. We chose the parent of the [named-tuple change](https://github.com/nguyenyou/scalex/commit/5442ece79043501f25dbb9a5234a3c281e50b970), 16 March 2026, one day before the owner's statement. Its single-file structure puts the entire application inside one comparison scope. Star counts reflect the repository at sampling time. The findings describe that earlier revision.

## Measured results

Each row is one compiler invocation per configuration per trial. We compiled dependencies separately. Times are medians in seconds. Methods only includes arithmetic checks. The last column counts all default findings judged worth reviewing.

| Module | Files | Lines | Plain s | With plugin s | Change | Findings | Methods only | Candidates |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ssbudget | 36 | 3,561 | 43.42 | 42.52 | -2.1% | 2 | 1 | 0 |
| jig | 11 | 1,397 | 8.43 | 8.46 | +0.4% | 2 | 2 | 2 |
| stretto-core | 9 | 610 | 6.91 | 6.59 | -4.7% | 0 | 0 | 0 |
| stretto-kes | 1 | 209 | 3.88 | 3.68 | -5.2% | 0 | 0 | 0 |
| stretto-ledger | 6 | 620 | 5.88 | 5.81 | -1.2% | 0 | 0 | 0 |
| stretto-consensus | 7 | 789 | 5.56 | 5.70 | +2.5% | 3 | 0 | 2 |
| scalex | 1 | 2,660 | 9.52 | 9.47 | -0.5% | 48 | 48 | 21 |
| expense-common | 18 | 366 | 5.02 | 4.96 | -1.1% | 3 | 0 | 0 |
| expense-api | 151 | 6,745 | 53.27 | 54.00 | +1.4% | 14 | 3 | 6 |
| sge-graphs | 25 | 2,525 | 5.31 | 5.75 | +8.4% | 6 | 6 | 3 |
| **Total** | 265 | 19,482 | 147.21 | 146.96 | -0.2% | 78 | 60 | 34 |

Across the new sample, `--methods-only` kept **28 candidates in 60 reports**. It dropped 12 unhelpful literal matches and **6 plausible ones**, unlike the original run where it kept all 7 candidates. Start with method checks for a smaller queue. Check literals too when reviewing business rules, units or protocol defaults. Neither sample produced a polynomial equivalence or constant-result diagnostic.

## What warranted review?

OpenAI Codex reviewed the reported sites and their targets using the [original rubric](benchmarks.md#what-counted-as-useful). These are judgments about reuse, with no upstream approval implied. A location can expose repeated logic or point to an existing helper. The latter is the stronger result for someone who wants a direct replacement. A matching calculation alone cannot establish domain intent.

### Scalex accounts for 48 reports

The [single source file](https://github.com/nguyenyou/scalex/blob/9208dba9ac31f3ac7cebddefa5510bfcf29226f5/scalex.scala) produced 47 anonymous-function matches and one embedded lookup. Counting 48 duplicate functions would be misleading.

- **One existing helper.** [Line 1311](https://github.com/nguyenyou/scalex/blob/9208dba9ac31f3ac7cebddefa5510bfcf29226f5/scalex.scala#L1311) repeats the case-insensitive lookup in [findDefinition](https://github.com/nguyenyou/scalex/blob/9208dba9ac31f3ac7cebddefa5510bfcf29226f5/scalex.scala#L1156-L1157). At this revision the expression could read `findDefinition(name).map(_.packageName).toSet`. Check dispatch first.
- **Twenty other review sites.** Four format type suffixes (221, 284, 291, 299), one repeats package extraction (787), four write or read indexed strings (922, 927, 983, 989), eight quote JSON strings (1424, 1429, 1434, 1765, 1778, 1943, 2011, 2290), two encode optional relative paths (2326, 2331), and one repeats the verbose member printer (1919).
- **Twenty-seven excluded.** Twelve hint at broader repetition in test filtering, formatter choice and type selection (1592, 1625, 1730, 1794, 1834, 1835, 1846, 1865, 1934, 2050, 2062, 2264). We excluded these narrow callbacks because the larger policies require context beyond the matched body. Including them would raise the Scalex count from 21 to 33. The remaining 15 callbacks already delegate to common code or repeat small display adapters.

We checked the historical findings against a [later upstream change](https://github.com/nguyenyou/scalex/commit/1040c582abf55019bb8f765f6dec8c8db8e5dec8). In June, Scalex actually consolidated annotation and alias formatting into JSON helpers, including `jStrArr` and `jOpt`. The old expressions at 1424, 1429 and 1434 are concrete examples of work the maintainers later chose to share. The change predates this benchmark. There is no evidence they used DryScala.

### Other five projects

- **SSBudget · 0/2.** `BankingDto.scala` line 77 gives month and category filters the same wire value. `CategoryBudgetType.scala` line 77 adds spending to a running total. The proposed savings helper also adds two numbers but means something different.
- **jig · 2/2.** [package.scala](https://github.com/lbialy/jig/blob/3d25d6172a3abdf857f2118db74bc10f3afa323b/package.scala#L30-L53) lines 41 and 49 repeat the conversion at 33. The loading paths could both delegate to `read.config` after a successful load. Two reports suggest one change.
- **Stretto · 2/3.** [ChainSelection.scala](https://github.com/clawdano/stretto/blob/004e68de5797e17d8a9732cfcd01da036b9edd1a/modules/consensus/src/main/scala/stretto/consensus/ChainSelection.scala#L60-L79) lines 67 and 78 default to 2160. Both comments identify the mainnet security parameter already named `ConsensusState.MainnetK`. The equal values for KES evolution and the stability window at `HeaderValidation.scala` line 28 have different meanings.
- **Expense Tracker · 6/17.** [ImportRuleMatcher.scala](https://github.com/AlexITC/expense-tracker/blob/4e62016de7223d1331bba9301358bedcbe8e85e0/lib/api/shared/src/main/scala/net/wiringbits/api/utils/ImportRuleMatcher.scala#L28-L30) lines 29–30 and `SubscriptionValidator.scala` lines 9–10 repeat the integer and fraction limits for the same database format, `NUMERIC(12,2)`. Consider a shared money constraint if these columns evolve together. `DateAmountMatcher.scala` line 79 repeats an indexed date conversion and `SubscriptionReconciler.scala` line 241 repeats a payment tie-break order. Other hits link independent field limits, unrelated uses of 2 or wrappers that already share validation.
- **SGE · 3/6.** [InternalArray.scala](https://github.com/kubuszok/sge/blob/bb9c561cfa8350b4d55b3e7b48484a10b9280bad/sge-extension/graphs/src/main/scala/sge/graphs/internal/InternalArray.scala#L108-L118) line 114 repeats the capacity check and growth policy in `resize`. `Graph.scala` lines 92 and 159 could reuse `getNode` and `removeEdge` after checking dispatch. The remaining adapters already read shared size state.

## Reproduce

Use Python 3.9+, JDK 21 on PATH and this release's bundled JAR or `./dev build`. Run from the source root.

```bash
python3 tools/benchmark.py --suite all --prepare
python3 tools/benchmark.py --suite all --scan --verify > findings.json
python3 tools/benchmark.py --suite disclosed --scan --methods-only --verify > methods.json
python3 tools/benchmark.py --suite disclosed --verify > timed.json
```

Only preparation downloads inputs. Archive `$DRYSCALA_HOME/benchmark` (by default `.dryscala-local/benchmark`) for offline reuse. Omit `--suite` for the original eight or use `--module scalex` for one module. Verification compares file and line counts and every diagnostic in order. It does not grade timings or decide which findings are useful.

The [raw data](disclosed-runs.md) records every measured pair, diagnostic, version, plugin digest and review location. The [source list](../tools/samples.py) pins GitHub archives and external dependencies by SHA-256. We checked the sampled source bytes against GitHub blob IDs. No third-party source archives are bundled.

We used the [original timing protocol](benchmarks.md#reproduce) on Linux x86-64, JDK 21 and Scala 3.3.7. Physical line counts include comments and blanks. We compiled each selected root unmodified, preserving module boundaries and supplying the dependencies needed for compilation. Upstream compiler versions and build flags differ. We did not run upstream build scripts, applications or tests. During exploration, pooling Expense Tracker’s two modules produced 23 reports, nine of which suggested dependencies from Common back to API. Separate compilations produced 17 reports. Only the separate results enter the tables. Dependency compilation is outside the timer. A warm-up pair preceded four alternating plain and instrumented pairs on fresh JVMs. SSBudget and jig ran on CPUs 0–2, Expense Tracker and SGE on 3–5, Stretto and Scalex on 6–8. Other work shared the host. Totals sum module medians. Small positive or negative differences can be noise.
