public class Errors {
 static void f() {throw new IllegalArgumentException("oops");}
 public static void main(String[] args) {
    try {f();} catch (RuntimeException e) {System.out.println(e.getMessage());}
    try {int a=0; System.out.println(9/a);} catch (ArithmeticException e) {System.out.println(e.getMessage());}
    try {throw new Exception("checked");} catch (Exception e) {System.out.println(e.toString());}
 }
}
