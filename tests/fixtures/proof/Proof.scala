package demo
object Proof:
  def square(n: Long): Long = n * n
  def expanded(n: Long): Long = n * (n + 1L) - n
  def constant(n: Int): Int = n - n
  def unsupported(n: Int): Int = n / 2
