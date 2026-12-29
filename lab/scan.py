"""One model per process. Dev-only local statistics + ablations; log every sample."""
import json,time,math,re,sys,shutil,os
import numpy as np, torch
from collections import Counter
from state import R,read,save,sha,record,verify,seal
from check import dev,gen
from data import CACHE
from prosody import load,inspect
from B.model import Model
def lines(poem):return re.findall('[一-鿿]+',poem)
def reference(name):
    words=Counter(); pairs=Counter(); five=set()
    for r in (CACHE/(name+'.txt')).read_text(encoding='utf-8').splitlines():
        for s in r.split():
            words.update(s)
            pairs.update(s[i:i+2]for i in range(len(s)-1))
            if len(s)==5:five.add(s)
    return words,pairs,five
def fluency(text,ref):
    # Conditional probability against a previously unused partition, additive unigram back-off.
    uni,bi,_=ref
    n=uni.total()
    return np.mean([math.log2((uni[x]+14)/(bi[x+y]+14*(uni[y]+.8)/(n+len(uni)*.8))) for s in text for x,y in zip(s,s[1:])])
def summary(rs,ref,train,tones):
    w=[l for r in rs for l in lines(r['poem'])]
    return dict(count=len(rs),unique=len(set(w)),poems=len(set(r['poem']for r in rs)),top=Counter(w).most_common(3),
            bits=round(float(fluency(w,ref)),4),found=sum(s in train for s in w),
            theme=round(np.mean([bool(set(r['poem'])&set(r['title'])) for r in rs]),4),
            good=sum(all(inspect(r['poem'],*tones)[k] for k in ('tones','rhyme'))for r in rs))
def scan(stage):
    verify('A'); assert not (R/'B/seal.json').exists()
    dest=R/'runs'/stage
    dest.mkdir(exist_ok=True,parents=True)
    for p in (R/'B').glob('*'):
        if p.is_file():shutil.copyfile(p,dest/p.name)
    ref=reference('dev')
    train={s for s in (CACHE/'train.txt').read_text(encoding='utf-8').split() if len(s)==5}
    tones=load()
    devic='cuda' if torch.cuda.is_available() else 'cpu'
    m=Model(devic); report={}
    grid={
      'manual':[0,0,0,0,0],
      'local':[.82,.35,.15,0,0],
      'scene':[0,0,0,1.5,1.7],
      'balanced':[.72,.42,.23,.8,1.05],
      'intent':[.55,.3,.12,1.15,2.1],
      'idiom':[1.27,.6,.35,.7,.8],
      'strong':[1.4,.9,.38,1.45,1.65]
    }
    for key,coef in grid.items():
        m.coef=coef
        rs=gen(m,dev())
        s=summary(rs,ref,train,tones)
        report[key]=dict(coef=coef,**s)
        save(dest/(key+'.samples.json'),rs)
        save(dest/'scan.json',report)
        print(key,*[s[k]for k in ('unique','bits','found','theme','good')],s['top'][0],flush=True)
    save(dest/'runtime.json',dict(device=devic,torch=torch.__version__,hashes=seal('B')))
    record(stage,f"完成开发对照 {len(grid)} 条件 × {len(dev())} 首，设备 {devic}。指标顺序为多样性、留出二字转移、训练撞句、题字命中、音韵。",f'runs/{stage}/scan.json',status='review' if stage=='B2' else 'done')
if __name__=='__main__':
    torch.set_num_threads(2)
    scan(sys.argv[1])
