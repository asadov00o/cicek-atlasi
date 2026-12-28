import hashlib,struct,zipfile,zlib,base64,subprocess,io
from pathlib import Path
p=Path('CicekAtlasi.apk').read_bytes()
def n(b,o=0):return struct.unpack_from('<I',b,o)[0]
def take(b):return b[4:4+n(b)],b[4+n(b):]
cd=n(p,len(p)-6)
assert p[cd-16:cd]==b'APK Sig Block 42'
a=cd-8-struct.unpack_from('<Q',p,cd-24)[0]
assert n(p,a+16)==0x7109871a
signers,_=take(p[a+20:cd])
signer,empty=take(signers)
signed,tail=take(signer)
sigs,tail=take(tail)
pub,tail=take(tail)
sig,_=take(sigs)
assert not empty and not tail and n(sig)==259
sig,_=take(sig[4:])
digests,tail=take(signed)
certs,_=take(tail)
cert,_=take(certs)
digest,_=take(digests)
expected,_=take(digest[4:])
hashes=[]
for part in (p[:a],p[cd:-22],p[-22:-6]+struct.pack('<I',a)+p[-2:]):
    for i in range(0,len(part),2**20):
        c=part[i:i+2**20]
        hashes.append(hashlib.sha256(b'\xa5'+struct.pack('<I',len(c))+c).digest())
assert expected==hashlib.sha256(b'\x5a'+struct.pack('<I',len(hashes))+b''.join(hashes)).digest()
ps="""$ErrorActionPreference='Stop'
function Read-Bytes {return ,([Convert]::FromBase64String([Console]::ReadLine()))}
$c=[Security.Cryptography.X509Certificates.X509CertificateLoader]::LoadCertificate((Read-Bytes))
$r=[Security.Cryptography.X509Certificates.RSACertificateExtensions]::GetRSAPublicKey($c)
if([Convert]::ToBase64String($r.ExportSubjectPublicKeyInfo()) -ne [Console]::ReadLine()){exit 1}
if(!$r.VerifyData((Read-Bytes),(Read-Bytes),'SHA256',[Security.Cryptography.RSASignaturePadding]::Pkcs1)){exit 2}
"""
subprocess.run(['pwsh','-NoProfile','-Command',ps],input=b''.join(base64.b64encode(b)+b'\n' for b in (cert,pub,signed,sig)),check=True)
z=zipfile.ZipFile(io.BytesIO(p))
d=z.read('classes.dex')
assert n(d,32)==len(d) and zlib.adler32(d[12:])==n(d,8) and hashlib.sha1(d[32:]).digest()==d[12:32]
xml=z.read('AndroidManifest.xml')
assert n(xml,4)==len(xml)
for s in ['tr.cicekatlasi.Main','android.intent.action.MAIN','android.intent.category.LAUNCHER']:
    assert s.encode('utf-16le') in xml
assert z.read('assets/index.html')==Path('Cicek.html').read_bytes()
print('APK v2 digest, certificate signature, DEX checksum, launcher entries, embedded HTML OK')
