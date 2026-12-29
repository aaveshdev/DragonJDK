import java.util.function.IntUnaryOperator;
import java.util.function.Function;
import java.util.function.Supplier;
public class Lambda {
 static int invoke(IntUnaryOperator f, int x) {return f.applyAsInt(x);}
 public static void main(String[] args) {
   int offset=7;
   IntUnaryOperator f=x -> x*2+offset;
   System.out.println(f.applyAsInt(10));
   Function<String,String> g=s -> s+"!";
   System.out.println(g.apply("Dragon").length());
   Supplier<String> s=() -> "Hello";
   System.out.println(s.get());
   System.out.println(invoke(x -> x+offset, 9));
 }
}
