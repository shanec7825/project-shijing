"""Frozen titles/seeds. Run after lock.py only. No model changes here."""
import json,random,sys,importlib,torch
from state import *
from check import gen
def samples():
    locked=read('reports/locked.json')
    assert locked['protocol']==sha('lab/protocol.json')
    p=read('lab/protocol.json')
    pairs=[(t,s)for t in p['test']for s in p['test_seeds']]
    blind=[];key=[];rng=random.Random(398716);titles=p['blind'].copy();rng.shuffle(titles)
    torch.set_num_threads(2)
    pools={}
    for g in 'AB':
        verify(g)
        assert seal(g)==locked[g]
        m=importlib.import_module(g+'.model').Model()
        res=gen(m,pairs,width=p['width'],temp=p['temp'])
        save(f'runs/{g}/held.json',res)
        pools[g]={r['title']:r['poem']for r in res if r['seed']==p['blind_seed']}
    for i,t in enumerate(titles):
        order=rng.sample(['A','B'],2)
        blind.append(dict(id=i+1,title=t,甲=pools[order[0]][t],乙=pools[order[1]][t]))
        key.append(dict(id=i+1,甲=order[0],乙=order[1]))
    save('reports/blind.json',blind)
    save('reports/blind-key.json',key)
    record('SAMPLE','封存后逐一生成预设 384 首/组，选定种子 71 的 12 题机洗顺序。','reports/blind.json')
if __name__=='__main__':samples()
