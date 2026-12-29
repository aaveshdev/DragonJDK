import java.lang.reflect.Method;
import java.util.List;
import java.util.ArrayList;
public class Reflection {
 public static int plus(int n) {return n+3;}
 public static void main(String[] args) throws Exception {
    List<Integer> l=new ArrayList<>(); l.add(9); int n=l.get(0); System.out.println(n);
    Class c=Reflection.class;
    System.out.println(c.getName());
    System.out.println(c.getSuperclass().getName());
    Class[] types=new Class[1]; types[0]=int.class;
    Method m=c.getDeclaredMethod("plus",types);
    Object[] inputs=new Object[1]; inputs[0]=5;
    Integer r=(Integer)m.invoke(null,inputs);
    System.out.println(r.intValue());
    System.out.println(m.getReturnType().isPrimitive());
    System.out.println("a".getClass().getName());
 }
}
