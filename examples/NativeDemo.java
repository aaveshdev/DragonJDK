public class NativeDemo {
    static int fib(int n) {
        if (n < 2) return n;
        return fib(n-1) + fib(n-2);
    }
    public static void main(String[] args) {
        int sum = 0;
        for (int i=5; i<10; i++) {
            if (i == 7) continue;
            sum += fib(i);
        }
        System.out.println(sum);
        System.out.println(2147483647+1);
        System.out.println(-7/3);
        System.out.println(-7%3);
        System.out.println("Native Java!");
    }
}
