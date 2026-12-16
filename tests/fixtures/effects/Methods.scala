object Effects:
  def withEffects(n: Int): Int =
    println(n)
    n + n + n + 1
  def sameReturnOnly(n: Int): Int = n * 3 + 1
