public class Finally {
 static int returned() {try {return 10;} finally {System.out.println("cleanup");}}
 static int override() {try {return 10;} finally {return 20;}}
 static int nested() {try {try {return 30;} finally {System.out.println("inner");}} finally {System.out.println("outer");}}
 static int handle() {try {throw new IllegalArgumentException("x");} catch(RuntimeException e) {return 40;} finally {System.out.println("caught");}}
 public static void main(String[] args) {
   System.out.println(returned()); System.out.println(override()); System.out.println(nested()); System.out.println(handle());
   try {try {throw new Exception("x");} finally {System.out.println("exception cleanup");}} catch(Exception e) {System.out.println(e.getMessage());}
   int i=0;
   while(i<5) {
     i++;
     try {if(i==2) {continue;} if(i==4) {break;} System.out.println(i);} finally {System.out.println("loop "+i);}
   }
 }
}
