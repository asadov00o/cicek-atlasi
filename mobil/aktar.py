"""Bu arşivdeki Keras ağırlıklarını bağımlılık gerektirmeden paketler."""
import base64, io, json, struct, zipfile
from pathlib import Path
here=Path(__file__).resolve().parent
z=zipfile.ZipFile(here.parent/'cicek_deneyi.zip')
m=zipfile.ZipFile(io.BytesIO(z.read('EfficientNetB0.keras')))
h=m.read('model.weights.h5')
def num(p,n=8): return int.from_bytes(h[p:p+n],'little')
def children(p):
    assert h[p:p+4]==b'TREE'
    for i in range(num(p+6,2)):
        a=num(p+32+i*16)
        if h[p+5]: yield from children(a)
        else:
            assert h[a:a+4]==b'SNOD'
            for j in range(num(a+6,2)): yield a+8+j*40
tensors={}
def visit(p,path):
    assert h[p]==1
    def messages(a,size):
        end=a+size
        while a+8<=end:
            k,n=num(a,2),num(a+2,2)
            b=a+8
            if k==16:yield from messages(num(b),num(b+8))
            else:yield k,b
            a=b+n
    for k,b in messages(p+16,num(p+8,4)):
        if k==17:
            heap=num(num(b+8)+24)
            for e in children(num(b)):
                name=h[heap+num(e):heap+num(e)+256].split(b'\0',1)[0].decode()
                if name!='optimizer':visit(num(e+8),path+'/'+name)
        if k==8:
            assert h[b:b+2]==b'\x03\x01'
            pos,n=num(b+2),num(b+10)
            tensors[path]=h[pos:pos+n]
visit(num(64),'')

layers=json.loads(m.read('config.json'))['config']['layers']
base=layers[3]['config']['layers']
weights=bytearray()
ops=[]
counts={}
index={}
for layer in base+[layers[-1]]:
    typ=layer['class_name']
    cfg=layer['config']
    if typ=='InputLayer':
        index[layer['name']]=-1
        continue
    args=layer['inbound_nodes'][0]['args']
    if isinstance(args[0],list):args=args[0]
    src=[len(ops)-1] if typ=='Dense' else [index[a['config']['keras_history'][0]] for a in args]
    index[layer['name']]=len(ops)
    key={'Normalization':'normalization','BatchNormalization':'batch_normalization',
         'Conv2D':'conv2d','DepthwiseConv2D':'depthwise_conv2d','Dense':'dense'}.get(typ)
    params=[]
    if key:
        i=counts.get(key,0)
        counts[key]=i+1
        path=('/layers/' if typ=='Dense' else '/layers/functional/layers/')+key+(f'_{i}' if i else '')+'/vars/'
        for j in range(4):
            if path+str(j) not in tensors:break
            buf=tensors.pop(path+str(j))
            params.append([len(weights)//4,len(buf)//4])
            weights.extend(buf)
    options={k:cfg[k] for k in ['padding','strides','epsilon','scale','activation','filters','kernel_size'] if k in cfg}
    ops.append([typ,src,params,options])
assert not tensors
labels=z.read('etiketler.txt').decode().splitlines()
code='const labels='+json.dumps(labels)+',graph='+json.dumps(ops,separators=(',',':'))+';\n'
code+='const encoded="'+base64.b64encode(weights).decode()+'";\n'
code+=(here/'model.js').read_text(encoding='utf8')
html=(here/'sayfa.html').read_text(encoding='utf8').replace('/*MODEL*/',code)
(here.parent/'Cicek.html').write_text(html,encoding='utf8')
print(len(ops),len(weights),labels)
