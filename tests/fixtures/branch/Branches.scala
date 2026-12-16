object Branches:
  def positive(n: Int): Int =
    val doubled = n * 2
    if doubled > 0 then doubled else 0
  def copy(x: Int): Int =
    val scaled = x * 2
    if scaled > 0 then scaled else 0
  def other(y: Int): Int =
    val scaled = y * 2
    if scaled < 0 then scaled else 0
