object Noise:
  def noop(): Unit = ()
  def other(): Unit = ()
  def first: Boolean = false
  def second: Boolean = false
  def identity(x: Int): Int = x
  def pass(y: Int): Int = y
  def left(x: Int = 42) = x + 1
  def right(y: Int = 42) = y + 2
