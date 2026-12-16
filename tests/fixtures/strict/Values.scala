object Constants:
  final val First = 17
  final val Second = 19
  final val Alias = 17
  var Mutable = 42

object Other:
  final val Stray = 29
  def expression(): Int = Constants.First + Constants.Second
  def hardcoded(): Int = 123
