object Pricing:
  def subtotal(price: Int, quantity: Int): Int = price * quantity

  def invoice(p: Int, q: Int, shipping: Int): Int =
    subtotal(p, q) + shipping
