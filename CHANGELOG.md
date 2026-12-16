# Changelog

## [1.0.0]

First public release of DryScala for Scala 3.3.7 and Java 21.

- Compare typed function bodies, embedded expressions and named constants in a compilation.
- Detect equivalent polynomials in a supported subset of fixed-width Int and Long arithmetic.
- Check a Scala CLI project without editing it, or load the compiler plugin directly.
- Build from source with mise or Scala CLI. Preserve a private offline toolchain for repeat builds.

The public plugin ID is `dryscala`. All diagnostic identifiers begin with `DRY`. To move from a private prototype, remove its compiler flags before enabling this plugin.
