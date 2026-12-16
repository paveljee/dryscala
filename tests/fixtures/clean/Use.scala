package demo
object Use:
  def invoice(p: Int, q: Int, shipping: Int): Int =
    Existing.subtotal(p, q) + shipping
  def normalized(text: String): String = Existing.normalize(text)
  def doubled(n: Int): Int = Existing.twice(n)
  def retry(attempt: Int): Boolean = attempt < Limits.Retries
  def send(): Unit = println(Limits.Service)
  def bit(n: Int): Long = 1L & Existing.mask(n)
  def differentWidth(attempt: Long): Boolean = attempt < 12L
