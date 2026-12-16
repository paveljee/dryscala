package demo
object Limits:
  final val Retries = 12
  val Service = "dispatch"

object Existing:
  def subtotal(price: Int, quantity: Int): Int = price * quantity
  def normalize(value: String): String = value.trim.toLowerCase
  def twice(n: Int): Int = n * 2
  def mask(bits: Int): Long = -1L >>> (64 - bits)
