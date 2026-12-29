import java.util.OptionalInt;
import java.util.OptionalLong;
import java.util.OptionalDouble;
import java.util.Optional;
public class OpenLib {
 public static void main(String[] args) {
    OptionalInt n=OptionalInt.of(42);
    System.out.println(n.isPresent());
    System.out.println(n.getAsInt());
    System.out.println(OptionalInt.empty().orElse(17));
    Optional<String> o=Optional.of("Dragon");
    System.out.println(o.get().length());
    System.out.println(Optional.empty().isEmpty());
    System.out.println(Optional.empty().orElse("fallback"));
    System.out.println(OptionalLong.of(9007199254740993L).getAsLong());
    System.out.println(OptionalDouble.empty().orElse(2.5));
 }
}
