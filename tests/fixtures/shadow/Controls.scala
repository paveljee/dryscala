package bounds

object Shadow:
  object Int:
    val MinValue: scala.Int = 7
  def notZero(x: scala.Int) = Int.MinValue * (x * x - x)

object Controls:
  def notZero(x: Int) = Int.MaxValue * (x * x - x)
  def effect(x: Int): Int =
    ({ println(x); Int }).MinValue * (x * x - x)
  def notConstant(x: Long) = Long.MinValue * (x * x + x + 1L) + x
