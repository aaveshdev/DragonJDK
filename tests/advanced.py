"""Compatibility checks for inheritance, exceptions, dependency compilation and libraries.
Python and reference Java are only needed for testing.
"""
from pathlib import Path
import argparse, tempfile, subprocess, shutil, os, zipfile
root=Path(__file__).resolve().parents[1]
fixtures=root/'tests'/'fixtures'
parser=argparse.ArgumentParser()
parser.add_argument('--require-reference',action='store_true')
parser.add_argument('--tool',type=Path,default=root/'bin'/'dragonjdk')
args=parser.parse_args()
tool=args.tool.resolve()
reference=shutil.which('java')
if args.require_reference and not reference:raise SystemExit('reference JDK unavailable')
env=dict(os.environ,PATH='')
count=0
def invoke(*args,valid=True):
    global count
    r=subprocess.run([str(tool),*map(str,args)],cwd=tmp,env=env,text=True,encoding='utf-8',capture_output=True,timeout=30)
    assert (r.returncode==0)==valid,(args,r.returncode,r.stdout,r.stderr)
    count+=1
    return r.stdout+r.stderr
def ref(*args):
    r=subprocess.run([reference,*map(str,args)],cwd=tmp,text=True,encoding='utf-8',capture_output=True,timeout=40)
    assert r.returncode==0,(args,r.returncode,r.stdout,r.stderr)
    return r.stdout
with tempfile.TemporaryDirectory(prefix='dragonjdk-advanced-') as d:
    tmp=Path(d)
    out=tmp/'out'; ext=tmp/'external'; lib=tmp/'lib'; client=tmp/'client'
    bridge=tmp/'CompileReference.java'
    bridge.write_text('import javax.tools.ToolProvider; class CompileReference { public static void main(String[] args) { System.exit(ToolProvider.getSystemJavaCompiler().run(null,null,null,args)); }}')
    cases={'Hierarchy':'18\n11\n7\nchild\n','Errors':'oops\n/ by zero\njava.lang.Exception: checked\n','Collections':'[A, c, b]\nc\nA\nb\nV\nN\ntrue\ndefault\n{x=V, null=N}\ntrue\n2\ntrue\nfalse\nbounds\nyes\n-56\n1\n-4\n9223372036854775807\n32894\n','Control':'39\n','Finally':'cleanup\n10\n20\ninner\nouter\n30\ncaught\n40\nexception cleanup\nx\n1\nloop 1\nloop 2\n3\nloop 3\nloop 4\n','Arrays2':'ok\ntrue\n2\nstore\n-1\n127\ntrue\n','Floats':'0.1\n0.3\n0.30000001192092896\n2.5\nInfinity\nNaN\n-0.0\n3.5\n3\ntrue\n'}
    sources=[fixtures/(name+'.java') for name in cases]
    invoke('javac','-d',out,*sources)
    if reference:
        ref(bridge,'-d',ext,*sources)
    for name,expected in cases.items():
        assert invoke('java','-cp',out,name)==expected
        if reference:
            assert ref('-Xverify:all','-cp',out,name)==expected
            assert invoke('java','-cp',ext,name)==expected
        print('PASS',name,'(source and classfile interoperability)')
    invoke('javac','-d',lib,fixtures/'ExternalBase.java')
    for dep in ('directory','jar','compressed-jar','external-jdk'):
        if dep=='directory': path=lib
        elif dep=='external-jdk':
            if not reference:continue
            path=tmp/'reference-lib'
            ref(bridge,'-d',path,fixtures/'ExternalBase.java')
        elif dep=='jar':
            path=tmp/'lib.jar'
            invoke('jar','cf',path,'-C',lib,'.')
        else:
            path=tmp/'compressed.jar'
            with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
                z.write(lib/'lib/ExternalBase.class','lib/ExternalBase.class')
        invoke('javac','-cp',path,'-d',client,fixtures/'ExternalClient.java')
        cp=os.pathsep.join(map(str,[client,path]))
        assert invoke('java','-cp',cp,'client.ExternalClient')=='42\ndependency\n'
        if reference:assert ref('-Xverify:all','-cp',cp,'client.ExternalClient')=='42\ndependency\n'
        print('PASS separate dependency compile and run:',dep)
    # Exercise IEEE-754 binary32 conversion including subnormals and special values.
    import random
    rng=random.Random(12345)
    samples=[0,1,0x7fffff,0x800000,0x7f7fffff,0x7f800000,0x7fc00000,0xff800000,0x80000000,0x80000001]
    samples.extend(rng.getrandbits(32) for _ in range(256))
    def i32(x):return x if x<0x80000000 else x-0x100000000
    f32=tmp/'FloatBits.java'
    f32.write_text('public class FloatBits { public static void main(String[] a) {'+'\n'.join(f'System.out.println(Float.floatToIntBits(Float.intBitsToFloat({i32(x)})));' for x in samples)+'}}')
    expected=''.join(str(i32(0x7fc00000 if (x&0x7f800000)==0x7f800000 and (x&0x7fffff) else x))+'\n' for x in samples)
    invoke('javac','-d',out,f32)
    assert invoke('java','-cp',out,'FloatBits')==expected
    if reference:
        assert ref('-Xverify:all','-cp',out,'FloatBits')==expected
        ref(bridge,'-d',ext,f32)
        assert invoke('java','-cp',ext,'FloatBits')==expected
    print('PASS',len(samples),'binary32 bit-pattern conversions')
    for bad,expected in [
        ('class Bad extends Missing {}','missing superclass'),
        ('class Bad extends Bad {}','cyclic inheritance'),
        ('interface A {} class Bad extends A {}','cannot extend interface'),
        ('class A {} class Bad implements A {}','not an interface'),
        ('interface A { int f(); } class Bad implements A {}','unimplemented abstract'),
        ('class Bad { void f() {switch(1){case 1:break;case 1:break;}} }','duplicate switch'),
    ]:
        source=tmp/'Bad.java';source.write_text(bad)
        assert expected in invoke('javac','-d',tmp/'bad',source,valid=False)
    print('PASS invalid hierarchy and switch diagnostics')
    source=tmp/'MoreErrors.java'
    source.write_text('''public class MoreErrors {
      static int fail() {throw new IllegalArgumentException("bad");}
      public static void main(String[] args) {
        try {try {fail();} catch (ArithmeticException e) {System.out.println("wrong");}} catch (RuntimeException e) {System.out.println(e.getMessage());}
        try {Integer.parseInt("abc");} catch (NumberFormatException e) {System.out.println("parse");}
        try {Object o="x"; MoreErrors e=(MoreErrors)o;} catch (ClassCastException e) {System.out.println("cast");}
        try {String s=null; s.length();} catch (NullPointerException e) {System.out.println("null");}
        try {int[] a=new int[-1];} catch (NegativeArraySizeException e) {System.out.println("size");}
      }
    }''')
    invoke('javac','-d',out,source)
    expected='bad\nparse\ncast\nnull\nsize\n'
    assert invoke('java','-cp',out,'MoreErrors')==expected
    if reference:
        assert ref('-Xverify:all','-cp',out,'MoreErrors')==expected
        ref(bridge,'-d',ext,source)
        assert invoke('java','-cp',ext,'MoreErrors')==expected
    print('PASS nested and propagated exceptions')
print(f'ALL OK ({count} DragonJDK tool invocations)')
