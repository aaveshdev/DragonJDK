import java.util.List;
import java.util.ArrayList;
import java.util.Map;
import java.util.LinkedHashMap;
class Box<T> {
 T value;
 Box(T v) {value=v;}
 T get() {return value;}
 void set(T v) {value=v;}
}
public class Generic {
 static <T> T identity(T x) {return x;}
 public static void main(String[] args) {
    Box<String> b=new Box<>("Dragon");
    System.out.println(b.get().length());
    b.set("Java");
    String s=b.get(); System.out.println(s);
    List<String> l=new ArrayList<>(); l.add("a"); l.add("bc"); System.out.println(l.get(1).length());
    Map<String,String> m=new LinkedHashMap<>(); m.put("k","val"); System.out.println(m.get("k").length());
    System.out.println(identity("ok").length());
 }
}
