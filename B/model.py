"""One-block causal decoder. Only this module, model.json and weights.npz are read.
At decoding step i, earlier keys/values are cached embeddings (single block).
"""
import json, math
from pathlib import Path
import numpy as np
import torch
HERE=Path(__file__).resolve().parent
class Model:
    def __init__(self,device='cpu',folder=HERE):
        self.dev=device
        self.m=json.loads((folder/'model.json').read_text(encoding='utf-8'))
        with np.load(folder/'weights.npz',allow_pickle=False) as z:
            for k in z.files:
                a=z[k]
                if k in ('stats8','chars8'):continue
                setattr(self,k,torch.as_tensor(a.astype('int64') if a.dtype.kind=='i' else a,device=device))
            def unpack(name):return torch.as_tensor(z[name],device=device).float()*getattr(self,name+'_scale')
            V=unpack('stats8')
            self.vecout=V[:,:self.m['rank']].T
            self.charvec=unpack('chars8')
            self.E=torch.cat([self.E,V],1)
        self.words=self.m['words']; self.charmap={c:i for i,c in enumerate(self.m['chars'])}
        self.allow=[s.nonzero().flatten() for s in self.mask]
        self.readout=[(self.U[:,a].contiguous(),self.W[:,a].contiguous()) for a in self.allow]
        self.dup=[self.shared[:,a].contiguous() for a in self.allow]
        self.coef=self.m['coef']
        self.alph=dict(zip(self.m['alphabet'],self.charvec.cpu().numpy()))
        self.cut=self.m['stat_start']; self.rank=self.m['rank']; self.cols=self.m['maxlen']
        self.stat=[(self.vecout[:,a].contiguous(),self.prior[a]) for a in self.allow]
        self.nt=len(self.m['tags'])
    def prompt(self,title):
        vec=np.zeros(self.E.shape[1],np.float32)
        ti=self.m['tags']
        for j,a in enumerate(ti):
            if a in title:vec[j]=1.
            elif any(c in self.m['topic'][a] for c in title):vec[j]=.56
        for c in title:
            if c in self.charmap:vec[self.m['fields']['spell'][0]+self.charmap[c]]=1
        emb=sum((self.alph[c] for c in title if c in self.alph),np.zeros(self.rank,dtype='f'))
        vec[self.cut:self.cut+self.rank]=emb/max(np.linalg.norm(emb),.01)
        return vec
    def heads(self,X,i,off):
        # X: [N,i+1,d]. Q_pos[:,i] @ I[:i+1].T is folded by indexing.
        t=X[:,:,:self.nt]
        sim=(t*t[:,-1:]).sum(-1)
        score=self.P[:,i,:i+1]+self.gain[:,None]*sim[:,None,:]
        if 'uniform' in off: score=score*0
        a=score.softmax(-1)
        if off:
            enabled=[float(h not in off and 'attention' not in off) for h in self.m['heads']]
            a=a*X.new_tensor(enabled)[None,:,None]
        # V projection and W_O are fixed sparse selectors, commuted through attention.
        Z=torch.bmm(a,X)[:,self.src[0],self.src[1]]
        return Z,a
    def forward(self,X,i,off=()):
        Z,a=self.heads(X,i,off)
        u,w=self.readout[i]
        F=(Z[:,self.gate]+self.bias[i]).relu()
        # Residual [Z,0] + feedforward [0,F]; last two linear maps fused.
        logits=Z@u
        if 'ffn' not in off:logits=logits+F@w
        if 'stats' not in off:
            V=torch.bmm(a,X[:,:,self.cut:])
            Wv,p=self.stat[i]
            d=self.rank; n=logits.size(1)
            scales=[0 if name in off else coef for name,coef in zip(self.m['extra'],self.coef)]
            if i in (1,2,4,5,7,8,10,11):logits+=scales[0]*V[:,1,d:d+n]
            if i in (2,5,8):logits+=scales[1]*V[:,6,d+self.cols:d+self.cols+n]
            logits+=scales[2]*p
            logits+=(scales[3]*V[:,2,:d]+scales[4]*V[:,0,:d])@Wv
        if i in (9,10,11) and 'discourse' not in off:
            h=torch.bmm(a,X[:,:,-self.cols:])[:,:,:logits.size(1)]
            if i==9:logits+=h[:,3]
            if i==10:logits+=h[:,1]
            if i==11:logits+=h[:,1]
        return logits,a
    @torch.inference_mode()
    def generate(self,titles,seeds,width=8,temp=.91,off=(),trace=False):
        assert len(titles)==len(seeds)>0 and 0<width<=2048 and temp>0
        n=len(titles)*width
        X=torch.empty((n,12,self.E.shape[1]),device=self.dev)
        X[:,0]=torch.as_tensor(np.stack([self.prompt(s) for s in titles]),device=self.dev).repeat_interleave(width,0)
        # CPU random numbers, individual streams per request, independent of batching.
        noise=np.stack([np.random.default_rng(s).gumbel(size=(width,sum(len(a) for a in self.allow))).astype('f') for s in seeds])
        noise=torch.as_tensor(noise.reshape(n,-1),device=self.dev).split([len(a) for a in self.allow],1)
        seq=torch.empty((n,12),device=self.dev,dtype=torch.long)
        merit=torch.zeros(n,device=self.dev); traces=[]
        for i,ids in enumerate(self.allow):
            z,a=self.forward(X[:,:i+1],i,off)
            if i: z=z.masked_fill(self.dup[i][seq[:,:i]].any(1),-1000.)
            ix=(z+temp*noise[i]).argmax(-1)
            token=ids[ix]
            merit+=z.gather(1,ix[:,None]).flatten()
            seq[:,i]=token
            if i<11:X[:,i+1]=self.E[token]
            if trace:traces.append((a,z))
        wins=merit.view(-1,width).argmax(1)+torch.arange(len(titles),device=self.dev)*width
        arr=seq[wins].tolist()
        result=[]
        for b,s in enumerate(arr):
            w=[self.words[k] for k in s]
            lines=[''.join(w[j:j+3]) for j in (0,3,6)]+[w[11]+w[10]+w[9]]
            row=dict(title=titles[b],seed=int(seeds[b]),poem='{}，{}。{}，{}。'.format(*lines),ids=s)
            if trace:
                row['trace']=[dict(step=i,word=w[i],attention=dict(zip(self.m['heads'],a[wins[b]].cpu().numpy().round(4).tolist())),logit=round(float(z[wins[b],(self.allow[i]==s[i]).nonzero()[0,0]]),3)) for i,(a,z) in enumerate(traces)]
            result.append(row)
        return result
