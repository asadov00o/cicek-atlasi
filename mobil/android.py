"""Minimal Android WebView application. DEX 035 and binary XML writer for this project."""
from struct import pack,unpack_from
import hashlib,zlib,zipfile,io,subprocess,base64,json
from pathlib import Path
def H(*a):return pack('<'+'H'*len(a),*a)
def I(*a):return pack('<'+'I'*len(a),*a)
def Q(i):return pack('<Q',i)
def u(i):return bytes([i]) if i<128 else bytes([128|i&127])+u(i>>7)
def pad(b):return b+b'\0'*(-len(b)%4)
def lp(b):return I(len(b))+b
NA=0xffffffff
def manifest():
    ids={'label':0x1010001,'theme':0x1010000,'name':0x1010003,'exported':0x1010010,
         'minSdkVersion':0x101020c,'versionCode':0x101021b,'versionName':0x101021c,'targetSdkVersion':0x1010270,
         'allowBackup':0x1010280}
    names=sorted(ids,key=ids.get)
    strings=names.copy()
    def ix(s):
        if s not in strings:strings.append(s)
        return strings.index(s)
    def chunk(t,size,b):return H(t,size)+I(len(b)+8)+b
    ns=ix('http://schemas.android.com/apk/res/android')
    def node(t,b):return chunk(t,16,I(1,NA)+b)
    def tag(name,attrs={},body=b''):
        data=b''
        for k,val in sorted(attrs.items(),key=lambda a:ids.get(a[0],0)):
            typ,n=(3,ix(val)) if isinstance(val,str) else val
            data+=I(ns if k in ids else NA,ix(k),n if typ==3 else NA)+H(8,typ<<8)+I(n)
        item=I(NA,ix(name))
        return node(258,item+H(20,20,len(attrs),0,0,0)+data)+body+node(259,item)
    pair=I(ix('android'),ns)
    intent=tag('intent-filter',{},tag('action',{'name':'android.intent.action.MAIN'})+tag('category',{'name':'android.intent.category.LAUNCHER'}))
    act=tag('activity',{'name':'tr.cicekatlasi.Main','exported':(18,NA)},intent)
    app=tag('application',{'label':'Çiçek Atlası','theme':(1,0x0103000c),'allowBackup':(18,0)},act)
    body=tag('manifest',{'package':'tr.cicekatlasi','versionCode':(16,1),'versionName':'1.0'},tag('uses-sdk',{'minSdkVersion':(16,26),'targetSdkVersion':(16,34)})+app)
    offsets=pool=b''
    for s in strings:
        offsets+=I(len(pool));pool+=H(len(s))+s.encode('utf-16le')+H(0)
    sp=chunk(1,28,I(len(strings),0,0,28+len(offsets),0)+offsets+pad(pool))
    return chunk(3,8,sp+chunk(384,8,I(*[ids[s] for s in names]))+node(256,pair)+body+node(257,pair))
def dex():
    A='Landroid/app/Activity;';M='Ltr/cicekatlasi/Main;';C='Ltr/cicekatlasi/Picker;'
    W='Landroid/webkit/WebView;';B='Landroid/webkit/WebChromeClient;';S='Landroid/webkit/WebSettings;'
    F=B[:-1]+'$FileChooserParams;';V='Landroid/webkit/ValueCallback;';T='Landroid/content/Intent;'
    J='Ljava/lang/String;';O='Ljava/lang/Object;';R='[Landroid/net/Uri;'
    url='file:///android_asset/index.html'
    methods=set();fields=[(M,'callback',V),(C,'owner',M)]
    def method(cl,name,r='V',*args):
        m=(cl,name,(r,args));methods.add(m);return m
    def init(cl,*args):return method(cl,'<init>','V',*args)
    code={}
    def build():
        def call(op,m,*regs):
            return [op+len(regs)*4096,mi.get(m,0),sum(r<<(4*i) for i,r in enumerate(regs))]
        def obj(r,t):return [0x22+r*256,ti.get(t,0)]
        def string(r,s):return [0x1a+r*256,si.get(s,0)]
        def field(op,r,q,f):return [op+(r<<8)+(q<<12),fi.get(fields[f],0)]
        # v4=this, v5=bundle
        code[init(M)]=(1,1,call(112,init(A),0)+[14])
        code[init(C,M)]=(2,2,call(112,init(B),0)+field(0x5b,1,0,1)+[14])
        on=method(M,'onCreate','V','Landroid/os/Bundle;')
        code[on]=(6,2,call(111,(A,*on[1:]),4,5)+obj(0,W)+call(112,init(W,'Landroid/content/Context;'),0,4)
          +call(110,method(W,'getSettings',S),0)+[0x010c,0x1212]
          +call(110,method(S,'setJavaScriptEnabled','V','Z'),1,2)
          +obj(1,C)+call(112,init(C,M),1,4)+call(110,method(W,'setWebChromeClient','V',B),0,1)
          +call(110,method(A,'setContentView','V','Landroid/view/View;'),4,0)
          +string(1,url)+call(110,method(W,'loadUrl','V',J),0,1)+[14])
        methods.add((A,*on[1:]))
        # v3=this, v4=webview, v5=callback, v6=params
        code[method(C,'onShowFileChooser','Z',W,V,F)]=(7,4,
          field(0x54,0,3,1)+field(0x5b,5,0,0)+call(110,method(F,'createIntent',T),6)+[0x010c,0x1212]
          +call(110,method(A,'startActivityForResult','V',T,'I'),0,1,2)+[0x020f])
        # v2=this, v3=requestCode, v4=resultCode, v5=intent
        rest=call(113,method(F,'parseResult',R,'I',T),4,5)+[0x010c]+call(114,method(V,'onReceiveValue','V',O),0,1)+[0x0112]+field(0x5b,1,2,0)
        code[method(M,'onActivityResult','V','I','I',T)]=(6,4,field(0x54,0,2,0)+[0x38,len(rest)+2]+rest+[14])
    mi={};ti={};si={};fi={};build()
    types=set();strings={url}
    def short(p):return ''.join(t[0] if len(t)==1 else 'L' for t in (p[0],*p[1]))
    for cl,n,p in methods:
        strings.update([n,short(p)]);types.update([cl,p[0],*p[1]])
    for cl,n,t in fields:strings.add(n);types.update([cl,t])
    def ids(seq):return {k:i for i,k in enumerate(seq)}
    si=ids(sorted(strings|types));ti=ids(sorted(types))
    pi=ids(sorted(set(p for _,_,p in methods)))
    fi=ids(sorted(fields));mi=ids(sorted(methods));build()
    classes={M:A,C:B}
    pos=112;header=b''
    for table,width in [(si,4),(ti,4),(pi,12),(fi,8),(mi,8),(classes,32)]:
        header+=I(len(table),pos);pos+=len(table)*width
    start=pos;buf=bytearray();sections=[]
    def put(k,b,align=False):
        if align:buf.extend(b'\0'*(-len(buf)%4))
        off=start+len(buf)
        if not sections or sections[-1][0]!=k:sections.append([k,0,off])
        sections[-1][1]+=1;buf.extend(b);return off
    st=b''.join(I(put(0x2002,u(len(s))+s.encode()+b'\0')) for s in si)
    ty=b''.join(I(si[t]) for t in ti)
    lists={a:put(0x1001,I(len(a))+H(*(ti[t] for t in a)),True) for a in sorted(set(a for _,a in pi if a))}
    pr=b''.join(I(si[short((r,a))],ti[r],lists.get(a,0)) for r,a in pi)
    fs=b''.join(H(ti[c],ti[t])+I(si[n]) for c,n,t in fi)
    ms=b''.join(H(ti[c],pi[p])+I(si[n]) for c,n,p in mi)
    offsets={m:put(0x2001,H(reg,ins,3,0)+I(0,len(words))+H(*words),True) for m,(reg,ins,words) in code.items()}
    defs=b''
    for cl in sorted(classes):
        direct=[m for m in mi if m in code and m[0]==cl and m[1]=='<init>']
        virtual=[m for m in mi if m in code and m[0]==cl and m[1]!='<init>']
        field_id=next(i for f,i in fi.items() if f[0]==cl)
        b=u(0)+u(1)+u(len(direct))+u(len(virtual))+u(field_id)+u(1)
        for group in [direct,virtual]:
            last=0
            for m in group:
                b+=u(mi[m]-last)+u(0x10001 if m in direct else 1)+u(offsets[m]);last=mi[m]
        defs+=I(ti[cl],1,ti[classes[cl]],0,NA,0,put(0x2000,b),0)
    buf=pad(bytes(buf));mp=start+len(buf)
    entries=[(0,1,0)]+[(j+1,*unpack_from('<II',header,j*8)) for j in range(6)]+sections+[(0x1000,1,mp)]
    buf+=I(len(entries))+b''.join(I(*e) for e in entries)
    tail=I(start+len(buf),112,0x12345678,0,0,mp)+header+I(len(buf),start)+st+ty+pr+fs+ms+defs+buf
    tail=hashlib.sha1(tail).digest()+tail
    return b'dex\n035\0'+I(zlib.adler32(tail))+tail

def sign(blob):
    eocd=blob[-22:]
    assert eocd[:4]==b'PK\x05\x06'
    off=unpack_from('<I',eocd,16)[0]
    a,b=blob[:off],blob[off:-22]
    def sha(msg):return hashlib.sha256(msg).digest()
    chunks=[part[i:i+1048576] for part in (a,b,eocd) for i in range(0,len(part),1048576)]
    digest=sha(b'\x5a'+I(len(chunks))+b''.join(sha(b'\xa5'+lp(c)) for c in chunks))
    p=subprocess.Popen(['pwsh','-NoProfile','-File',str(Path(__file__).with_name('imza.ps1'))],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    cert,key=[base64.b64decode(p.stdout.readline()) for _ in range(2)]
    alg=I(0x0103)
    msg=lp(lp(alg+lp(digest)))+lp(lp(cert))+lp(b'')
    sig=base64.b64decode(p.communicate(base64.b64encode(msg)+b'\n')[0])
    assert len(sig)==256 and p.returncode==0
    signer=lp(msg)+lp(lp(alg+lp(sig)))+lp(key)
    pair=I(0x7109871a)+lp(lp(signer))
    size=Q(len(pair)+32)
    block=size+Q(len(pair))+pair+size+b'APK Sig Block 42'
    return a+block+b+eocd[:16]+I(off+len(block))+eocd[20:]
if __name__=='__main__':
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('AndroidManifest.xml',manifest())
        z.writestr('classes.dex',dex())
        z.write('Cicek.html','assets/index.html')
    apk=sign(buf.getvalue())
    assert zipfile.ZipFile(io.BytesIO(apk)).testzip() is None
    Path('CicekAtlasi.apk').write_bytes(apk)
    print(len(apk))
