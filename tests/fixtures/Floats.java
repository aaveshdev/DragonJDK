public class Floats {
 static float f(float a, float b) {return a*b;}
 public static void main(String[] args) {
   float a=0.1f; float b=0.2f; float c=a+b;
   System.out.println(a);
   System.out.println(c);
   System.out.println((double)c);
   System.out.println(f(1.25f,2.0f));
   System.out.println(1.0f/0.0f);
   System.out.println(0.0f/0.0f);
   System.out.println(-0.0f);
   float[] ar=new float[1]; ar[0]=3.5f;
   System.out.println(ar[0]);
   System.out.println((int)ar[0]);
   System.out.println(ar[0]>3f);
 }
}
