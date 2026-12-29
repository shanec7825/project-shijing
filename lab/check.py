import sys, json, importlib, numpy as np, torch
from state import R, read,save,record,seal,verify
from prosody import load,inspect
sys.path.insert(0,str(R))
def dev():
    p=read('lab/protocol.json')
    return [(t,s)for t in p['dev']for s in p['dev_seeds']]
def gen(m,pairs,off=(),width=8,**kw):
    res=[]
    for j in range(0,len(pairs),64):
        titles,seeds=zip(*pairs[j:j+64])
        res+=m.generate(titles,seeds,width=width,off=off,**kw)
    return res
def checks(group,m):
    vocab=importlib.import_module(group+'.lexicon').words()
    assert [x['w'] for x in vocab]==m.words
    tone,rh=load()
    def metric(rows):
        z=[]
        for row in rows:
            d=[vocab[i] for i in row['ids']]
            valence=sum(d[j-1]['give'] in d[j]['take'] for j in [1,2,4,5,7,8,11])/7
            z.append(dict(**inspect(row['poem'],tone,rh),link=valence,
                     title=bool(set(row['poem'])&set(row['title'])),
                     distinct_chars=len(set(row['poem'])-set('，。'))==20))
        return {k:round(float(np.mean([r[k]for r in z])),5)for k in z[0]}|{'poems':len(set(r['poem']for r in rows))}
    summary={}
    for off in [(),('attention',),('link',),('rhyme',),('title',),('agent',),('ffn',),('uniform',)]:
        x=gen(m,dev(),off);slug=''.join(off) or 'full'
        summary[slug]=metric(x)
        save('runs/'+group+'/dev-'+slug+'.json',x)
    return summary
if __name__=='__main__':
    from A.model import Model
    torch.set_num_threads(2)
    m=Model(); r=checks('A',m)
    save('runs/A/check.json',r)
    print(json.dumps(r,ensure_ascii=False))
    if '--freeze' in sys.argv:
        assert r['full']['rhyme']>.98 and r['full']['tones']>.98
        assert r['full']['link']>r['link']['link']+.3 and r['full']['rhyme']>r['rhyme']['rhyme']+.6
        if (R/'A/seal.json').exists():verify('A')
        else:save('A/seal.json',seal('A'))
        record('A0',f"A 已封存。开发集 {len(dev())} 首。合韵 {r['full']['rhyme']:.1%}，关闭取韵头 {r['rhyme']['rhyme']:.1%}。平仄仅为韵表可能读音。",'runs/A/check.json',dict(A=dict(path='A',status='frozen',seal=read('A/seal.json'))))
