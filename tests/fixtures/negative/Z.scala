package stress
opaque type Tag = Int
object Tag:
  def plus(x:Tag,y:Tag):Tag = x+y
