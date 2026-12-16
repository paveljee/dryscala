object Controls:
  def difference(a: Long, b: Long): Long = a - b
  def reversed(a: Long, b: Long): Long = b - a
  def less(a: Int, b: Int): Boolean = a < b
  def wrappedComparison(a: Int, b: Int): Boolean = a - b < 0
  def pure(n: Int): Int = n * 3
  def different(n: Int): Int = n * 4
  def total(x: Int, y: Int): Int = x + y
  def delayed(x: => Int, y: => Int): Int = x + y
  def wrapped(value: Int): Long = (value * 5).toLong
  def wider(value: Int): Long = value.toLong * 5L
