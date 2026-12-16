package dryscala

import dotty.tools.dotc.CompilationUnit
import dotty.tools.dotc.ast.tpd.*
import dotty.tools.dotc.core.Contexts.*
import dotty.tools.dotc.core.Flags.*
import dotty.tools.dotc.core.Symbols.*
import dotty.tools.dotc.core.NameKinds.DefaultGetterName
import dotty.tools.dotc.core.Types.*
import scala.collection.mutable

private object Duplicates {
  private type Emit = (String,String,Tree) => Unit

  private def label(s: Symbol)(using Context): String =
    s.ownersIterator.takeWhile(!_.isEffectiveRoot).filterNot(_.isPackageObject)
      .map(_.effectiveName.toString).toList.reverse.mkString(".")

  private def reference(d: DefDef)(using Context): String = {
    val p = d.sourcePos
    s"${label(d.symbol)} (${p.source.file.name}:${p.line+1}:${p.column+1})"
  }

  private def source(d: DefDef)(using Context): Boolean = {
    val s = d.symbol
    s.exists && !s.isConstructor && !s.is(Accessor) &&
      (!s.is(Synthetic) || s.isAnonymousFunction) &&
      d.span.exists && d.span.isSourceDerived && !d.rhs.isEmpty
  }

  private def supported(d: DefDef)(using Context): Boolean =
    d.paramss.forall(_.forall(_.isInstanceOf[ValDef])) &&
      !d.symbol.isOneOf(Inline | Erased) && !d.tpt.tpe.typeSymbol.is(Opaque) &&
      d.termParamss.flatten.forall { p =>
        !p.symbol.isOneOf(Given | Implicit | Inline | Erased) &&
          !p.symbol.info.isInstanceOf[ExprType] && !p.symbol.info.typeSymbol.is(Opaque)
      }

  private def params(d: DefDef)(using Context): List[Symbol] =
    d.termParamss.flatten.map(_.symbol)

  private def summary(d: DefDef)(using Context): Option[Ring.Summary] = {
    val ps = params(d)
    if (ps.isEmpty || d.termParamss.size != 1 ||
        !(Structure.kind(d.tpt.tpe) =:= Structure.kind(d.rhs.tpe))) None
    else Algebra.analyze(d.rhs,ps)
  }

  private def material(t: Tree): Boolean = t match {
    case _: Literal | _: Ident | _: This => false
    case _ => true
  }

  private def simpleExpression(t: Tree): Boolean = t match {
    case _: Select | _: Apply | _: If => t.span.exists && t.span.end > t.span.start
    case _ => false
  }

  // Match useful work by default. Leave constant strings, numeric literals
  // and computed results visible. Algebraic proofs use a separate index.
  private def trivial(d: DefDef)(using Context): Boolean = d.rhs match {
    case Literal(c) => c.value == () || c.value.isInstanceOf[Boolean]
    case i: Ident => params(d).contains(i.symbol) || !i.symbol.is(Method)
    case _ => false
  }

  def check(units: List[CompilationUnit], proofs: List[String], includeTrivial: Boolean, emit: Emit)(using Context): Unit = {
    val found = mutable.ArrayBuffer.empty[DefDef]
    val roots = mutable.ArrayBuffer.empty[ValDef]
    for (unit <- units) {
      val scan = new TreeTraverser {
        def traverse(t: Tree)(using Context): Unit = {
          t match {
            case d: DefDef if source(d) && (includeTrivial || !d.name.is(DefaultGetterName)) => found += d
            case v: ValDef if v.span.exists && v.span.isSourceDerived && !v.rhs.isEmpty &&
                !v.symbol.isOneOf(Synthetic | Param | Module) && v.symbol.owner.isClass => roots += v
            case _ => ()
          }
          traverseChildren(t)
        }
      }
      scan.traverse(unit.tpdTree)
    }
    val methods = found.toList.sortBy(d => (d.source.file.path,d.span.start))
    val matched = mutable.Set.empty[String]
    val shapes = mutable.Map.empty[Structure.Key,DefDef]
    val maths = mutable.Map.empty[String,DefDef]
    val helpers = mutable.Map.empty[Structure.Key,List[DefDef]]
    val formulas = mutable.Map.empty[String,List[DefDef]]
    val duplicates = mutable.Set.empty[Symbol]

    for (d <- methods) {
      val scopes = proofs.filter(scope => label(d.symbol).startsWith(scope + "."))
      matched ++= scopes
      val ok = supported(d)
      val algebra = if (ok) summary(d) else None
      if (scopes.nonEmpty && algebra.isEmpty)
        emit("DRY302",s"Cannot establish an arithmetic key for ${label(d.symbol)} in the requested proof scope.",d)
      if (ok) {
        val key =
          if (d.symbol.isAnonymousFunction && !material(d.rhs)) None
          else if (!includeTrivial && trivial(d)) None
          else Structure.method(d)
        val same = key.flatMap(shapes.get)
        val equiv = algebra.filter(_.constant.isEmpty).flatMap(a => maths.get(a.key))
          .filterNot(first => !includeTrivial && trivial(d) && trivial(first))
        same.orElse(equiv) match {
          case Some(first) =>
            duplicates += d.symbol
            if (same.isDefined)
              emit("DRY201",s"Same typed body as ${reference(first)} after renaming. Review reuse.",d)
            else emit("DRY301",s"Same wrapped arithmetic result as ${reference(first)} for all inputs in parameter order.",d)
          case _ =>
            for (value <- algebra.flatMap(_.constant))
              emit("DRY305",s"Result always equals $value under fixed-width arithmetic.",d)
        }
        key.foreach(k => shapes.getOrElseUpdate(k,d))
        algebra.filter(_.constant.isEmpty).foreach(a => maths.getOrElseUpdate(a.key,d))
        // Index helpers first, including definitions textually after a use.
        if (d.symbol.owner.isClass && !d.symbol.isAnonymousFunction && d.termParamss.size == 1 &&
            simpleExpression(d.rhs) && (Structure.kind(d.tpt.tpe) =:= Structure.kind(d.rhs.tpe))) {
          val ps = params(d)
          Structure.open(d.rhs).filter(_.inputs.toSet == ps.toSet).foreach { open =>
            helpers(open.key) = d :: helpers.getOrElse(open.key,Nil)
            Algebra.analyze(d.rhs,open.inputs).filter(_.constant.isEmpty).foreach { a =>
              formulas(a.key) = d :: formulas.getOrElse(a.key,Nil)
            }
          }
        }
      }
    }
    proofs.filterNot(matched).foreach { scope =>
      emit("DRY303",s"No concrete source methods found in requested proof scope '$scope'.",units.head.tpdTree)
    }

    // A structural suggestion makes no assertion about visibility, dispatch, effects
    // or initialization order. Suppress inaccessible private and local suggestions.
    def available(d: DefDef,owner: Symbol)(using Context): Boolean = {
      val s = d.symbol
      val local = owner.ownersIterator.exists(_ == s.owner)
      s != owner && (local || (
        s.owner.is(ModuleClass) && s.owner.isStaticOwner &&
        s.ownersIterator.takeWhile(!_.is(Package)).forall(x => x.isPublic &&
          (!x.is(ModuleClass) || x.sourceModule.isPublic)) &&
        (!s.enclosingPackageClass.isEmptyPackage || owner.enclosingPackageClass.isEmptyPackage)))
    }
    def inspect(root: Tree,owner: Symbol,skipRoot: Boolean)(using Context): Unit = {
      val scan = new TreeTraverser {
        def traverse(t: Tree)(using Context): Unit = {
          if (!t.isInstanceOf[DefDef] && !t.isInstanceOf[TypeDef]) {
            def choose(ds: List[DefDef]) = ds.reverseIterator.find(d => available(d,owner))
            val hit =
              if ((skipRoot && (t eq root)) || !simpleExpression(t)) None
              else Structure.open(t).flatMap { open =>
                choose(helpers.getOrElse(open.key,Nil)).orElse {
                  if (formulas.isEmpty) None
                  else Algebra.analyze(t,open.inputs).flatMap(k => choose(formulas.getOrElse(k.key,Nil)))
                }.map(d => (d,open.inputs))
              }
            hit match {
              case Some((d,inputs)) =>
                val map = Structure.open(d.rhs).get.inputs.zip(inputs).toMap
                val arguments = params(d).map(p => map(p).name.toString).mkString(", ")
                val callee = if (owner.ownersIterator.exists(_ == d.symbol.owner))
                  d.symbol.effectiveName.toString else label(d.symbol)
                emit("DRY211",s"Embedded calculation matches ${reference(d)}. Review $callee($arguments).",t)
              case _ => traverseChildren(t)
            }
          }
        }
      }
      scan.traverse(root)
    }
    if (helpers.nonEmpty) {
      for (d <- methods if !duplicates(d.symbol))
        inspect(d.rhs,d.symbol,skipRoot = true)
      for (v <- roots) inspect(v.rhs,v.symbol,skipRoot = false)
    }
  }
}
