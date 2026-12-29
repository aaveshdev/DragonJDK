public class Hello {
    public static int fib(int n) {
        if (n < 2) return n;
        return fib(n - 1) + fib(n - 2);
    }
    public static void main(String[] args) {
        int[] a = new int[5];
        int sum = 0;
        for (int i = 0; i < a.length; i++) {
            a[i] = fib(i+5);
            sum += a[i];
        }
        System.out.println("sum=" + sum);
        System.out.println("Dragon Java! नमस्ते 🌍");
    }
}
