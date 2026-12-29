package lib;
public class ExternalBase {
    protected int value;
    public ExternalBase(int n) {value=n;}
    public int get() {return value;}
    public static String message() {return "dependency";}
}
