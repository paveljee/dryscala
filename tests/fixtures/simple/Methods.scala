object Helpers:
  def hi(): String = "World"
  def hi2(): String = "World"
  def f(x: String): String = x
  def g(y: String): String = y
  val h: Int => Int = x => x * x
  val i: Int => Int = y => y * y
  def first(x:List[Int]) = x.map(i => i+9)
  def second(y:List[Int]) = y.map(j => j+9)
  def localA(p:Int) =
    def add(a:Int) = a % 2
    add(p)
  def localB(p:Int) =
    def plus(b:Int) = b % 2
    plus(p)
