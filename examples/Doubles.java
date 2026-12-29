public class Doubles {
    static double hyp(double a, double b) { return Math.sqrt(a*a+b*b); }
    public static void main(String[] args) {
        double x = hyp(3,4);
        System.out.println(x);
        System.out.println(1.25 + 2);
        System.out.println(0.0 / 0.0);
        System.out.println(1.0 / 0.0);
        System.out.println(-1.0 / 0.0);
        System.out.println(-0.0);
        System.out.println(0.0 / 0.0 < 1.0);
        System.out.println(0.0 / 0.0 > 1.0);
        System.out.println(0.0 / 0.0 == 0.0 / 0.0);
        double[] a = new double[2];
        a[0] = 1.5;
        a[1] = 2.25;
        System.out.println(a[0] * a[1]);
        System.out.println(9007199254740993L + 0.5);
    }
}
