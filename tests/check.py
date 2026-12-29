"""Regression and interoperability suite. Python is testing-only."""
from pathlib import Path
import argparse, os, shutil, struct, subprocess, tempfile, zipfile, random
root = Path(__file__).resolve().parents[1]
p = argparse.ArgumentParser()
p.add_argument('--tool', type=Path, default=root/'bin'/'dragonjdk')
p.add_argument('--require-reference', action='store_true')
args=p.parse_args()
tool=args.tool.resolve()
if not tool.is_file():raise SystemExit(f'missing tool: {tool}')
reference=shutil.which('java')
if args.require_reference and not reference:raise SystemExit('Reference Java missing')
env=dict(os.environ,PATH='')
cases={
    'Hello':'sum=81\nDragon Java! नमस्ते 🌍\n',
    'demo.Objects':'33\n1\n2\nfalse\n2\n3\nA\nell\nDragon\nnull\n-2147483648\n-2\n-1\n-2147483648\n-123\n',
    'Library':'[-2, 0, 5, 5]\n3\ntrue\nHello true!\n',
    'Longs':'-9223372036854775808\n3074457345618258602\n1\n-9223372036854775808\n0\ntrue\n-9223372036854775808\n9007199254740994\n-2\n0\nexact 9223372036854775807\n-9223372036854775808\n9223372036854775807\n',
    'Doubles':'5.0\n3.25\nNaN\nInfinity\n-Infinity\n-0.0\nfalse\nfalse\nfalse\n3.375\n9.007199254740992E15\n'
}
passed=0
def run(*a, ok=True):
    global passed
    r=subprocess.run([str(tool), *map(str,a)], env=env,cwd=tmp, capture_output=True, text=True, encoding='utf-8',timeout=30)
    if ok:assert r.returncode==0,(a,r.returncode,r.stdout,r.stderr)
    else:assert r.returncode!=0,(a,r.stdout,r.stderr)
    passed+=1
    return r.stdout+r.stderr
def ref(*a):
    return subprocess.check_output([reference,*map(str,a)],cwd=tmp,encoding='utf-8',timeout=30)
def write(name,text):
    f=tmp/name
    f.write_text(text,encoding='utf-8')
    return f
with tempfile.TemporaryDirectory(prefix='dragonjdk-tests-') as directory:
    tmp=Path(directory)
    classes=tmp/'classes'
    files=sorted((root/'examples').glob('*.java'))
    run('javac','-d',classes,*files)
    for name,expected in cases.items():
        f=classes/(name.replace('.','/')+'.class')
        assert f.read_bytes()[:8]==bytes.fromhex('cafebabe00000031')
        assert run('java','-cp',classes,name,'one','two')==expected
        if reference:
            assert ref('-Xverify:all','-cp',classes,name,'one','two')==expected
        assert 'major version: 49' in run('javap','-c',f)
        print('PASS Dragon compiler + VM',name)
    jar=tmp/'hello.jar'
    run('jar','cfe',jar,'Hello','-C',classes,'.')
    with zipfile.ZipFile(jar) as z:
        assert z.testzip() is None
        assert 'Hello.class' in z.namelist()
    assert run('java','-jar',jar)==cases['Hello']
    assert run('java','-cp',jar,'Library')==cases['Library']
    assert 'META-INF/MANIFEST.MF' in run('jar','tf',jar)
    if reference:assert ref('-jar',jar)==cases['Hello']
    for level in (0,1,6,9):
        compressed=tmp/f'compressed-{level}.jar'
        with zipfile.ZipFile(compressed,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=level) as z:
            z.write(classes/'Hello.class','Hello.class')
            z.writestr('META-INF/MANIFEST.MF','Manifest-Version: 1.0\r\nMain-Class: Hello\r\n\r\n')
            z.writestr('payload.bin',bytes(range(256))*80+b'A'*3000)
        assert run('java','-jar',compressed)==cases['Hello']
    print('PASS stored and compressed JAR interoperability')
    # Generated arithmetic tests with Python exact-integer reference.
    rng=random.Random(13013)
    src=['public class Arithmetic { public static void main(String[] args) {']
    expected=[]
    for width,suffix,ty in [(32,'','int'),(64,'L','long')]:
        mask=(1<<width)-1
        def signed(n):
            n &= mask
            return n-(1<<width) if n>>(width-1) else n
        for i in range(50):
            a=rng.randrange(-(1<<(width-1)),1<<(width-1))
            b=rng.randrange(-(1<<(width-1)),1<<(width-1)) or 1
            if i==0:a,b=-(1<<(width-1)),-1
            q=(abs(a)//abs(b))*(-1 if (a<0)!=(b<0) else 1)
            src.append(f'{ty} a{width}_{i}={a}{suffix}; {ty} b{width}_{i}={b}{suffix};')
            for op,v in [('+',a+b),('-',a-b),('*',a*b),('/',q),('%',a-q*b),('>>>',(a&mask)>>(b&(width-1)))]:
                src.append(f'System.out.println(a{width}_{i} {op} b{width}_{i});')
                expected.append(str(signed(v)))
    src.append('}}')
    # Keep each method within the compiler's documented 255 local slots.
    # 100 int slots + 200 long slots exceed it; split into two classes.
    all_source='\n'.join(src)
    marker='long a64_0'
    cut=all_source.index(marker)
    int_source=all_source[:cut]+'}}'
    long_source='public class ArithmeticLong { public static void main(String[] args) {\n'+all_source[cut:]
    run('javac','-d',classes,write('Arithmetic.java',int_source),write('ArithmeticLong.java',long_source))
    assert run('java','-cp',classes,'Arithmetic').splitlines()==expected[:300]
    assert run('java','-cp',classes,'ArithmeticLong').splitlines()==expected[300:]
    if reference:
        assert ref('-Xverify:all','-cp',classes,'Arithmetic').splitlines()==expected[:300]
        assert ref('-Xverify:all','-cp',classes,'ArithmeticLong').splitlines()==expected[300:]
    print('PASS 600 exact signed integer arithmetic cases')
    f=write('Flow.java','''public class Flow {
        static int calls=0;
        static boolean bump() { calls=calls+1; return true; }
        public static void main(String[] args) {
            boolean b=false && bump();
            boolean c=true || bump();
            System.out.println(calls);
            int i=0; int n=0;
            while (i<8) { i++; if (i==2) continue; if(i==5) break; n+=i; }
            System.out.println(n);
        }
    }''')
    run('javac','-d',classes,f)
    assert run('java','-cp',classes,'Flow')=='0\n8\n'
    if reference:assert ref('-Xverify:all','-cp',classes,'Flow')=='0\n8\n'
    print('PASS short-circuit evaluation and loop control')
    for code,msg in [
        ('public class Bad { public static int f() { return true; }}','type mismatch'),
        ('public class Bad { public static int f() { int a=0; }}','missing return'),
        ('public class Bad { public static void f() { int a; }}','initializer required'),
        ('public class Bad { public static void f() { break; }}','outside loop'),
        ('public class Bad extends Missing {}','missing superclass'),
        ('public class Bad { static int x=2147483648; }','literal too large'),
    ]:
        assert msg in run('javac','-d',classes,write('Bad.java',code),ok=False)
        assert not (classes/'Bad.class').exists()
    for code,msg in [
        ('int[] a=new int[1]; System.out.println(a[1]);','ArrayIndexOutOfBoundsException'),
        ('int a=1; int b=0; System.out.println(a/b);','ArithmeticException'),
        ('String s=null; System.out.println(s.length());','NullPointerException'),
    ]:
        run('javac','-d',classes,write('BadRun.java','public class BadRun { public static void main(String[] args) { '+code+' } }'))
        assert msg in run('java','-cp',classes,'BadRun',ok=False)
    corrupted=tmp/'Corrupted.class';corrupted.write_bytes(b'\xca\xfe\xba\xbe')
    assert 'truncated' in run('javap',corrupted,ok=False)
    corruptzip=tmp/'bad.jar';raw=bytearray(jar.read_bytes());pos=30+struct.unpack_from('<H',raw,26)[0]+struct.unpack_from('<H',raw,28)[0];raw[pos]^=1;corruptzip.write_bytes(raw)
    assert 'checksum' in run('jar','tf',corruptzip,ok=False)
    print('PASS rejection of invalid source, runtime errors, truncated class and corrupt archive')
    if reference:
        bridge=write('CompileReference.java','''import javax.tools.ToolProvider;
class CompileReference {
    public static void main(String[] args) {
        var compiler=ToolProvider.getSystemJavaCompiler();
        if(compiler==null) System.exit(77);
        System.exit(compiler.run(null,null,null,args));
    }
}''')
        external=tmp/'external';external.mkdir()
        r=subprocess.run([reference,str(bridge),'-d',str(external),*map(str,files)],capture_output=True,text=True,timeout=60)
        if r.returncode!=0:
            if args.require_reference:raise AssertionError(r.stderr)
            print('SKIP reference source compilation (requires full JDK)',r.stderr[:160])
        else:
            for name,expected in cases.items():
                assert run('java','-cp',external,name,'one','two')==expected
                assert ref('-cp',external,name,'one','two')==expected
            print('PASS external JDK class files, including invokedynamic and wide values')
    else:
        print('SKIP independent OpenJDK interoperability')
print(f'ALL OK ({passed} tool invocations)')
