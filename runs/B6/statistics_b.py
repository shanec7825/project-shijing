"""Non-gradient estimates. Only train.txt is opened. No complete verse tables."""
import json,time,sys,math
from pathlib import Path
import numpy as np
from collections import Counter
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'lab'))
from state import R, read,save,sha,verify,record
from data import CACHE
from lexicon import ORDER
BASE=CACHE/'train.txt'
def corpus(device,rank=80,limit=2304):
    import torch
    from scipy.sparse import csr_matrix
    verify('A')
    info=read('reports/DATA_MANIFEST.json')['splits']['train']
    assert sha(BASE)==info['sha256']
    t=time.perf_counter()
    poems=BASE.read_text(encoding='utf-8').splitlines()
    chars=Counter(''.join(poems).replace(' ',''))
    alphabet=''.join(c for c,_ in chars.most_common(limit))
    ix={c:i for i,c in enumerate(alphabet)}
    bi=Counter();gap=Counter(); pos=[Counter() for _ in range(5)]
    ri=[];ci=[]
    for j,poem in enumerate(poems):
        ids=sorted(ix[c] for c in set(poem) if c in ix)
        ri.extend([j]*len(ids));ci.extend(ids)
        for s in poem.split():
            if len(s)<2:continue
            bi.update(s[k:k+2]for k in range(len(s)-1))
            if len(s)==5:
                gap[s[1]+s[3]]+=1
                gap[s[0]+s[4]]+=1
                for k,z in enumerate((s[:2],s[2],s[-2:],s[2:4],s[-1])):pos[k][z]+=1
    X=csr_matrix((np.ones(len(ri),'f'),(ri,ci)),shape=(len(poems),limit))
    C=(X.T@X).toarray()
    with torch.inference_mode():
        M=torch.tensor(C,dtype=torch.float64,device=device)
        df=M.diagonal().clone()
        expect=df[:,None]*df[None,:]/len(poems)
        # Shrink infrequent pairs, retain a little negative evidence.
        A=((M+2)/(expect+2)).log().clamp(-.4,3.)*(M/(M+6.))
        A.fill_diagonal_(0)
        val,vec=torch.linalg.eigh(A)
        V=vec[:,-rank:].flip(1)*val[-rank:].flip(0).clamp_min(0).sqrt()
        V=V*torch.sign(V[V.abs().argmax(0),torch.arange(rank,device=device)])
        vec=(V/V.norm(dim=1,keepdim=True).clamp_min(1e-8)).float().cpu().numpy()
    np.save(CACHE/'char_embedding.npy',vec)
    save(CACHE/'counts.json',dict(alphabet=alphabet,bi=bi,gap=gap,pos=pos,chars=chars))
    save('runs/B/statistics.json',dict(device=device,gpu=torch.cuda.get_device_name() if device=='cuda' else None,seconds=time.perf_counter()-t,rank=rank,alphabet=limit,poems=len(poems),types=len(chars),pairs=len(bi),source=info['sha256']))
    print(read('runs/B/statistics.json'),flush=True)
def pmi(counter):
    a=Counter();b=Counter()
    for (x,y),n in counter.items():a[x]+=n;b[y]+=n
    n=sum(a.values())
    def val(x,y):
        expected=a[x]*b[y]/max(1,n)
        count=counter.get(x+y,0)
        return float(np.clip(math.log((count+.55+expected*.14)/(.55+expected)), -1.65, 2.05))
    return val
def statistical_weights(rows,meta,out,pack=True):
    data=read(CACHE/'counts.json')
    alph=data['alphabet']
    v=np.load(CACHE/'char_embedding.npy')
    enc={c:z for c,z in zip(alph,v)}
    zero=np.zeros(v.shape[1],dtype='f')
    def embed(w):
        a=sum((enc.get(c,zero) for c in w),zero)
        return a/max(np.linalg.norm(a),.01)
    vectors=np.stack([embed(x['w'])for x in rows])
    # Token V vectors for adjacent and skip-pair evidence, within each role only.
    bi=pmi(data['bi']); gap=pmi(data['gap'])
    slots=[np.where(a)[0]for a in out['mask']]
    maxlen=max(map(len,slots))
    prior=np.zeros(len(rows),'f')
    local=np.zeros((len(rows),maxlen),'f');skip=local.copy()
    posmap=[0,1,2,0,1,2,0,1,2,4,3,0]
    for i,ids in enumerate(slots):
        raw=np.array([data['pos'][posmap[i]].get(rows[k]['w'],0) for k in ids])
        scaled=np.log(.9+raw)
        prior[ids]=np.clip(scaled-scaled.mean(),-2.,2.)
        for off,which,lookup in [(1,local,bi),(2,skip,gap)]:
            if (i not in ([1,2,4,5,7,8,10,11] if off==1 else [2,5,8])):continue
            for j in slots[i-off]:
                x=rows[j]['w']
                for c,k in enumerate(ids):
                    y=rows[k]['w']
                    which[j,c]=lookup(y[-1],x[0]) if i>=10 else lookup(x[-1],y[0])
    # All evidence below is obtained through attention, except for the output prior.
    meta['alphabet']=alph
    meta['extra']=['local','skip','prior','context','intent']
    meta['coef']=[.55,.3,.12,1.15,2.1]
    meta['stat_start']=out['E'].shape[1]
    meta['rank']=vectors.shape[1]
    meta['maxlen']=int(maxlen)
    from poetics import order_scores
    rhetoric=order_scores(rows,slots,maxlen)
    out['E']=np.concatenate((out['E'],vectors,local,skip,rhetoric),1)
    out['charvec']=v.astype('f')
    out['prior']=prior
    if not pack:return out,meta
    # Only statistical features are quantized, symmetric per channel.
    # Shared output projection reuses token vectors. No hidden side tables.
    cut=meta['stat_start']
    for k,x in [('stats8',out['E'][:,cut:]),('chars8',out.pop('charvec'))]:
        scale=np.maximum(np.abs(x).max(0)/127,1e-7)
        out[k]=np.rint(x/scale).clip(-127,127).astype('int8')
        out[k+'_scale']=scale.astype('f')
    out['E']=out['E'][:,:cut].copy()
    return out,meta
if __name__=='__main__':
    import torch
    corpus('cuda' if torch.cuda.is_available() else 'cpu')
