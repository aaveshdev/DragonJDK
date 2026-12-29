import java.util.ArrayList;
import java.util.List;
import java.util.Iterator;
import java.util.Map;
import java.util.LinkedHashMap;
import java.util.Objects;
public class Collections {
 public static void main(String[] args) {
   List list=new ArrayList();
   list.add("a"); list.add("b"); list.add(1,"c");
   list.set(0,"A");
   System.out.println(list);
   System.out.println(list.remove(1));
   Iterator i=list.iterator();
   while(i.hasNext()) {System.out.println((String)i.next());}
   Map m=new LinkedHashMap();
   m.put("x","V"); m.put(null,"N");
   System.out.println(m.get("x"));
   System.out.println(m.get(null));
   System.out.println(m.containsKey(null));
   System.out.println(m.getOrDefault("z","default"));
   System.out.println(m);
   Object o=list;
   System.out.println(o instanceof List);
   System.out.println(((List)o).size());
   System.out.println(Objects.equals("hi","hi"));
   System.out.println(Objects.equals(null,"hi"));
   try {list.get(100);} catch (IndexOutOfBoundsException e) {System.out.println("bounds");}
   int n=0; do {n++;} while(n<3);
   System.out.println(n>2 ? "yes" : "no");
   byte b=127; short s=32767; int a=200; long big=4294967297L;
   System.out.println((byte)a); System.out.println((int)big);
   System.out.println((int)(-4.9)); System.out.println((long)1e300);
   System.out.println((int)b+(int)s);
 }
}
