package dryscala

import dotty.tools.dotc.ast.tpd
import dotty.tools.dotc.core.Contexts.Context
import dotty.tools.dotc.core.Flags.*
import dotty.tools.dotc.core.Symbols.*
import dotty.tools.dotc.core.Types.{ExprType, Type}
import scala.collection.mutable
import scala.util.control.ControlThrowable

/** Translate a closed, pure fragment of the typed Scala tree to Ring.
  * References are resolved by symbol identity. Every input is a strict value
  * in the given slot order. Any unsupported subtree declines the entire proof.
  */
object Algebra {
  private object Unsupported extends ControlThrowable
  private val MaxDepth = 256
  private val MaxNodes = 8192
  private val MaxInputs = 256

  def analyze(tree: tpd.Tree, params: List[Symbol])(using Context): Option[Ring.Summary] =
    if (tree.isEmpty || params.lengthCompare(MaxInputs) > 0) None
    else {
      try Some(new Translation(params).translate(tree))
      catch { case Unsupported => None }
    }

  private final class Translation(params: List[Symbol])(using Context) {
    import Ring.*

    private val bindings = mutable.Map.empty[Symbol, Expr]
    private var width = 0
    private var remaining = MaxNodes
    private val arity = params.size

    private def visit(depth: Int): Unit = {
      remaining -= 1
      if (depth > MaxDepth || remaining < 0) throw Unsupported
    }

    // Reject promotions at every intermediate node, including those inside a
    // comparison. A 32-bit multiplication can overflow before it is widened.
    private def numeric(tp: Type): Unit = {
      val cls = tp.widenDealias.typeSymbol
      val bits =
        if (cls == defn.IntClass) java.lang.Integer.SIZE
        else if (cls == defn.LongClass) java.lang.Long.SIZE
        else throw Unsupported
      if (width != 0 && width != bits) throw Unsupported
      width = bits
    }

    private def bind(sym: Symbol, expr: Expr): Unit = {
      if (!sym.exists || !sym.isTerm || !sym.owner.isTerm || bindings.contains(sym) ||
          sym.isOneOf(Mutable | Method | Lazy | Inline | Erased | ParamAccessor | ModuleVal) ||
          sym.info.isInstanceOf[ExprType]) throw Unsupported
      numeric(sym.info)
      bindings(sym) = expr
    }

    private def locals(stats: List[tpd.Tree], depth: Int): Unit =
      stats.foreach {
        case v: tpd.ValDef if !v.rhs.isEmpty =>
          visit(depth)
          bind(v.symbol, number(v.rhs, depth + 1))
        case _ => throw Unsupported
      }

    private def primitive(s: tpd.Select): String = {
      val op = s.symbol
      if (!op.exists || !op.is(Method) ||
          (op.owner != defn.IntClass && op.owner != defn.LongClass)) throw Unsupported
      numeric(s.qualifier.tpe)
      op.name.toString
    }

    // Require the real companion on a direct package path. Never treat an
    // effectful expression returning Int.type, or a same-named field, as pure.
    private def directModule(t: tpd.Tree): Boolean = t match {
      case _: tpd.Ident => true
      case s: tpd.Select => s.qualifier.symbol.is(Package) && directModule(s.qualifier)
      case _ => false
    }

    private def bound(s: tpd.Select): Expr = {
      val module = if (width == java.lang.Integer.SIZE) defn.IntClass.companionModule
                   else defn.LongClass.companionModule
      if (s.qualifier.symbol != module || !directModule(s.qualifier) ||
          s.symbol.owner != module.moduleClass) throw Unsupported
      val min = -1L << (width - 1)
      s.symbol.name.toString match {
        case "MinValue" => Lit(min)
        case "MaxValue" => Lit(~min)
        case _ => throw Unsupported
      }
    }

    private def number(t: tpd.Tree, depth: Int): Expr = {
      visit(depth)
      numeric(t.tpe)
      t match {
        case tpd.Ident(_) => bindings.getOrElse(t.symbol, throw Unsupported)
        case tpd.Literal(c) =>
          c.value match {
            case n: Int => Lit(n.toLong)
            case n: Long => Lit(n)
            case _ => throw Unsupported
          }
        case tpd.Typed(value, _) => number(value, depth + 1)
        case tpd.Block(stats, value) =>
          locals(stats, depth + 1)
          number(value, depth + 1)
        case s: tpd.Select if s.qualifier.symbol.is(Module) => bound(s)
        case s: tpd.Select =>
          primitive(s) match {
            case "unary_+" => number(s.qualifier, depth + 1)
            case "unary_-" => Neg(number(s.qualifier, depth + 1))
            case _ => throw Unsupported
          }
        case tpd.Apply(s: tpd.Select, List(arg)) =>
          val op = primitive(s)
          val a = number(s.qualifier, depth + 1)
          val b = number(arg, depth + 1)
          op match {
            case "+" => Add(a, b)
            case "-" => Sub(a, b)
            case "*" => Mul(a, b)
            case _ => throw Unsupported
          }
        case _ => throw Unsupported
      }
    }

    private def summary(expr: Expr): Summary =
      Ring.describe(expr, width, arity).getOrElse(throw Unsupported)

    // A Boolean never carries a numeric constant. Keep its key disjoint from
    // every numeric key and length-prefix the first of two variable-size keys.
    private def relation(op: String, a: Expr, b: Expr, negate: Boolean): Summary = {
      val key = op match {
        case "==" | "!=" =>
          val tag = if ((op == "==") ^ negate) "==" else "!="
          val forward = summary(Sub(a, b)).key
          val backward = summary(Sub(b, a)).key
          tag + (if (forward.compareTo(backward) <= 0) forward else backward)
        case "<" | "<=" | ">" | ">=" =>
          // Signed ordering must compare both sides directly. Their difference can wrap.
          val reverse = op == ">" || op == "<="
          val complement = op == ">=" || op == "<="
          val tag = if (negate ^ complement) ">=" else "<"
          val left = summary(if (reverse) b else a).key
          val right = summary(if (reverse) a else b).key
          tag + left.length + ":" + left + right
        case _ => throw Unsupported
      }
      Summary("bool/" + key, None)
    }

    private def boolean(t: tpd.Tree, depth: Int, negate: Boolean): Summary = {
      visit(depth)
      if (t.tpe.widenDealias.typeSymbol != defn.BooleanClass) throw Unsupported
      t match {
        case tpd.Typed(value, _) => boolean(value, depth + 1, negate)
        case tpd.Block(stats, value) =>
          locals(stats, depth + 1)
          boolean(value, depth + 1, negate)
        case s: tpd.Select if s.symbol == defn.Boolean_! =>
          boolean(s.qualifier, depth + 1, !negate)
        case tpd.Apply(s: tpd.Select, List(arg)) =>
          relation(primitive(s), number(s.qualifier, depth + 1), number(arg, depth + 1), negate)
        case _ => throw Unsupported
      }
    }

    def translate(tree: tpd.Tree): Summary = {
      params.zipWithIndex.foreach { (sym, index) => bind(sym, Param(index)) }
      if (tree.tpe.widenDealias.typeSymbol == defn.BooleanClass) boolean(tree, 0, false)
      else summary(number(tree, 0))
    }
  }
}
