package demo
object Use:
  def invoice(p: Int, q: Int, shipping: Int): Int =
    val amount = p * q
    amount + shipping
  def again(text: String): String = text.trim.toLowerCase
  def doubled(n: Int): Int = n + n
  def retry(attempt: Int): Boolean = attempt < 12
  def send(): Unit = println("dispatch")
  def bit(n: Int): Long = 1L & (-1L >>> (64 - n))
