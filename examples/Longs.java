public class Longs {
    static long add(long a, long b) { return a + b; }
    public static void main(String[] args) {
        long a = 9223372036854775807L;
        long b = add(a, 1);
        System.out.println(b);
        System.out.println(a / 3);
        System.out.println(a % 3);
        System.out.println(b / -1);
        System.out.println(b % -1);
        System.out.println(b < -1);
        System.out.println(1L << 63);
        long[] data = new long[3];
        data[0] = 9007199254740993L;
        data[1] = a;
        System.out.println(data[0] + 1);
        System.out.println(data[1] * 2);
        System.out.println(data[2]);
        System.out.println("exact " + a);
        System.out.println(Long.parseLong("-9223372036854775808"));
        System.out.println(Math.max(a, b));
    }
}
