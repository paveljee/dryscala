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
    val allowed = mutable.LinkedHashSet.empty[String]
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
        case "error" | "status" | "ids" => entry.length == 1
        case "literals" => Set("reuse","strict","off")(v)
        case "trivial" => v == "include"
        case "allow" => v.matches("DRY[0-9]{3}-[a-f0-9]{32}") && allowed.add(v)
        case "registry" => qualified(v)
        case "proof" => qualified(v) && proofs.add(v)
        case _ => false
      }
      if (!known || (key != "proof" && key != "allow" && opts.contains(key))) invalid(opt)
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
      Duplicates.check(ordered, proofs.toList, opts.contains("trivial"), collect)
      val sorted = findings.distinct.sortBy { case (code,msg,t) =>
        (t.source.file.path,t.span.start,code,msg)
      }
      val show = opts.contains("ids")
      val reports = sorted.map { case (id, message, at) =>
        val proof = id == "DRY302" || id == "DRY303"
        val key = if (!proof && (show || allowed.nonEmpty)) token(id,message,at) else ""
        (key, proof, s"[$id] $message", at)
      }
      val counts = reports.groupMapReduce(_._1)(_ => 1)(_ + _)
      for (key <- allowed if counts.get(key) != Some(1))
        report.error(s"[DRY001] Expected exactly one reviewable finding for $key. Run again with ids and no exceptions.")
      for ((key, proof, line, at) <- reports) {
        // Scala's reporter deduplicates positions using the current context's
        // source. This phase visits multiple files in one run, so restore it.
        val context = summon[Context].withSource(at.source)
        val position = at.sourcePos.focus
        val unique = key.nonEmpty && counts(key) == 1
        if (unique && allowed(key)) report.echo(s"DryScala accepted $key",position)(using context)
        else {
          val text = if (show && unique) s"$line [allow=$key]" else line
          if (opts.contains("error") || proof) report.error(text,position)(using context)
          else report.warning(text,position)(using context)
        }
      }
    }
    units
  }

  // Deliberately omit absolute paths so the same checkout works in CI.
  // Only a unique match in the current compilation may be accepted.
  private def token(id: String, message: String, at: tpd.Tree)(using Context): String = {
    val p = at.sourcePos
    val body = new String(at.source.content, at.span.start, at.span.end - at.span.start)
    val fields = List(id, message, p.source.file.name, p.line.toString, p.column.toString,
                      p.lineContent.stripLineEnd, body.replace("\r\n", "\n"))
    val digest = java.security.MessageDigest.getInstance("SHA-256")
    for (field <- fields)
      digest.update((field.length.toString + ":" + field).getBytes(java.nio.charset.StandardCharsets.UTF_8))
    id + "-" + digest.digest().take(16).map(b => f"$b%02x").mkString
  }
}
