"""Lock the selected model before exposing the held-out samples."""
import sys,json,torch,tempfile,numpy as np,random
from state import *
from check import gen,dev
from B.model import Model
from prosody import load
def lock():
    verify('A')
    if (R/'B/seal.json').exists():verify('B');return
    base=read('runs/B6/scan.json')['intent']
    assert base['good']==len(dev()) and base['found']==0 and base['unique']>=400
    assert seal('B')==read('runs/B6/runtime.json')['hashes']
    assert read('B/model.json')['coef']==base['coef']
    torch.set_num_threads(2)
    sys.path.insert(0,str(R/'B'))
    import build,statistics_b
    from B.lexicon import words
    vocab=words()
    tone,rhyme=load()
    for role,pat in zip('acebdfghijlk','ZZ P PZ PP Z ZP PP P ZZ ZZ ZP P'.split()):
        for x in [x for x in vocab if x['slot']==role]:
            assert len(x['w'])==len(pat)
            assert all(t in tone[c]for c,t in zip(x['w'],pat)),x
            assert not x['r'] or x['r'] in rhyme[x['w'][-1]],x
    out,meta=build.compile_weights(vocab)
    # Capture original fp32 vector projections in memory, to isolate quantization.
    out,meta=statistics_b.statistical_weights(vocab,meta,out,pack=False)
    m=Model()
    quant=gen(m,dev())
    m.E=torch.from_numpy(out['E']).float()
    m.vecout=m.E[:,m.cut:m.cut+m.rank].T
    m.alph=dict(zip(meta['alphabet'],out['charvec']))
    m.stat=[(m.vecout[:,a].contiguous(),m.prior[a]) for a in m.allow]
    fp=gen(m,dev())
    same=sum(a['poem']==b['poem']for a,b in zip(fp,quant))
    save('runs/B6/fp32.samples.json',fp)
    save('runs/B6/packing.json',dict(same=same,n=len(fp),fp_stat_bytes=int(out['E'][:,m.cut:].size*4+out['charvec'].nbytes),packed_bytes=(R/'B/weights.npz').stat().st_size))
    save('B/seal.json',seal('B'))
    save('reports/locked.json',dict(timestamp=stamp(),protocol=sha('lab/protocol.json'),B=seal('B'),A=seal('A'),chosen='B6/intent'))
    record('B2',f"B6 intent 冻结，开发集 {base['unique']}/512 种句子、原句碰撞 {base['found']}。统计表 8 位量化与同构 FP32 同诗 {same}/{len(fp)}。",'reports/locked.json',dict(B=dict(path='B',status='frozen',config='B6/intent',seal=seal('B'))))
if __name__=='__main__':lock()
