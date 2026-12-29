"""Held-out audit. No model builder or inference reads these indices."""
import sys, json,re,statistics,time,torch,importlib
from collections import Counter
import numpy as np
from state import *
from check import gen,dev
from data import CACHE
from scan import reference,lines,fluency
from prosody import load,inspect
def overlap(allrows):
    targets={n:set() for n in (4,5,10,20)}
    for rows in allrows.values():
        for r in rows:
            l=lines(r['poem'])
            targets[5].update(l)
            targets[4].update(k for x in l for k in (x[:4],x[1:]))
            targets[10].update([l[0]+l[1],l[1]+l[2],l[2]+l[3]])
            targets[20].add(''.join(l))
    hits={n:{}for n in (4,5,10,20)}
    exact={}
    for part in ('train','dev','hold','song','ci'):
        f=CACHE/(part+'.txt')
        assert sha(f)==read('reports/DATA_MANIFEST.json')['splits'][part]['sha256']
        for num,row in enumerate(f.read_text(encoding='utf8').splitlines(),1):
            seg=row.split()
            for s in seg:
                if len(s)==5 and s in targets[5]:exact.setdefault(s,{})[part]=num
                for n in (4,5):
                    q=targets[n];dest=hits[n]
                    for k in range(len(s)-n+1):
                        sub=s[k:k+n]
                        if sub in q:dest.setdefault(sub,{})[part]=num
            joint=''.join(seg)
            for k in range(len(joint)-9):
                sub=joint[k:k+10]
                if sub in targets[10]:
                    hits[10].setdefault(sub,{})[part]=num
                    if joint[k:k+20] in targets[20]:hits[20].setdefault(joint[k:k+20],{})[part]=num
        print(part,len(exact),{k:len(v)for k,v in hits.items()},flush=True)
    save('reports/matches.json',dict(exact=exact,substrings=hits))
    return hits,exact
def count_cost(g):
    files={p.name:p.stat().st_size for p in (R/g).iterdir()if p.is_file()}
    with np.load(R/g/'weights.npz')as z:
        arrays={k:dict(shape=list(x.shape),dtype=str(x.dtype),scalars=int(x.size),nnz=int(np.count_nonzero(x)),bytes=int(x.nbytes))for k,x in z.items()}
        tensors=[x for k,x in arrays.items() if k not in ('shared','mask','gate','src')]
        return dict(files=files,arrays=arrays,weight_values=sum(x['scalars']for x in tensors),nonzero=sum(x['nnz']for x in tensors),all_array_bytes=sum(x['bytes']for x in arrays.values()),index_mask_values=sum(arrays[k]['scalars'] for k in ('gate','src','shared','mask')),vocab=len(read(g+'/model.json')['words']),
             full_bytes=sum(files.values())+(R/'shijing.py').stat().st_size,
             runtime_bytes=sum(files[k]for k in ('model.py','model.json','weights.npz'))+(R/'shijing.py').stat().st_size)
def bench(g):
    model=importlib.import_module(g+'.model').Model
    times={}
    for device in (['cpu','cuda'] if torch.cuda.is_available() else ['cpu']):
        def sync():
            if device=='cuda':torch.cuda.synchronize()
        m=model(device)
        sync()
        if device=='cuda':torch.cuda.reset_peak_memory_stats()
        for batch in [1,64]:
            tests=dev()[:batch]
            vals=[]
            for k in range(15):
                sync();t=time.perf_counter();rs=gen(m,tests);sync()
                if k>=3:vals.append((time.perf_counter()-t)*1000.)
            cut=statistics.median(vals)
            times[device+str(batch)]=dict(median_ms=round(cut,3),p95_ms=round(np.percentile(vals,95),3),poems_s=round(batch*1000/cut,2),ms=vals)
        if device=='cuda':
            times['max_cuda_bytes']=torch.cuda.max_memory_allocated()
            t=read('runs/'+g+'/held.json')
            rs=gen(m,[(r['title'],r['seed'])for r in t])
            times['cuda_cpu_equal']=sum(a['poem']==b['poem']for a,b in zip(rs,t))
    return times
def evaluate():
    torch.set_num_threads(2)
    assert sha('lab/protocol.json')==read('reports/locked.json')['protocol']
    for g in 'AB':verify(g)
    allrows={g:read(f'runs/{g}/held.json') for g in 'AB'}
    hits,exact=overlap(allrows)
    rh=load();ref=reference('hold');report={}
    for g,rows in allrows.items():
        def calc(data):
            w=[l for r in data for l in lines(r['poem'])]
            def tt(r):return ''.join(lines(r['poem']))
            m=[inspect(r['poem'],*rh)for r in data]
            return dict(poems=len(data),unique_poems=len(set(r['poem']for r in data)),lines=len(w),unique_lines=len(set(w)),unique_ends=len(set(w[3::4])),max_repeat=Counter(w).most_common(6),
                bits=float(fluency(w,ref)),title_count=sum(bool(set(tt(r))&set(r['title']))for r in data),
                title_recall=np.mean([len(set(tt(r))&set(r['title']))/len(set(r['title']))for r in data]),
                no_repeat=sum(len(set(tt(r)))==20 for r in data),shape=sum(x['form'] for x in m),
                tone=sum(x['tones'] for x in m),rhyme=sum(x['rhyme'] for x in m),
                multiple=sum(x['ambiguous']for x in m),unknown=sum(x['unknown']for x in m),
                exact=sum(s in exact for s in w),sub5=sum(s in hits[5]for s in w),
                sub4=sum(s[:4]in hits[4]or s[1:]in hits[4]for s in w),
                pair=sum(s+t in hits[10]for i,(s,t)in enumerate(zip(w,w[1:])) if i%4!=3),
                full=sum(tt(r)in hits[20]for r in data),
                bysource={p:sum(p in hits[5].get(s,{})for s in w)for p in ('train','dev','hold','song','ci')},
                collisions=dict(Counter(s for s in w if s in hits[5])))
        c=calc(rows)
        report[g]=dict(all=c,standard=calc(rows[:256]),stress=calc(rows[256:]),cost=count_cost(g),bench=bench(g))
        print(g,{k:v for k,v in c.items() if k not in ('collisions','max_repeat')},flush=True)
        save('reports/metrics.json',report)
    save('reports/environment.json',dict(python=sys.version,torch=str(torch.__version__),numpy=np.__version__,gpu=torch.cuda.get_device_name()if torch.cuda.is_available()else None,threads=2,created=stamp()))
    record('TEST',f"固定测试已完成。五字子串重合 A {report['A']['all']['sub5']}/1536、B {report['B']['all']['sub5']}/1536。规则核验存在多读字不确定性。",'reports/metrics.json')
if __name__=='__main__':evaluate()
