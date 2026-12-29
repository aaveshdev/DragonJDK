// MIT-licensed extraction utility; no OpenJDK implementation sources copied.
// Run with an explicitly selected OpenJDK 21 installation for preparation only.
import java.net.URI;
import java.nio.file.*;
import java.util.List;
public class ImportOpenJdk {
    public static void main(String[] args) throws Exception {
        if (args.length < 1) throw new IllegalArgumentException("Usage: java tools/ImportOpenJdk.java OUT [module[/class.class] ...]");
        Path out=Path.of(args[0]).toAbsolutePath().normalize();
        FileSystem fs=FileSystems.getFileSystem(URI.create("jrt:/"));
        Path modules=fs.getPath("/modules");
        List<String> requested=args.length==1?List.of("java.base"):List.of(args).subList(1,args.length);
        int count=0;
        for (String spec:requested) {
            Path source=modules.resolve(spec).normalize();
            if(!source.startsWith(modules)||!Files.exists(source))throw new IllegalArgumentException("Missing module or class: "+spec);
            try(var stream=Files.walk(source)) {
                for(Path p:stream.filter(Files::isRegularFile).toList()) {
                    if(!p.toString().endsWith(".class")||p.getFileName().toString().equals("module-info.class"))continue;
                    Path rel=modules.relativize(p);
                    Path dest=out.resolve(rel.subpath(1,rel.getNameCount()).toString()).normalize();
                    if(!dest.startsWith(out))throw new IllegalArgumentException("Invalid class path");
                    Files.createDirectories(dest.getParent());
                    if(Files.exists(dest)&&Files.mismatch(dest,p)!=-1)throw new IllegalStateException("Conflicting class: "+dest);
                    Files.copy(p,dest,StandardCopyOption.REPLACE_EXISTING);count++;
                }
            }
        }
        Files.createDirectories(out);
        Files.writeString(out.resolve("OPENJDK-IMPORT.txt"),"Imported locally from "+System.getProperty("java.vendor")+" "+System.getProperty("java.version")+"\n"+String.join("\n",requested)+"\nKeep original OpenJDK license notices and source obligations if redistributing.\n");
        System.out.println("Imported "+count+" class files into "+out);
    }
}
