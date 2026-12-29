package demo;
class Accumulator {
    private int total = 3;
    static int created = 0;
    Accumulator(int n) {
        this.total = n;
        created = created + 1;
    }
    int add(int n) {
        this.total = this.total + n;
        return total;
    }
}
public class Objects {
    static int counter = 2;
    public static void main(String[] args) {
        Accumulator acc = new Accumulator(5);
        int s = 0;
        for (int i=0; i<10; i++) {
            if (i == 2) continue;
            if (i == 5) break;
            s += acc.add(i);
        }
        boolean pass = s == 32 || s == 31;
        System.out.println(s);
        System.out.println(Accumulator.created);
        System.out.println(counter);
        System.out.println(pass);
        System.out.println(args.length);
        System.out.println("A🌍".length());
        System.out.println("A🌍".charAt(0));
        System.out.println("hello".substring(1,4));
        String[] list = new String[2];
        list[0] = "Dragon";
        System.out.println(list[0]);
        System.out.println(list[1]);
        int big = 2147483647;
        System.out.println(big + 1);
        System.out.println(-7 / 3);
        System.out.println(-7 % 3);
        System.out.println(Math.abs(-2147483648));
        System.out.println(Integer.parseInt("-123"));
    }
}
