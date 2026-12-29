"""Generics, lambdas, reflection, threads, JIT and JNI. OpenJDK and a C compiler are only needed for testing."""
from pathlib import Path
import argparse, os, shutil, struct, subprocess, tempfile, time, statistics
root=Path(__file__).resolve().parents[1]
f=root/'tests'/'milestone'
p=argparse.ArgumentParser()
p.add_argument('--require-reference',action='store_true')
p.add_argument('--require-jni',action='store_true')
p.add_argument('--benchmark',action='store_true')
a=p.parse_args()
tool=root/'bin'/'dragonjdk'
java=shutil.which('java')
cc=shutil.which('gcc') or shutil.which('cc')
if a.require_reference and not java:raise SystemExit('OpenJDK missing')
if a.require_jni and not cc:raise SystemExit('C compiler for test fixture missing')
count=0
env=dict(os.environ,PATH='')
def run(*args,ok=True):
    global count
    r=subprocess.run([str(tool),*map(str,args)],cwd=tmp,env=env,text=True,capture_output=True,timeout=60)
    assert (r.returncode==0)==ok,(args,r.returncode,r.stdout,r.stderr)
    count+=1
    return r.stdout+r.stderr
def ref(*args):
    r=subprocess.run([java,*map(str,args)],cwd=tmp,text=True,capture_output=True,timeout=60)
    assert r.returncode==0,(args,r.returncode,r.stdout,r.stderr)
    return r.stdout
with tempfile.TemporaryDirectory(prefix='dragonjdk-milestone-') as d:
    tmp=Path(d);out=tmp/'out';native=tmp/'native';boot=tmp/'boot'
    bridge=tmp/'CompileRef.java'
    bridge.write_text('import javax.tools.ToolProvider; class CompileRef {public static void main(String[] a){System.exit(ToolProvider.getSystemJavaCompiler().run(null,null,null,a));}}')
    expected={
      'Generic':'6\nJava\n2\n3\n2\n',
      'Lambda':'27\n7\nHello\n16\n',
      'Reflection':'9\nReflection\njava.lang.Object\n8\ntrue\njava.lang.String\n',
      'Annotations':'true\ntrue\ntrue\nfalse\n',
      'Matrix':'42\nyes\n',
      'Threads':'200\nlocked\n',
    }
    files=[f/(name+'.java') for name in expected]
    run('javac','-d',out,*files)
    if java:ref(bridge,'-d',native,*files)
    for name,answer in expected.items():
        assert run('java','-cp',out,name)==answer
        if java:
            assert ref('-Xverify:all','-cp',out,name)==answer
            assert run('java','-cp',native,name)==answer
        print('PASS',name,'(source and classfile interoperability)')
    # Source type error and separate generic dependency metadata.
    bad=tmp/'BadGeneric.java';bad.write_text('import java.util.List; import java.util.ArrayList; class BadGeneric { void f(){List<String> l=new ArrayList<>(); l.add(9);}}')
    assert 'missing or ambiguous' in run('javac','-d',out,bad,ok=False)
    use=tmp/'UsesBox.java';use.write_text('public class UsesBox {public static void main(String[] a){Box<String> b=new Box<>("x"); System.out.println(b.get().length());}}')
    run('javac','-cp',out,'-d',out,use)
    assert run('java','-cp',out,'UsesBox')=='1\n'
    if java:
        ref(root/'tools'/'ImportOpenJdk.java',boot,*['java.base/java/util/'+n+'.class' for n in ('Optional','OptionalInt','OptionalLong','OptionalDouble')])
        run('javac','--boot-path',boot,'-d',out,f/'OpenLib.java')
        answer='true\n42\n17\n6\ntrue\nfallback\n9007199254740993\n2.5\n'
        assert run('java','--boot-path',boot,'-cp',out,'OpenLib')==answer
        assert ref('-Xverify:all','-cp',out,'OpenLib')==answer
        ref(bridge,'-d',native,f/'OpenLib.java')
        assert run('java','--boot-path',boot,'-cp',native,'OpenLib')==answer
        print('PASS imported OpenJDK Optional, OptionalInt, OptionalLong and OptionalDouble classfiles')
    run('javac','-d',out,f/'Hot.java')
    answer='-982065329\n33\n'
    assert run('java','-cp',out,'Hot')==answer
    assert run('java','--jit-stats','-cp',out,'Hot')==answer+'DragonJDK JIT: 2 compiled, 2 native calls\n'
    if java:
        assert ref('-Xverify:all','-cp',out,'Hot')==answer
        ref(bridge,'-d',native,f/'Hot.java')
        assert run('java','--jit-stats','-cp',native,'Hot')==answer+'DragonJDK JIT: 2 compiled, 2 native calls\n'
    print('PASS direct machine-code JIT (interpreter and reference parity)')
    if a.benchmark:
        for mode,extra in [('interpreter',[]),('JIT',['--jit'])]:
            timings=[]
            for _ in range(3):
                start=time.perf_counter();assert run('java',*extra,'-cp',out,'Hot')==answer;timings.append(time.perf_counter()-start)
            print(f'{mode} median process wall time: {statistics.median(timings)*1000:.3f} ms')
    # Verify mutation handling: locate code of the Hot.loop method and replace first opcode.
    raw=bytearray((out/'Hot.class').read_bytes());pos=8
    def u(n):
        global pos
        x=int.from_bytes(raw[pos:pos+n],'big');pos+=n;return x
    cp=[None];n=u(2)
    while len(cp)<n:
        tag=u(1)
        if tag==1:sz=u(2);cp.append(bytes(raw[pos:pos+sz]).decode('utf-8','replace'));pos+=sz
        elif tag in (5,6):pos+=8;cp.extend([None,None])
        else:pos+={3:4,4:4,7:2,8:2,9:4,10:4,11:4,12:4,15:3,16:2,17:4,18:4,19:2,20:2}[tag];cp.append(None)
    pos+=6;ni=u(2);pos+=2*ni
    def skip_members():
        for _ in range(u(2)):
            global pos
            pos+=6
            for _ in range(u(2)):pos+=2;length=u(4);pos+=length
    skip_members();codepos=None
    for _ in range(u(2)):
        u(2);name=cp[u(2)];u(2)
        for _ in range(u(2)):
            attr=cp[u(2)];length=u(4)
            if name=='loop' and attr=='Code':codepos=pos+8
            pos+=length
    assert codepos is not None
    assert 'Verified' in run('verify',out/'Hot.class')
    for opcode in (202,87):
        mutated=bytearray(raw);mutated[codepos]=opcode
        broken=tmp/f'bad-{opcode}.class';broken.write_bytes(mutated)
        assert 'VerifyError' in run('verify',broken,ok=False)
    print('PASS reserved opcode / stack underflow rejection')
    run('javadoc','-d',tmp/'docs',f/'Generic.java')
    assert 'Java API reference' in (tmp/'docs/index.html').read_text()
    assert 'Generic -> Box' in run('jdeps',out/'Generic.class')
    print('PASS developer tools')
    if cc:
        lib=tmp/'libnativecalc.so'
        subprocess.run([cc,'-shared','-fPIC','-O2',str(f/'nativecalc.c'),'-o',str(lib)],check=True)
        run('javac','-d',out,f/'NativeCalc.java')
        answer='42\n9007199254740996\n2.5\n65544\n'
        assert run('java','-cp',out,'NativeCalc',lib)==answer
        if java:
            assert ref('-Xverify:all','-cp',out,'NativeCalc',lib).splitlines()[:3]==answer.splitlines()[:3]
            ref(bridge,'-d',native,f/'NativeCalc.java')
            assert run('java','-cp',native,'NativeCalc',lib)==answer
        print('PASS JNI primitive calls and JNI 1.8 GetVersion stub')
    else: print('SKIP JNI C fixture compiler absent')
print(f'ALL OK ({count} DragonJDK tool invocations)')
