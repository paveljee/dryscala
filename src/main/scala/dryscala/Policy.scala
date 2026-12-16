package dryscala

import dotty.tools.dotc.CompilationUnit
import dotty.tools.dotc.ast.tpd
import dotty.tools.dotc.core.Contexts.Context
import dotty.tools.dotc.plugins.{PluginPhase, StandardPlugin}
import dotty.tools.dotc.report
import scala.collection.mutable

/** Fresh phase and indexes per compiler run. No user code runs in the checker. */
final class DryScala extends StandardPlugin {
  val name = "dryscala"
  val description = "DryScala " + ReleaseVersion.value + ", typed reuse checks for Scala 3.3.7"
  def init(options: List[String]): List[PluginPhase] = List(new Check(options))
}

private final class Check(options: List[String]) extends PluginPhase {
  override val phaseName = "dryScalaCheck"
  override val runsAfter = Set("typer")
  override val runsBefore = Set("posttyper")

  override def runOn(units: List[CompilationUnit])(using Context): List[CompilationUnit] = {
    val opts = mutable.Map.empty[String,String]
    val proofs = mutable.LinkedHashSet.empty[String]
    var valid = true
    def invalid(s: String): Unit = {
      valid = false
      report.error(s"[DRY001] Unknown, invalid or repeated DryScala option '$s'")
    }
    def qualified(s: String): Boolean =
      s.split("\\.", -1).forall(x => x.nonEmpty && x.head.isUnicodeIdentifierStart &&
        x.tail.forall(_.isUnicodeIdentifierPart))
    for (opt <- options) {
      val entry = opt.split("=",2)
      val key = entry.head
      val v = if (entry.length == 2) entry(1) else ""
      val known = key match {
        case "error" | "status" => entry.length == 1
        case "literals" => Set("reuse","strict","off")(v)
        case "registry" => qualified(v)
        case "proof" => qualified(v) && proofs.add(v)
        case _ => false
      }
      if (!known || (key != "proof" && opts.contains(key))) invalid(opt)
      else opts(key) = v
    }
    if (valid && units.nonEmpty) {
      val findings = mutable.ArrayBuffer.empty[(String,String,tpd.Tree)]
      def collect(id: String, message: String, at: tpd.Tree): Unit =
        findings += ((id, message, at))
      val ordered = units.sortBy(_.source.file.path)
      if (opts.contains("status"))
        report.echo(s"DryScala ${ReleaseVersion.value} active on ${ordered.size} compilation unit(s)")
      Literals.check(ordered, opts.getOrElse("literals","reuse"), opts.getOrElse("registry","Constants"), collect)
      Duplicates.check(ordered, proofs.toList, collect)
      for ((id, message, at) <- findings.distinct.sortBy { case (code,msg,t) =>
        (t.source.file.path,t.span.start,code,msg)
      }) {
        val line = s"[$id] $message"
        if (opts.contains("error") || id == "DRY302" || id == "DRY303") report.error(line,at.sourcePos)
        else report.warning(line,at.sourcePos)
      }
    }
    units
  }
}
