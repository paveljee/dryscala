package dryscala

import dotty.tools.dotc.ast.tpd
import dotty.tools.dotc.ast.tpd.*
import dotty.tools.dotc.core.Contexts.Context
import dotty.tools.dotc.core.Flags.*
import dotty.tools.dotc.core.Symbols.*
import dotty.tools.dotc.core.Types.*
import scala.collection.mutable
import scala.util.control.ControlThrowable

/** Normalized typed trees. Keys are compared by equality, including the actual
  * compiler symbols. A hash collision alone cannot produce a finding.
  */
private object Structure {
  final case class Shape(tag: String, value: Any, children: List[Shape])
  final case class Key(parameters: List[List[Type]], result: Type, body: Shape)
  final case class Open(key: Key, inputs: List[Symbol])
  private object Unsupported extends ControlThrowable

  def kind(t: Type)(using Context): Type = t.widen.dealias.widenSingletons()
  private def args(ps: List[Symbol])(using Context): List[Type] = ps.map(s => kind(s.info))

  def method(d: DefDef)(using Context): Option[Key] = {
    val ps = d.termParamss.map(_.map(_.symbol))
    try {
      val b = new Builder(ps.flatten, discover = false)
      Some(Key(ps.map(args),kind(d.tpt.tpe),b.encode(d.rhs)))
    } catch { case Unsupported => None }
  }

  /** Abstract over local inputs in order of first use. Repeated use of one input
    * retains the same slot. Fields, method overloads and receivers stay bound.
    */
  def open(t: Tree)(using Context): Option[Open] =
    try {
      val b = new Builder(Nil, discover = true)
      val tree = b.encode(t)
      val ps = b.inputs.keysIterator.toList
      if (ps.isEmpty || b.operations == 0 || (b.operations == 1 && !b.primitive)) None
      else Some(Open(Key(List(args(ps)),kind(t.tpe),tree),ps))
    } catch { case Unsupported => None }

  private final class Builder(initial: List[Symbol], discover: Boolean)(using Context) {
    val inputs = mutable.LinkedHashMap.from(initial.zipWithIndex)
    private val locals = mutable.Map.empty[Symbol,Int]
    var operations = 0
    var primitive = false
    private var remaining = if (discover) 192 else 8192

    private def local(s: Symbol): Int = locals.getOrElseUpdate(s,locals.size)

    private def slot(s: Symbol): Boolean =
      s.exists && s.isTerm && !s.isOneOf(Method | Mutable | Lazy | Module | Synthetic) &&
        s.owner.is(Method) && !s.info.isInstanceOf[ExprType] && !s.info.typeSymbol.is(Opaque)

    private def leaf(tag: String, value: Any) = Shape(tag,value,Nil)
    private def branch(tag: String, value: Any, children: List[Tree], n: Int) =
      Shape(tag,value,children.map(c => encode(c,n+1)))

    def encode(t: Tree, depth: Int = 0): Shape = {
      remaining -= 1
      if (remaining < 0 || depth > 128) throw Unsupported
      def child(u: Tree) = encode(u,depth+1)
      t match {
        case t if t.isEmpty => leaf("empty",())
        case Literal(c) =>
          val raw = c.value match {
            case n: Double => java.lang.Double.doubleToRawLongBits(n)
            case n: Float => java.lang.Float.floatToRawIntBits(n)
            case v => v
          }
          leaf("literal",(c.tag,raw))
        case x: Ident =>
          val s = x.symbol
          if (!s.exists) throw Unsupported
          else if (locals.contains(s)) leaf("binding",locals(s))
          else if (inputs.contains(s) || (discover && slot(s)))
            leaf("input",inputs.getOrElseUpdate(s,inputs.size))
          else leaf("global",s)
        case x: This => leaf("this",x.symbol)
        case x: Select =>
          val s = x.symbol
          if (!s.exists) throw Unsupported
          operations += 1
          if ((s.owner == defn.IntClass || s.owner == defn.LongClass ||
               s.owner == defn.DoubleClass || s.owner == defn.FloatClass ||
               s.owner == defn.BooleanClass) && s.name.toString.exists("+-*/%<>=!&|^~".contains(_)))
            primitive = true
          Shape("select",s,List(child(x.qualifier)))
        case Apply(fn,xs) => branch("call",kind(t.tpe),fn :: xs,depth)
        case TypeApply(fn,ts) => Shape("typecall",ts.map(_.tpe.dealias),List(child(fn)))
        case New(tpt) => leaf("new",tpt.tpe.dealias)
        case Typed(x,tpt) => Shape("typed",tpt.tpe.dealias,List(child(x)))
        case NamedArg(name,x) => Shape("named",name,List(child(x)))
        case Block(Nil,x) => child(x)
        case Block(stats,x) => branch("block",stats.length,stats :+ x,depth)
        case v: ValDef =>
          if (v.symbol.isOneOf(Lazy | Module | Inline | Given) || v.rhs.isEmpty) throw Unsupported
          val init = child(v.rhs)
          Shape("val",(local(v.symbol),v.symbol.is(Mutable),kind(v.tpt.tpe)),List(init))
        case If(c,a,b) => branch("if",kind(t.tpe),List(c,a,b),depth)
        case WhileDo(c,b) => branch("while",(),List(c,b),depth)
        case Assign(a,b) => branch("assign",(),List(a,b),depth)
        case SeqLiteral(xs,tpt) => branch("seq",tpt.tpe.dealias,xs,depth)
        case Match(v,cs) => branch("match",kind(t.tpe),v :: cs,depth)
        case CaseDef(p,g,b) => branch("case",(),List(p,g,b),depth)
        case b: Bind => Shape("bind",(local(b.symbol),kind(b.symbol.info)),List(child(b.body)))
        case Alternative(xs) => branch("alternative",(),xs,depth)
        case Try(body,cs,f) => branch("try",cs.size,body :: (cs :+ f),depth)
        case _ => throw Unsupported
      }
    }
  }
}
