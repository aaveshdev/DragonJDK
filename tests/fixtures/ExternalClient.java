package client;
import lib.ExternalBase;
public class ExternalClient extends ExternalBase {
    public ExternalClient(int n) {super(n);}
    public int get() {return super.get()+2;}
    public static void main(String[] args) {
        ExternalBase b=new ExternalClient(40);
        System.out.println(b.get());
        System.out.println(ExternalBase.message());
    }
}
