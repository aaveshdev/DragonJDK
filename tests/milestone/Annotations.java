import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.reflect.Method;
@Retention(RetentionPolicy.RUNTIME)
@interface Tag {String value() default "none";}
@Tag("dragon")
public class Annotations {
 @Deprecated public static void foo() {}
 public static void main(String[] args) throws Exception {
   var c=Annotations.class;
   System.out.println(c.isAnnotationPresent(Tag.class));
   System.out.println(Tag.class.isAnnotation());
   Method m=c.getDeclaredMethod("foo",new Class[0]);
   System.out.println(m.isAnnotationPresent(Deprecated.class));
   System.out.println(c.isAnnotationPresent(Deprecated.class));
 }
}
