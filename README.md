<p align="center">
  <img src="assets/logo.svg" width="180" alt="DragonJDK logo: a dragon rising from a cup">
</p>

<h1 align="center">DragonJDK</h1>

DragonJDK is a set of Java tools written in [Dragon](https://github.com/aaveshdev/dragon): a Java compiler, a virtual
machine, and `jexe`, which turns a Java program into an executable. It builds straight to machine code and does not use
OpenJDK, GCC or Clang to compile or run your programs.

```java
public class Hello {
    public static void main(String[] args) {
        System.out.println("Hello from DragonJDK");
    }
}
```

```sh
bin/javac -d out Hello.java
bin/java -cp out Hello
```

**Version 0.1.0 is the first release, and a preview.** It supports a part of Java, listed [below](#what-works), and is not a replacement for a
full JDK. Run only code you trust with it: the class file checks are not complete enough to protect you from hostile files.

## Install

Download the zip for your system from [Releases](https://github.com/aaveshdev/DragonJDK/releases), unpack it, and add its
`bin` folder to `PATH`.

| System | Status |
|---|---|
| Linux x64 | Tested |
| Linux ARM64 | Built, not yet tested on a device |
| Windows x64 | Built, not yet tested on a device |

`jexe` also needs [Dragon 1.0.9](https://dragon-lang.org/downloads). The other tools need nothing else.

## Tools

| Tool | What it does |
|---|---|
| `javac` | Compiles Java source to class files. Options: `-d`, `-cp`, `--boot-path` |
| `java` | Runs a class or a JAR. Options: `-cp`, `-jar`, `--jit`, `--jit-stats`, `--boot-path` |
| `jexe` | Makes an executable from Java source or a JAR |
| `jar` | Creates and lists JAR files: `cf`, `cfe`, `tf` |
| `javap` | Shows a class file, and its bytecode with `-c` |
| `javadoc` | Writes a plain HTML list of the API |
| `jdeps` | Lists the classes a class file uses |
| `verify` | Checks class files |

On Windows the tools are `.cmd` files with the same names.

## Java to an executable

```sh
bin/jexe --main Hello -o hello examples/Hello.java
./hello
```

The computer that runs `hello` needs neither Java nor Dragon. There are two modes:

| | Default | `--native` |
|---|---|---|
| How it runs | Bytecode, with DragonJDK's virtual machine inside the executable | Java compiled to machine code |
| Input | Java source or a JAR | Java source |
| Supports | Everything in [What works](#what-works) except JAR resources | The small subset below |
| `fib(21)`, including startup | 2473 ms | 2.7 ms |

The times are the median of nine runs of `examples/NativeBench.java` on one Linux x64 machine. They compare the two modes
with each other, and say nothing about OpenJDK.

`--native` takes one class with static methods. It supports `int`, `boolean`, `String` and `int[]`, arithmetic, recursion,
`if`, `while`, `for`, `break`, `continue`, string joining and `println`. Anything else stops the build with an error.

```sh
bin/jexe --native --main Hello -o hello examples/Hello.java
bin/jexe --native --main Hello --target windows-x64 -o hello.exe examples/Hello.java
bin/jexe --jar app.jar -o app
```

Targets are `linux-x64`, `linux-arm64` and `windows-x64`. `jexe` looks for Dragon in `DRAGON_HOME`, `~/.dragon` and `PATH`,
or takes it from `--dragon /path/to/dragon`.

## What works

| Area | Supported | Not yet |
|---|---|---|
| Language | Classes, interfaces, inheritance, all primitive types, arrays, exceptions with `finally`, integer `switch`, enhanced `for`, `var` | Records, enums, sealed and nested classes, patterns, switch expressions, text blocks, modules |
| Generics | Generic classes and methods, simple inference, `<>` | Bounds, wildcards, full inference |
| Lambdas | Expression and block bodies, captured locals | Typed parameters, method references, capturing `this` |
| Annotations | Declaring them, values, checking for them at run time | Reading values at run time, processors |
| Library | Common parts of `String`, the number classes, `Objects`, lists, maps and iterators | Most of the Java library, including I/O and networking |
| Threads | `Thread`, `Runnable`, `start`, `join`, `sleep`, `synchronized` | `wait`/`notify`, interruption, `java.util.concurrent`, the full Java memory model |
| Reflection | Class information, finding and calling public methods | Fields, constructors, class loaders |
| JNI | Static methods with up to four primitive arguments, Linux x64 only | Objects, strings, arrays, callbacks |
| JIT | Static methods that use `int`, Linux x64 only | Everything else, which runs in the interpreter |

`javac` writes version 49 class files, which OpenJDK 21 also runs. `java` reads class files made by OpenJDK as long as they
stay within the features above.

### Classes from OpenJDK

A few library classes can be taken from an installed OpenJDK 21. `Optional`, `OptionalInt`, `OptionalLong` and
`OptionalDouble` are tested:

```sh
/path/to/jdk-21/bin/java tools/ImportOpenJdk.java boot java.base/java/util/Optional.class
bin/javac --boot-path boot -d out Main.java
bin/java --boot-path boot -cp out Main
```

Importing all of `java.base` works, but most of it does not run yet. Imported classes keep OpenJDK's licence, so check its
terms before you distribute them.

## Build

You need Linux (WSL works) and [Dragon 1.0.9](https://dragon-lang.org/downloads).

```sh
./build.sh                # this computer, into bin/
./build.sh windows-x64    # another system, into dist/windows-x64/bin/
```

Set `DRAGON=/path/to/dragon` if Dragon is not in `PATH` or `~/.dragon`.

## Test

The tests need Python 3. With OpenJDK 21 installed, they also run every program on both and compare the results.

```sh
python3 tests/check.py --require-reference
python3 tests/advanced.py --require-reference
python3 tests/milestone.py --require-reference --require-jni
python3 tests/executables.py
```

`--require-jni` needs a C compiler for a small test library.

## Source

| File in `src` | Contents |
|---|---|
| `main.dgn` | Command line |
| `parser.dgn`, `compiler.dgn` | Java source to class files |
| `classfile.dgn`, `verify.dgn` | Reading and checking class files |
| `vm.dgn`, `reflect.dgn`, `threads.dgn` | Virtual machine |
| `jit.dgn`, `jni.dgn` | Machine code at run time, native libraries |
| `executable.dgn`, `native.dgn` | `jexe` |
| `jars.dgn`, `deflate.dgn` | JAR files |
| `common.dgn`, `devtools.dgn` | Shared helpers, `jdeps` and `javadoc` |

When you add a Java feature, add a test that works, one that must fail, and compare both with OpenJDK. If a related form is
not supported, report an error instead of compiling it wrongly.

## Licence

DragonJDK is released under the [MIT licence](LICENSE). Executables made with it also contain Dragon's runtime, which has
its own [licence](https://github.com/aaveshdev/dragon/blob/main/LICENSE).

Java is a trademark of Oracle and its affiliates. DragonJDK is an independent project. It is not OpenJDK, is not
connected with Oracle, and is not certified as compatible with Java SE.
