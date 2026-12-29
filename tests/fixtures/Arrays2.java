public class Arrays2 {
 public static void main(String[] args) {
   String[] ss=new String[2]; Object[] a=ss;
   a[0]="ok";
   System.out.println(a[0]);
   System.out.println(a instanceof String[]);
   Object o=a; System.out.println(((String[])o).length);
   try {a[0]=new Object();} catch(ArrayStoreException e) {System.out.println("store");}
   byte[] b=new byte[2]; b[0]=(byte)255; b[1]=(byte)127;
   System.out.println(b[0]);System.out.println(b[1]);
   boolean[] flags=new boolean[1]; flags[0]=true; System.out.println(flags[0]);
 }
}
