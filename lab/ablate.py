"""Paired, post-lock interventions, identical noise streams. No selection on test scores."""
from collections import Counter
import sys,importlib,math,numpy as np,torch
from state import *
from data import CACHE
from check import gen
from prosody import load,inspect
from scan import lines
def main():
    torch.set_num_threads(2)
    ref=CACHE/'hold.txt';assert sha(ref)==read('reports/DATA_MANIFEST.json')['splits']['hold']['sha256']
    uni=Counter(); context=Counter();bi=Counter()
    for line in ref.read_text(encoding='utf8').split():
        if len(line)!=5:continue
        uni.update(line);context.update(line[:-1]);bi.update(zip(line,line[1:]))
    total=uni.total()+.8*(len(uni)+1)
    def bit(x,y):
        return -math.log2((bi[x,y]+14*(uni[y]+.8)/total)/(context[x]+14))
    def rowloss(s):return np.mean([bit(x,y) for l in lines(s)for x,y in zip(l,l[1:])])
    cfg=read('lab/protocol.json')
    jobs={'A':['full','rhyme','link','attention','single'],'B':['full','stats','intent','local','skip','context','prior','discourse','rhyme','link','attention','single']}
    metrics={};tone=load();loss={}
    for g,modes in jobs.items():
        verify(g)
        dev='cuda' if torch.cuda.is_available() else 'cpu'
        m=importlib.import_module(g+'.model').Model(dev)
        vocab=importlib.import_module(g+'.lexicon').words()
        gold=read('runs/'+g+'/held.json')
        for mode in modes:
            outpath=R/f'runs/{g}/ablation/{mode}.json'
            if outpath.exists() and read(outpath.with_suffix('.meta'))==[sha(outpath),sha(g+'/seal.json'),sha('lab/protocol.json')]:
                rows=read(outpath)
            else:
                rows=gen(m,[(x['title'],x['seed']) for x in gold],() if mode in ('full','single') else (mode,),width=1 if mode=='single' else 8)
                save(outpath,rows)
                save(outpath.with_suffix('.meta'),[sha(outpath),sha(g+'/seal.json'),sha('lab/protocol.json')])
            left=[s for r in rows for s in lines(r['poem'])]
            ll=np.array([rowloss(r['poem'])for r in rows]).reshape(len(cfg['test']),-1)
            loss[g+'_'+mode]=ll.mean(1)
            link=[]
            for r in rows:
                d=[vocab[j] for j in r['ids']]
                link.extend(d[i-1]['give'] in d[i]['take']for i in [1,2,4,5,7,8,11 if g=='A'else 10])
            metrics[g+'_'+mode]=dict(bits=float(ll.mean()),unique=len(set(left)),rhymes=sum(inspect(r['poem'],*tone)['rhyme'] for r in rows),
              valency=float(np.mean(link)),title=sum(bool(set(r['title'])&set(r['poem'])) for r in rows),
              changed=sum(a['poem']!=b['poem']for a,b in zip(rows,gold)))
            save('reports/interventions.json',metrics)
    rng=np.random.default_rng(602)
    ix=rng.integers(0,len(cfg['test']),(10000,len(cfg['test'])))
    end={}
    for name in ['A_full','B_stats','B_local','B_intent','B_discourse']:
        d=loss['B_full']-loss[name]
        end[name]=dict(delta=float(d.mean()),CI95=np.quantile(d[ix].mean(axis=1),[.025,.975]).tolist(),by_title=d.tolist())
    save('reports/bootstrap.json',end)
    for name in ['A_full','B_full','B_stats','B_local','B_discourse','B_rhyme','B_link','B_attention','B_single']:print(name,metrics[name])
    print('paired B minus B no-stats',end['B_stats']['CI95'])
    record('INTERVENE','固定测试后进行结构内干预。统计通道、关系头、韵头、采样宽度分开检验，不再选模。','reports/interventions.json')
if __name__=='__main__':main()
