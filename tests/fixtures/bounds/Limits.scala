package limits

object Limits:
  def minInt(x: Int) = scala.Int.MinValue * (x * x - x)
  def minLong(x: Long) = Long.MinValue * (x * x - x)
  def maxInt(x: Int) = Int.MaxValue * x + x - x * Int.MinValue
  def maxLong(x: Long) = scala.Long.MaxValue * x + x - x * Long.MinValue
