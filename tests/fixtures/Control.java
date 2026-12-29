public class Control {
 public static void main(String[] args) {
   int[] a=new int[4]; a[0]=2; a[1]=3; a[2]=7; a[3]=8;
   int total=0;
   for(int n:a) {
     switch(n) {
     case 2: total+=5; break;
     case 3: continue;
     case 7: total+=2;
     default: total+=1;
     }
     total+=10;
   }
   System.out.println(total);
 }
}
