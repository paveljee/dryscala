package dryscala

import scala.collection.mutable
import dryscala.Ring.*

/** Small-ring oracle evaluates every input independently of the factorial basis. */
object MathCheck {
  private val x = Param(0)
  private val y = Param(1)
  private val zero = Lit(0L)

  private def evaluate(e: Expr, i: Int, j: Int): BigInt = e match {
    case Lit(n) => BigInt(n)
    case Param(0) => BigInt(i)
    case Param(1) => BigInt(j)
    case Param(k) => throw new IllegalArgumentException("Unexpected index " + k)
    case Add(a, b) => evaluate(a, i, j) + evaluate(b, i, j)
    case Sub(a, b) => evaluate(a, i, j) - evaluate(b, i, j)
    case Mul(a, b) => evaluate(a, i, j) * evaluate(b, i, j)
    case Neg(a) => -evaluate(a, i, j)
  }

  private def expressions: Vector[Expr] = {
    val atoms = Vector[Expr](x, y, zero, Lit(1L), Lit(-1L), Lit(2L), Lit(Long.MinValue))
    val templates = for (a <- atoms; b <- atoms; op <- Vector[Expr](Add(a, b), Sub(a, b), Mul(a, b))) yield op
    val random = new scala.util.Random(123456789L)
    val composites = Vector.fill(300) {
      def next(): Expr = templates(random.nextInt(templates.size))
      val a = next()
      val b = next()
      val c = next()
      Vector(Mul(a, Add(b, c)), Add(Mul(a, b), Mul(a, c)), Sub(Mul(b, a), Neg(c)))
    }
    atoms ++ templates ++ composites.flatten
  }

  private def exhaustive(inputs: Vector[Expr], width: Int): Unit = {
    val modulus = 1 << width
    val keys = mutable.Map.empty[Vector[Int], String]
    val tables = mutable.Map.empty[String, Vector[Int]]
    for (e <- inputs) {
      val table = (for (i <- 0 until modulus; j <- 0 until modulus)
        yield evaluate(e, i, j).mod(BigInt(modulus)).toInt).toVector
      val summary = describe(e, width, 2).getOrElse(sys.error("Unexpected budget limit"))
      require(keys.getOrElseUpdate(table, summary.key) == summary.key, "Missed equality")
      require(tables.getOrElseUpdate(summary.key, table) == table, "False equality")
      val n = table.head
      val signed = if (n >= modulus / 2) n - modulus else n
      val expected = Option.when(table.forall(_ == n))(signed.toLong)
      require(summary.constant == expected, "Wrong constant")
    }
  }

  private def falling(e: Expr, n: Int): Expr =
    (0 until n).foldLeft[Expr](Lit(1L))((a, k) => Mul(a, Sub(e, Lit(k.toLong))))

  private def boundaries(width: Int, cutoff: Int): Unit = {
    def canonical(e: Expr): String = key(e, width, 2).get
    def value(e: Expr): Long = constant(e, width, 2).get
    val min = 1L << (width - 1)
    val signedMin = if (width == 32) Int.MinValue.toLong else Long.MinValue
    require(value(Add(Lit(min - 1), Lit(1))) == signedMin)
    require(value(Neg(Lit(min))) == signedMin)
    require(canonical(x) != canonical(y))
    require(canonical(falling(x, cutoff - 1)) != canonical(zero))
    require(value(falling(x, cutoff)) == 0L)
    require(value(Mul(Lit(min), Sub(Mul(x, x), x))) == 0L)
    require(canonical(Mul(x, Sub(y, x))) == canonical(Sub(Mul(y, x), Mul(x, x))))
    require(canonical(Add(x, Sub(y, x))) == canonical(y))
    require(canonical(Add(x, y)) != canonical(Sub(x, y)))
  }

  def main(args: Array[String]): Unit = {
    val cases = expressions
    for (w <- 1 to 4) exhaustive(cases, w)
    boundaries(32, 34)
    boundaries(64, 66)
    require(constant(Lit(1L << 32), 32, 0).contains(0L))
    require(constant(Mul(falling(x, 34), falling(y, 34)), 64, 2).contains(0L))
    require(key(x, 32, 1).get != key(x, 64, 1).get)
    require(key(x, 32, 1).get != key(x, 32, 2).get)
    require(key(x, 0, 1).isEmpty && key(x, 65, 1).isEmpty)
    require(key(x, 32, -1).isEmpty && key(x, 32, 257).isEmpty)
    require(key(y, 32, 1).isEmpty && key(Param(-1), 32, 1).isEmpty)
    val deep = (1 to 10000).foldLeft[Expr](x)((e, _) => Neg(e))
    val wide = (0 until 20).foldLeft[Expr](Lit(1))((e, k) => Mul(e, Add(Param(k), Lit(1))))
    require(key(deep, 64, 1).isEmpty && key(wide, 64, 20).isEmpty)
    println(s"Ring passed ${4 * cases.size} exhaustive truth tables and 32/64-bit boundary tests")
  }
}
