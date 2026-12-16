# DryScala

[![CI](https://github.com/paveljee/dryscala/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/paveljee/dryscala/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/paveljee/dryscala)](https://github.com/paveljee/dryscala/releases/latest)
[![Apache 2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

A Scala 3.3.7 compiler plugin that points you to code you may already have. It checks typed method bodies, calculations inside larger expressions and literals matching named values.

```scala
def subtotal(price: Int, qty: Int) = price * qty
def bill(p: Int, q: Int, shipping: Int) = p * q + shipping
```

`DRY211` points to `p * q` and suggests reviewing `subtotal(p, q)`. You decide whether the shared meaning warrants reuse. A clean build cannot rule out every duplicate.

AI assistants can miss existing helpers. [Aaron Mok reports in IEEE Spectrum](https://spectrum.ieee.org/ai-code-review-software-engineers) that Synthesia engineers found as many as ten versions of one function. DryScala checks the same rules regardless of who wrote the code.

## Use it

Extract the **drop-in** from the [latest release](https://github.com/paveljee/dryscala/releases/latest) outside your project. From your application root with Scala CLI on PATH, run

```bash
dry="$HOME/Downloads/dryscala-dropin/bin/dryscala"
"$dry" warn .
"$dry" check .
```

Use `warn` for review and `check` to block builds. Stop invoking the wrapper to detach it. It selects Scala 3.3.7 and Java 21. [JVM, Native, mise, direct compiler integration and diagnostic limits](docs/usage.md).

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
