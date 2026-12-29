import java.util.Arrays;
public class Library {
    public static void main(String[] args) {
        int[] a = new int[4];
        Arrays.fill(a, 5);
        a[2] = -2;
        a[3] = 0;
        Arrays.sort(a);
        System.out.println(Arrays.toString(a));
        System.out.println("A🌍B".indexOf("B"));
        System.out.println("abc".startsWith("a"));
        StringBuilder s = new StringBuilder("Hello ");
        s.append(true);
        s.append('!');
        System.out.println(s.toString());
    }
}
