package dryscala

import dotty.tools.dotc.CompilationUnit
import dotty.tools.dotc.ast.{tpd, untpd}
import dotty.tools.dotc.core.Constants.*
import dotty.tools.dotc.core.Contexts.*
import dotty.tools.dotc.core.Flags.*
import dotty.tools.dotc.core.Symbols.*
import dotty.tools.dotc.core.Types.ConstantType
import scala.collection.mutable

/** Compare literal values and named constants in one compilation. */
object Literals:
  private type Site = (Int, Int)
  private def site(t: untpd.Tree): Site = (t.span.start, t.span.end)
  private def written(t: untpd.Tree): Boolean =
    t.span.exists && t.span.isSourceDerived && t.span.start < t.span.end

  // Typer can replace a reference such as Limits.Count with a widened Long literal.
  // Only source literals are eligible. Use their *typed* values for comparison:
  // 0x20 and 32 are equal, and Int(32) and Long(32) are different.
  private class Syntax(unit: CompilationUnit)(using Context):
    val literals = mutable.Set.empty[Site]
    val interpolations = mutable.Set.empty[Site]
    private val visitor = new untpd.UntypedTreeTraverser:
      def traverse(t: untpd.Tree)(using Context): Unit = t match
        case s: untpd.InterpolatedString =>
          // Each Thicket contains a literal part followed by a payload.
          // Check the interpolation once in strict mode, and visit each payload.
          var text = s.segments.size == 1
          for segment <- s.segments do
            val parts = segment.toList
            if parts.headOption.exists(written) then text = true
            parts.drop(1).foreach(traverse)
          if text && written(s) then interpolations += site(s)
        case _: untpd.Number | _: untpd.Literal =>
          if written(t) then literals += site(t)
        case _ => traverseChildren(t)
    visitor.traverse(unit.untpdTree)

  private def name(s: Symbol)(using Context): String =
    s.ownersIterator.takeWhile(!_.isEffectiveRoot).filterNot(_.isPackageObject)
      .map(_.effectiveName.toString).toList.reverse.mkString(".")

  private def publicPath(s: Symbol)(using Context): Boolean =
    s.ownersIterator.takeWhile(!_.is(Package)).forall { part =>
      part.isPublic && (!part.is(ModuleClass) || part.sourceModule.isPublic)
    }

  // The parser strips grouping parentheses during typing.
  private def data(c: Constant): Boolean = c.isNonUnitAnyVal || c.tag == StringTag

  private def folded(t: tpd.Tree)(using Context): Option[Constant] =
    t.tpe.widenTermRefExpr match
      case ConstantType(c) if data(c) => Some(c)
      case _ => None

  private def direct(t: tpd.Tree, syntax: Syntax)(using Context): Option[Constant] =
    t match
      case tpd.Literal(c) if data(c) && written(t) && syntax.literals.contains(site(t)) =>
        Some(c)
      case tpd.Select(l: tpd.Literal, op)
          if op.toString == "unary_-" || op.toString == "unary_+" =>
        direct(l, syntax).filter(_.isNumeric).flatMap(_ => folded(t))
      case _ => None

  // Small values are too common to recommend an arbitrary unrelated field.
  // Opt them in by placing them in the configured registry.
  private def common(c: Constant): Boolean =
    c.tag == BooleanTag || (c.tag == StringTag && c.stringValue.isEmpty) ||
      (c.isNumeric && (c.doubleValue == 0 || c.doubleValue == 1 || c.doubleValue == -1))

  // Require a folded value from the compiler.
  private def named(t: tpd.Tree)(using Context): Boolean =
    t.isInstanceOf[tpd.RefTree] && !t.symbol.is(Method) && folded(t).isDefined

  private def derived(t: tpd.Tree)(using Context): Boolean = t match
    case tpd.Apply(tpd.Select(a, _), b :: Nil) =>
      named(a) && named(b) && folded(t).isDefined
    case tpd.Select(a, op) if op.toString.startsWith("unary_") =>
      named(a) && folded(t).isDefined
    case tpd.If(c, yes, no) =>
      named(c) && named(yes) && named(no) && folded(t).isDefined
    case _ => false

  def check(units: List[CompilationUnit], mode: String, registry: String,
            emit: (String, String, tpd.Tree) => Unit)(using Context): Unit =
    if mode == "off" then return
    val strict = mode == "strict"
    val inputs = units.sortBy(_.source.file.path).map(u => (u, new Syntax(u)))
    val definitions = mutable.ArrayBuffer.empty[(tpd.ValDef, Constant, Boolean)]
    val allowed = mutable.Set.empty[tpd.Tree]
    val directFields = mutable.Set.empty[Symbol]
    val references = mutable.ArrayBuffer.empty[tpd.ValDef]
    val registryClasses = mutable.ArrayBuffer.empty[tpd.TypeDef]
    var hasRegistry = false

    def invalid(t: tpd.Tree): Unit =
      emit("DRY103", s"Use a public top-level object $registry containing only public immutable vals initialized with one primitive or string literal.", t)

    def outside(v: tpd.ValDef): Unit =
      emit("DRY102", s"Declare constants in $registry and reference the original field directly.", v)

    // Scala's static registry is a top-level object.
    // Index every compilation unit before looking for uses, including later files.
    for (unit, syntax) <- inputs do
      val collect = new tpd.TreeTraverser:
        def traverse(t: tpd.Tree)(using Context): Unit =
          t match
            case cls: tpd.TypeDef if written(cls) && cls.symbol.isClass &&
                cls.symbol.owner.is(Package) && name(cls.symbol) == registry =>
              if !cls.symbol.is(ModuleClass) then registryClasses += cls
              else
                hasRegistry = true
                if strict then
                  if !publicPath(cls.symbol) then invalid(cls)
                  cls.rhs match
                    case template: tpd.Template =>
                      for member <- template.body if written(member) do
                        member match
                          case _: tpd.ValDef | _: tpd.Import => ()
                          case _ => invalid(member)
                    case _ => invalid(cls)
            case v: tpd.ValDef if written(v) && v.symbol.exists &&
                !v.symbol.isOneOf(Synthetic | Param | Module) && v.symbol.owner.isStaticOwner =>
              val symbol = v.symbol
              val inRegistry = symbol.owner.owner.is(Package) && name(symbol.owner) == registry
              val immutable = !symbol.isOneOf(Mutable | Lazy)
              val literal = direct(v.rhs, syntax)
              if strict && immutable && literal.nonEmpty then directFields += symbol
              if strict && !inRegistry then
                if immutable then
                  if literal.isDefined || folded(v.rhs).isDefined then outside(v)
                  else if v.rhs.isInstanceOf[tpd.RefTree] then references += v
              else literal match
                case Some(c) if immutable && publicPath(symbol) && !symbol.info.typeSymbol.is(Opaque) &&
                    (symbol.info.widen.dealias =:= c.tpe) =>
                  if inRegistry || !common(c) then
                    definitions += ((v, c, inRegistry))
                    allowed += v.rhs
                case _ => if strict then invalid(v)
            case v: tpd.ValDef if strict && written(v) && v.symbol.exists &&
                v.symbol.is(Inline) && !v.symbol.isOneOf(Synthetic | Param) =>
              outside(v)
            case _ => ()
          traverseChildren(t)
      collect.traverse(unit.tpdTree)
    if strict && !hasRegistry then registryClasses.foreach(invalid)
    // An ordinary object val need not have a singleton type. Resolve aliases by
    // symbol after the last file, even when the initializer has no folded type.
    for v <- references if directFields(v.rhs.symbol) do outside(v)

    // A declaration in the unnamed package cannot be referenced from a named one.
    val index = mutable.Map.empty[(Constant, Boolean), Symbol]
    for (v, c, _) <- definitions.sortBy { (v, _, reg) =>
        (!reg, v.source.file.path, v.span.start)
      } do
      val empty = v.symbol.enclosingPackageClass.isEmptyPackage
      index.get((c, empty)) match
        case Some(previous) =>
          emit("DRY104", s"Duplicate ${c.tpe.show} constant. Review reuse of ${name(previous)}.", v)
        case None => index((c, empty)) = v.symbol

    for (unit, syntax) <- inputs do
      val scan = new tpd.TreeTraverser:
        def traverse(t: tpd.Tree)(using Context): Unit =
          if !allowed.contains(t) then
            direct(t, syntax) match
              case Some(c) =>
                val inDefault = ctx.owner.enclosingPackageClass.isEmptyPackage
                val candidate = index.get((c, inDefault)).orElse(index.get((c, false)))
                if strict || candidate.isDefined then
                  val target = candidate.map(name).getOrElse(s"a named value from $registry")
                  emit("DRY101", s"Hardcoded ${c.tpe.show} literal. Review reuse of $target.", t)
              case None =>
                if strict && t.span.exists then
                  if t.isInstanceOf[tpd.Apply] && syntax.interpolations.contains(site(t)) then
                    emit("DRY101", s"Move literal interpolation text to $registry.", t)
                  else if derived(t) then
                    emit("DRY105", s"This expression combines only named constants. Use one value from $registry.", t)
                traverseChildren(t)
      scan.traverse(unit.tpdTree)
