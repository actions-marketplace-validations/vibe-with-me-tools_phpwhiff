"""Compares token dumps of PHP_CodeSniffer and phpwhiff.
Usage: python3 -I tools/cmpdump.py BINARY PHPCS_DIR FILELIST [JOBS]"""
import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
binary,phpcs,lst=sys.argv[1:4]; jobs=int(sys.argv[4]) if len(sys.argv)>4 else 4
here=os.path.dirname(os.path.abspath(__file__))
files=[l for l in open(lst).read().split('\n') if l]
def run(chunk):
    a=subprocess.run(['php',here+'/dump.php',phpcs]+chunk,capture_output=True).stdout.split(b'\n== ')
    r=subprocess.run([binary,'--dump']+chunk,capture_output=True)
    b=r.stdout.split(b'\n== ')
    if r.returncode: print('crash',r.returncode,r.stderr[:300],len(b),chunk[len(b)-1:len(b)+1])
    bad=[]
    db={x.split(b'\n',1)[0].removeprefix(b'== '):x for x in b}
    for x in a:
        name=x.split(b'\n',1)[0].removeprefix(b'== ')
        y=db.get(name,b'')
        if x.strip()!=y.strip().removeprefix(b'== ') and x.removeprefix(b'== ').strip()!=y.removeprefix(b'== ').strip():
            la,lb=x.strip().split(b'\n'),y.strip().split(b'\n')
            k=next((i for i in range(1,min(len(la),len(lb))) if la[i]!=lb[i]),min(len(la),len(lb)))
            n=sum(p!=q for p,q in zip(la,lb))
            bad.append((name,n,la[k:k+1],lb[k:k+1]))
    return len(a),bad
size=40; chunks=[files[i:i+size] for i in range(0,len(files),size)]
total=0; bad=[]
with ThreadPoolExecutor(jobs) as ex:
    for n,b in ex.map(run,chunks): total+=n; bad+=b
print(total,'files,',len(bad),'differ')
for b in bad[:25]: print(b[0].decode(),b[1]); print('   php  ',b[2]); print('   whiff',b[3])
