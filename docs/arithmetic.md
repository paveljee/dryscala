# Why the two formulas match

In [Arithmetic.scala](../examples/arithmetic/Arithmetic.scala), subtracting `n` from `n * (n + 1L)` leaves `n * n`. The identity holds modulo 2⁶⁴ even when individual operations wrap. The third function is more interesting. Its polynomial has nonzero coefficients in the ordinary power basis, yet every input produces zero modulo 2³².

## What the compiler computes

[Algebra.scala](../src/main/scala/dryscala/Algebra.scala) translates supported typed expressions into a fixed-width calculation. It binds parameters by position, so reversing the inputs of a subtraction changes its meaning. It checks the selected primitive operators and requires one width throughout. Direct references to Scala’s numeric limits are resolved by companion symbol. A field called `MinValue` on some other object cannot stand in for it.

[Math.scala](../src/main/scala/dryscala/Math.scala) rewrites the calculation in falling factorials. For order k, the basis term is the product of k consecutive integers ending at x. That product is divisible by k factorial. Each factor of two already present lets the algorithm discard one bit from the coefficient for that term. With several variables, the exponents of two add across the factors.

For `mystery`, the term is the falling factorial of order two, `x * (x - 1)`. Its coefficient −2³¹ reduces to zero modulo 2³¹. There are no other terms. That is why the answer holds for every 32-bit input.

The plugin compares the remaining coefficients together with the width, arity and variable positions. It also recognizes a narrower set of comparisons. Signed ordering cannot in general be reduced to the sign of a wrapped subtraction.

## Limits and evidence

The proof covers a bounded fragment of pure, uniform-width `Int` or `Long` arithmetic, including addition, subtraction, multiplication, negation and supported local bindings. Unsupported operations, mixed widths, effects and work limits can prevent a proof. A clean run cannot rule out every duplicate. A matching result cannot establish that two business rules should evolve together.

[MathCheck.scala](../src/test/scala/MathCheck.scala) compares the normalizer to independent BigInt evaluation on 4,216 truth tables at widths 1–4 and checks selected 32- and 64-bit boundaries. Those small-width cases exhaust their input domains. The production compiler uses algebra, without enumerating all 32- or 64-bit inputs.

The [compiler tests](../tools/check.py) run the introductory example and check that shadowed companions and effectful qualifiers do not produce proofs. Run `./dev test` locally.
