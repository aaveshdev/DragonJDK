public class Threads {
 static int count=0;
 static synchronized void add() {count=count+1;}
 public static void main(String[] args) throws Exception {
   Thread a=new Thread(() -> {for(int i=0;i<100;i++) {Threads.add();}});
   Thread b=new Thread(() -> {for(int i=0;i<100;i++) {Threads.add();}});
   a.start(); b.start(); a.join(); b.join();
   System.out.println(count);
   Object lock=new Object();
   synchronized(lock) {synchronized(lock) {System.out.println("locked");}}
 }
}
