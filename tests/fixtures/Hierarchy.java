interface Named { String name(); }
class Base {
    int x=2;
    Base(int n) { x=n; }
    int value() { return x; }
}
class Child extends Base implements Named {
    int x=7;
    Child(int n) {super(n);}
    public String name() {return "child";}
    int value() { return super.value()+x; }
}
public class Hierarchy {
 public static void main(String[] argv) {
   Child c=new Child(11);
   Base b=c;
   Named n=c;
   System.out.println(b.value());
   System.out.println(b.x);
   System.out.println(c.x);
   System.out.println(n.name());
 }
}
