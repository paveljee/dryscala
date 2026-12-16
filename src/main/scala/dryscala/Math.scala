package dryscala

import scala.collection.mutable
import scala.util.control.ControlThrowable

/** Modular polynomial arithmetic on bound Scala expressions.
  * The caller must establish pure arithmetic at a single fixed width.
  * A parameter index is its position in the method signature.
  */
object Ring {
  sealed trait Expr
  final case class Param(index: Int) extends Expr
  final case class Lit(value: Long) extends Expr
  final case class Add(a: Expr, b: Expr) extends Expr
  final case class Sub(a: Expr, b: Expr) extends Expr
  final case class Mul(a: Expr, b: Expr) extends Expr
  final case class Neg(a: Expr) extends Expr

  final case class Summary(key: String, constant: Option[Long])

  def key(e: Expr, width: Int, arity: Int): Option[String] =
    describe(e, width, arity).map(_.key)

  /** The signed two's-complement result, when provably independent of all arguments. */
  def constant(e: Expr, width: Int, arity: Int): Option[Long] =
    describe(e, width, arity).flatMap(_.constant)

  /** None means that this attempt established nothing. Do not compare two Nones. */
  def describe(e: Expr, width: Int, arity: Int): Option[Summary] =
    if (width < 1 || width > WordBits || arity < 0 || arity > MaxParameters) None
    else {
      try Some(new Evaluation(width, arity).run(e))
      catch { case Declined => None }
    }

  private object Declined extends ControlThrowable
  private val WordBits = java.lang.Long.SIZE
  private val MaxTerms = 4096
  private val MaxWork = 1000000
  private val MaxParameters = 256
  private val MaxDepth = 256
  private val MaxNodes = 8192
  private val HexDigits = WordBits / 4
  private val ZeroPadding = "0" * HexDigits

  private type Terms = mutable.LinkedHashMap[String, Long]
  private def mask(bits: Int): Long = -1L >>> (WordBits - bits)
  private def valuation(k: Int): Int = k - java.lang.Integer.bitCount(k)

  // v2(66!) = 64. Orders greater than 65 disappear for all supported widths.
  private val choose = {
    val table = Array.ofDim[Long](66, 66)
    for (n <- table.indices) {
      table(n)(0) = 1L
      table(n)(n) = 1L
      for (k <- 1 until n) table(n)(k) = table(n - 1)(k - 1) + table(n - 1)(k)
    }
    table
  }

  /** Each order vector represents a product of falling factorials (x_i)_(k_i).
    * The product is always divisible by 2^s, s = sum v2(k_i!). Reduce its
    * coefficient modulo 2^(width-s), dropping terms with s >= width.
    * To see uniqueness, evaluate a nonzero reduced difference at the order
    * vector of a term of least total degree. Every other term vanishes there.
    * Arithmetic on Long wraps modulo 2^64, a multiple of every target modulus.
    */
  private final class Evaluation(width: Int, arity: Int) {
    private val zero = new String(new Array[Char](arity))
    private var work = MaxWork
    private var nodes = MaxNodes

    private def spend(cost: Int): Unit = {
      work -= cost
      if (work < 0) throw Declined
    }

    private def evaluate(e: Expr, depth: Int): Terms = {
      nodes -= 1
      if (depth > MaxDepth || nodes < 0) throw Declined
      e match {
        case Param(i) =>
          if (i < 0 || i >= arity) throw Declined
          val order = zero.toCharArray
          order(i) = 1.toChar
          mutable.LinkedHashMap(new String(order) -> 1L)
        case Lit(n) =>
          val value = n & mask(width)
          if (value == 0L) mutable.LinkedHashMap.empty
          else mutable.LinkedHashMap(zero -> value)
        case Add(a, b) => sum(evaluate(a, depth + 1), evaluate(b, depth + 1), false)
        case Sub(a, b) => sum(evaluate(a, depth + 1), evaluate(b, depth + 1), true)
        case Neg(a) => sum(mutable.LinkedHashMap.empty, evaluate(a, depth + 1), true)
        case Mul(a, b) => product(evaluate(a, depth + 1), evaluate(b, depth + 1))
      }
    }

    private def accumulate(out: Terms, order: String, delta: Long, bits: Int): Unit = {
      val updated = (out.getOrElse(order, 0L) + delta) & mask(bits)
      if (updated == 0L) out.remove(order)
      else out(order) = updated
      if (out.size > MaxTerms) throw Declined
    }

    // Each recursive result is owned by its caller, so the left map can be reused.
    private def sum(left: Terms, right: Terms, subtract: Boolean): Terms = {
      spend(right.size * (arity + 1))
      for ((order, coefficient) <- right) {
        var bits = width
        for (k <- order) bits -= valuation(k.toInt)
        accumulate(left, order, if (subtract) -coefficient else coefficient, bits)
      }
      left
    }

    private def product(a: Terms, b: Terms): Terms = {
      val out = mutable.LinkedHashMap.empty[String, Long]
      val term = new Array[Char](arity)
      for ((x, cx) <- a; (y, cy) <- b)
        expand(out, x, y, cx * cy, term, 0, width)
      out
    }

    // (x)_a (x)_b = sum_j binom(a,j) (b)_j (x)_(a+b-j).
    private def expand(out: Terms, x: String, y: String, coefficient: Long,
                       term: Array[Char], index: Int, bits: Int): Unit = {
      spend(1)
      if ((coefficient & mask(bits)) == 0L) return
      if (index == arity) {
        spend(arity)
        accumulate(out, new String(term), coefficient, bits)
        return
      }
      val a = x(index).toInt
      val b = y(index).toInt
      val limit = math.min(a, b)
      spend(limit + 1)
      var falling = 1L
      var j = 0
      while (j <= limit) {
        val degree = a + b - j
        val left = bits - valuation(degree)
        if (left > 0) {
          term(index) = degree.toChar
          expand(out, x, y, coefficient * choose(a)(j) * falling, term, index + 1, left)
        }
        falling *= (b - j).toLong
        j += 1
      }
    }

    def run(e: Expr): Summary = {
      val terms = evaluate(e, 0)
      val constant =
        if (terms.isEmpty) Some(0L)
        else if (terms.size == 1 && terms.contains(zero)) {
          val shift = WordBits - width
          Some((terms(zero) << shift) >> shift)
        } else None

      // Each record has arity printable orders followed by 16 hexadecimal digits.
      // Preserve unused positions. f(x,y) = x and g(x,y) = y must stay distinct.
      val key = new StringBuilder
      key.append(width).append('/').append(arity).append('/')
      for (order <- terms.keysIterator.toVector.sorted) {
        for (k <- order) key.append(('!' + k.toInt).toChar)
        val hex = java.lang.Long.toHexString(terms(order))
        key.append(ZeroPadding.substring(hex.length)).append(hex)
      }
      Summary(key.toString, constant)
    }
  }
}
