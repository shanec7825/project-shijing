"""Resumable, read-only-model dev experiments. One JSON list can describe many configurations."""
import sys,json,time,hashlib,re,argparse
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R/'lab'))
from state import read,save,record,verify,sha
from check import dev,gen
from prosody import load,inspect
from scan import lines
import torch,importlib
def main():
    p=argparse.ArgumentParser(description='模型只读。实验名和配置计算为目录签名，继续运行可直接重复命令。')
    p.add_argument('config',type=Path);p.add_argument('--device',choices=['cuda','cpu'],default='cpu')
    a=p.parse_args();jobs=json.loads(a.config.read_text(encoding='utf-8-sig'))
    torch.set_num_threads(2)
    assert isinstance(jobs,list) and len(jobs)
    for g in 'AB':verify(g)
    name=hashlib.sha256((json.dumps(jobs,sort_keys=True)+sha('A/seal.json')+sha('B/seal.json')+sha('lab/protocol.json')+a.device+sha(__file__)).encode()).hexdigest()[:16]
    folder=R/'runs'/'extra'/name
    save(folder/'config.json',jobs)
    state=read(folder/'progress.json',{})
    models={}
    tones=load(); completed=0
    for i,job in enumerate(jobs):
        if set(job)-{'group','coef','off','width','temp','label'}:raise ValueError(job)
        ident=str(i);file=folder/(ident+'.json')
        if ident in state and file.is_file() and state[ident].get('sha256')==sha(file):
            print('skip',i);continue
        g=job['group']
        if g not in ['A','B']:raise ValueError(g)
        if g not in models:models[g]=importlib.import_module(g+'.model').Model(a.device)
        m=models[g]
        if g=='B':
            m.coef=job.get('coef',m.m['coef']);assert len(m.coef)==5
        elif 'coef'in job:raise ValueError('A has no statistical projection')
        off=job.get('off',[])
        assert not set(off)-set(m.m['heads']+['ffn','attention','uniform']+(['stats','discourse']+m.m['extra']if g=='B'else []))
        t=time.perf_counter()
        rows=gen(m,dev(),off,width=job.get('width',8),temp=job.get('temp',.91))
        save(file,rows)
        stats=[inspect(x['poem'],*tones) for x in rows]
        summary=dict(group=g,count=len(rows),seconds=round(time.perf_counter()-t,3),sha256=sha(file),
                    tone=sum(x['tones']for x in stats),rhyme=sum(x['rhyme']for x in stats),
                    unique_lines=len({l for r in rows for l in lines(r['poem'])}),
                    hit=sum(bool(set(r['title'])&set(r['poem']))for r in rows))
        state[ident]=summary;save(folder/'progress.json',state)
        completed+=1
        print(job.get('label',i),summary['rhyme'],summary['unique_lines'],summary['hit'],rows[0]['poem'],flush=True)
        if completed%25==0 or len(state)==len(jobs):
            record('EXTRA-'+name,f'开发任务已完成 {len(state)}/{len(jobs)}。原模型与最佳状态保留。',str((folder/'progress.json').relative_to(R).as_posix()))
    print(folder)
if __name__=='__main__':main()
