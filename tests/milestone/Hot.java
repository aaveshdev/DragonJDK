public class Hot {
 static int loop(int n, int seed) {
    int a=seed;
    for(int i=0;i<n;i++) {a=(a*16777619)^i; a=(a<<3)^(a>>>7);}
    return a;
 }
 static int six(int a,int b,int c,int d,int e,int f) {return a+b*c-d+e*f;}
 public static void main(String[] args) {
    System.out.println(loop(100000,123));
    System.out.println(six(1,2,3,4,5,6));
 }
}
