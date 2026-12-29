public class NativeCalc {
 public static native int twice(int n);
 public static native long add(long a,long b);
 public static native double half(double n);
 public static native int version();
 public static void main(String[] args) {
    System.load(args[0]);
    System.out.println(twice(21)); System.out.println(add(9007199254740993L,3L));
    System.out.println(half(5.0)); System.out.println(version());
 }
}
