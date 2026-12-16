# DryScala

[![CI](https://github.com/paveljee/dryscala/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/paveljee/dryscala/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/paveljee/dryscala)](https://github.com/paveljee/dryscala/releases/latest)
[![Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

**DRY means Don’t Repeat Yourself.** When a rule changes, you want one place to change it. DryScala is a Scala 3.3.7 compiler plugin that can spot a second implementation even when the formulas look different.

```scala
def square(x: Long) = x * x
def expanded(n: Long) = n * (n + 1L) - n
def mystery(x: Int) = Int.MinValue * (x * x - x)
```

Compiling [Arithmetic.scala](examples/arithmetic/Arithmetic.scala) produces these messages.

```text
[DRY301] Same wrapped arithmetic result as square (Arithmetic.scala:1:5) for all inputs in parameter order.
[DRY305] Result always equals 0 under fixed-width arithmetic.
```

Why zero? `x * (x - 1)` is even. Multiplying it by −2³¹ gives a multiple of 2³², which wraps to zero in an `Int`. DryScala [normalizes supported integer polynomials](docs/arithmetic.md) to prove results for every input, including overflow.

It also compares typed method bodies, finds existing helpers inside larger expressions and flags literals matching named constants. You decide which matches represent the same rule. A timeout and a retry count can both be 3 and still need to change independently.

## Why Scala?

An AI assistant can write a correct function while missing a helper outside its context. [Synthesia’s engineers encountered this repeatedly](https://spectrum.ieee.org/ai-code-review-software-engineers). We wanted a repeatable check in the build, whoever wrote the change.

A Scala 3 [compiler plugin](https://docs.scala-lang.org/scala3/reference/changed-features/compiler-plugins.html) can run just after type checking. At that point DryScala knows which declaration each name refers to and whether `*` means 32-bit multiplication, 64-bit multiplication or a user-defined operation. It can issue a warning or stop the build without a compiler fork or a separate solver.

We like Scala 3’s [indentation syntax](https://docs.scala-lang.org/scala3/reference/other-new-features/indentation.html), especially coming from Python. The same language targets the JVM, [native binaries](https://scala-native.org/) and [JavaScript](https://www.scala-js.org/). Its ecosystem spans [HTTP servers](https://http4s.org/), [production data pipelines at Spotify](https://engineering.atspotify.com/2017/10/big-data-processing-at-spotify-the-road-to-scio-part-2) and [browser UIs](https://laminar.dev/).

DryScala uses compiler internals and pins Scala 3.3.7. We test JVM and Native builds. Scala.js integration is untested.

Our bet is that AI assistance can also make a new language easier to try. If you’re coming from Python, TypeScript or Go and Scala fits your deployment needs, try one small module and see whether these checks earn their place in your build.

## Try it

Extract the [drop-in archive](https://github.com/paveljee/dryscala/releases/latest) outside your project. With Scala CLI on PATH, run from the project root.

```bash
dry="$HOME/Downloads/dryscala-dropin/bin/dryscala"
"$dry" warn --methods-only .
"$dry" warn .
"$dry" check .
```

Start with method and arithmetic checks. The second command includes literals. The third makes findings block compilation. Stop invoking the launcher to detach it. It selects Scala 3.3.7 and Java 21. Comparisons are limited to the current compilation.

[Setup, individual exceptions, JVM and Native builds](docs/usage.md) · [Original benchmark](docs/benchmarks.md) · [AI-written projects](docs/disclosed.md)

We judged 7 of 66 findings worth reviewing in eight established modules and 34 of 78 in six projects with substantial AI authorship. One earlier Scalex revision accounted for 21 of those 34. Its maintainers later consolidated several of the JSON patterns DryScala flagged. The [comparison](docs/disclosed.md) separates repeated code from decisions about reuse.

## Develop

Fork, clone and enter the repository. Both paths need Bash and Python 3.9+. Native tests also need Clang and the platform SDK.

| With mise | Without mise |
|---|---|
| `mise install` then `mise run test` | Put Scala CLI 1.19.0 on PATH and run `./dev test` |
| `mise run ci` | `./dev ci --native` |
| `mise exec -- ./dev freeze --with-mise` | `./dev freeze` |

We prioritize local builds, offline use and reproducible archives. Compilation runs with the server disabled. Warm the cache once, then use `./dev --offline build`. The freeze commands [archive the tools and dependencies](docs/offline.md) for the current OS and architecture. The mise option includes mise 2026.10.4 itself.

## Maintenance

[@paveljee](https://github.com/paveljee) is the responsible human maintainer and approves releases. OpenAI Codex (GPT-6) handles maintenance work at the maintainer’s direction, including implementation, tests and documentation.

[Contributing](CONTRIBUTING.md) · [Release guide](docs/publishing.md) · [Security](SECURITY.md) · [Apache-2.0](LICENSE)
