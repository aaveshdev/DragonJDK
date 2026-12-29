"""Verify standalone executable generation, no JVM/Dragon executable on PATH."""
import os, pathlib, shutil, subprocess, tempfile, sys
root=pathlib.Path(__file__).resolve().parents[1]
dragon=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else shutil.which("dragon") or pathlib.Path.home()/".dragon/dragon").resolve()
env=dict(os.environ,DRAGON_HOME=str(dragon.parent),PATH="")
tool=root/"bin/dragonjdk"
def run(*args, ok=True):
    r=subprocess.run([str(a) for a in args],env=env,capture_output=True,text=True,timeout=60)
    assert (r.returncode==0)==ok, (args,r.returncode,r.stdout,r.stderr)
    return r.stdout
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d)
    hello=root/"examples/Hello.java"
    native=root/"examples/NativeDemo.java"
    run(tool,"jexe","--main","Hello","-o",d/"hello",hello)
    assert run(d/"hello")=="sum=81\nDragon Java! नमस्ते 🌍\n"
    assert (d/"hello").read_bytes()[:4]==b"\x7fELF"
    run(tool,"javac","-d",d/"classes",hello)
    run(tool,"jar","cfe",d/"hello.jar","Hello","-C",d/"classes",".")
    run(tool,"jexe","--jar",d/"hello.jar","-o",d/"fromjar")
    (d/"hello.jar").unlink()
    assert run(d/"fromjar")==run(d/"hello")
    run(tool,"jexe","--native","--main","NativeDemo","-o",d/"native",native)
    assert run(d/"native")=="68\n-2147483648\n-2\n-1\nNative Java!\n"
    assert (d/"native").stat().st_size < (d/"hello").stat().st_size
    run(tool,"jexe","--native","--main","Hello","-o",d/"hello-native",hello)
    assert run(d/"hello-native")==run(d/"hello")
    run(tool,"jexe","--native","--main","Longs","-o",d/"unsupported",root/"examples/Longs.java",ok=False)
    assert not (d/"unsupported").exists()
    for target,magic in [("windows-x64",b"MZ"),("linux-arm64",b"\x7fELF")]:
        for name,src,opts in [("Hello",hello,[]),("NativeDemo",native,["--native"])]:
            out=d/(name+target+(".exe" if target.startswith("windows") else ""))
            run(tool,"jexe",*opts,"--main",name,"--target",target,"-o",out,src)
            assert out.read_bytes().startswith(magic)
print("PASS Java source and JAR standalone, direct AOT, rejection, Windows x64 and Linux ARM64 cross-builds")
