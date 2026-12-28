let data;
function predict(input){
 if(!data){
   const bytes=typeof Uint8Array.fromBase64==="function"?Uint8Array.fromBase64(encoded):Uint8Array.from(atob(encoded),x=>x.charCodeAt(0));
   data=new Float32Array(bytes.buffer);
 }
 const tensors=[],uses=new Int32Array(graph.length);
 for(const [,src] of graph)for(const i of src)if(i>=0)uses[i]++;
 for(const [type,src,params,cfg] of graph){
  let [x,n,c]=src[0]<0?[input,224,3]:tensors[src[0]];
  let [a,b,m,v]=params.map(([i,len])=>data.subarray(i,i+len));
  let y=new Float32Array(x.length),d=c,s=n;
  switch(type){
   case 'Rescaling':
    for(let i=0;i<x.length;i++)y[i]=x[i]*(Array.isArray(cfg.scale)?cfg.scale[i%c]:cfg.scale);
    break;
   case 'Normalization':
    for(let i=0;i<x.length;i++)y[i]=(x[i]-a[i%c])/Math.sqrt(b[i%c]);
    break;
   case 'ZeroPadding2D':{
    const [[t,u],[l,r]]=cfg.padding;
    s=n+t+u;y=new Float32Array(s*s*c);
    for(let i=0;i<n;i++)y.set(x.subarray(i*n*c,(i+1)*n*c),((i+t)*s+l)*c);
    break;
   }
   case 'DepthwiseConv2D':
   case 'Conv2D':
   case 'Dense':{
    let k=cfg.kernel_size?.[0]||1,stride=cfg.strides?.[0]||1,pad=cfg.padding==='same'?k>>1:0;
    s=Math.floor((n+2*pad-k)/stride)+1;
    d=cfg.filters||(type==='Dense'?5:c);
    if(a.length!==k*k*c*(type==='DepthwiseConv2D'?1:d))throw Error('Ağırlık boyutu uyuşmuyor');
    y=new Float32Array(s*s*d);
    for(let row=0;row<s;row++)for(let col=0;col<s;col++){
     let dst=(row*s+col)*d;
     if(b)y.set(b,dst);
     for(let i=0;i<k;i++)for(let j=0;j<k;j++){
      let h=row*stride+i-pad,w=col*stride+j-pad;
      if(h<0||w<0||h>=n||w>=n)continue;
      let start=(h*n+w)*c,off=(i*k+j)*c;
      if(type==='DepthwiseConv2D'){
       for(let f=0;f<c;f++)y[dst+f]+=x[start+f]*a[off+f];
      }else{
       for(let f=0;f<c;f++){
        let val=x[start+f],p=(off+f)*d;
        for(let q=0;q<d;q++)y[dst+q]+=val*a[p+q];
       }
      }
     }
    }
    break;
   }
   case 'BatchNormalization':
    for(let j=0;j<c;j++){
     let scale=a[j]/Math.sqrt(v[j]+cfg.epsilon);
     for(let i=j;i<x.length;i+=c)y[i]=(x[i]-m[j])*scale+b[j];
    }
    break;
   case 'GlobalAveragePooling2D':
    s=1;y=new Float32Array(c);
    for(let i=0;i<x.length;i++)y[i%c]+=x[i];
    for(let j=0;j<c;j++)y[j]/=n*n;
    break;
   case 'Add':case 'Multiply':{
    let z=tensors[src[1]][0];
    for(let i=0;i<x.length;i++)y[i]=type==='Add'?x[i]+z[i]:x[i]*z[i%c];
    break;
   }
   case 'Activation':case 'Dropout':case 'Reshape':y=x;break;
   default:throw Error(type);
  }
  if(cfg.activation==='silu'||cfg.activation==='swish')for(let i=0;i<y.length;i++)y[i]/=1+Math.exp(-y[i]);
  else if(cfg.activation==='sigmoid')for(let i=0;i<y.length;i++)y[i]=1/(1+Math.exp(-y[i]));
  else if(cfg.activation==='softmax'){
   let max=Math.max(...y),sum=0;
   for(let i=0;i<d;i++)sum+=y[i]=Math.exp(y[i]-max);
   for(let i=0;i<d;i++)y[i]/=sum;
  }else if(cfg.activation&&cfg.activation!=='linear')throw Error(cfg.activation);
  tensors.push([y,s,d]);
  for(const i of src)if(i>=0&&!--uses[i])tensors[i]=null;
 }
 const result=Array.from(tensors.at(-1)[0]);
 if(!result.every(Number.isFinite))throw Error('Geçersiz skor');
 return result;
}
