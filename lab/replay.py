"""Independent reconstruction. Resume by reissuing this command. Never overwrite the reference.
Use --new for a clean run or --pause-after DATA to test interruption.
"""
import os,sys,json,time,subprocess,shutil,hashlib,argparse
from pathlib import Path
from state import R,read,sha,save,record,verify,stamp
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--new',action='store_true')
    p.add_argument('--pause-after',choices=['A','DATA','STAT','B','TEST'])
    args=p.parse_args()
    for g in 'AB':verify(g)
    work=R/'work'
    tag=hashlib.sha256((''.join(sha(x) for x in [R/'A/seal.json',R/'B/seal.json',*sorted((R/'lab').glob('*.py'))])).encode()).hexdigest()[:12]
    parent=work/'rebuild'/tag
    active=parent/'active.json'
    if not active.exists() or args.new:
        num=time.time_ns()
        save(active,dict(id=str(num)))
    run=parent/read(active)['id']
    target=run/'project'
    history=run/'checkpoints.json'
    raw=target/'work'/'raw';raw.mkdir(parents=True,exist_ok=True)
    for name in ('chinese-poetry.zip','ping.html'):
        src=work/'raw'/name
        dest=raw/name
        if src.is_file() and not dest.exists():shutil.copyfile(src,dest)
    for name in ['A','B','lab','licenses']:
        d=target/name;d.mkdir(parents=True,exist_ok=True)
        for f in (R/name).iterdir():
            if f.is_file() and f.name not in ('seal.json','weights.npz','model.json'):
                shutil.copyfile(f,d/f.name)
    shutil.copyfile(R/'shijing.py',target/'shijing.py')
    env=dict(os.environ,PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',OPENBLAS_NUM_THREADS='1')
    past=read(history,{})
    logs=run/'logs';logs.mkdir(exist_ok=True,parents=True)
    def runpy(key,*a):
        cp=subprocess.run([sys.executable,*a],cwd=target,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (logs/(key+'.log')).write_bytes(cp.stdout)
        if cp.returncode:raise RuntimeError(cp.stdout.decode('utf8','replace')[-1200:])
    def paths(k):
        c=target/'work/cache'
        return dict(A=[target/'A'/f for f in ('model.json','weights.npz','seal.json')],
               DATA=[c/(n+'.txt') for n in ('train','dev','hold','song','ci')]+[raw/'ping.html',raw/'chinese-poetry.zip'],
               STAT=[c/'counts.json',c/'char_embedding.npy'],
               B=[target/'B'/f for f in ('model.json','weights.npz','seal.json')],
               TEST=[target/'runs'/g/'held.json' for g in 'AB'])[k]
    def model(g):
        f=target/g/'seal.json'
        if f.exists():f.unlink() # Owned temporary replica only.
        runpy(g,g+'/build.py')
        if g=='A':
            import numpy as np
            for k,h in read('A/seal.json').items():
                if k.endswith('.npz'):
                    with np.load(target/k) as rebuilt, np.load(R/k) as ref:
                        assert set(rebuilt.files)==set(ref.files)
                        for name in ref.files: np.testing.assert_array_equal(rebuilt[name],ref[name])
                else:
                    assert sha(target/k)==h,k
        runpy(g+'seal','-c',f"from lab.state import save,seal;save('{g}/seal.json',seal('{g}'))")
    def data():
        runpy('DATA','lab/data.py')
        for k,v in read('reports/DATA_MANIFEST.json')['splits'].items():
            assert sha(target/'work/cache'/(k+'.txt'))==v['sha256'],k
    def test():
        runpy('local_lock','-c',"from lab.state import save,seal,sha;save('reports/locked.json',dict(A=seal('A'),B=seal('B'),protocol=sha('lab/protocol.json')))")
        runpy('TEST','lab/holdout.py')
    jobs={'A':lambda:model('A'),'DATA':data,'STAT':lambda:runpy('STAT','B/statistics_b.py'),'B':lambda:model('B'),'TEST':test}
    dirty=False
    for key,fn in jobs.items():
        files=paths(key)
        if not dirty and key in past and all(f.exists() for f in files) and past[key].get('digests')==[sha(f) for f in files]:
            print(key,'resume: verified',flush=True)
            continue
        dirty=True
        t=time.perf_counter()
        try:fn()
        except Exception as ex:
            record('REPLAY',f'重建中断在 {key}。保留此前签名，执行 python lab/replay.py 恢复。','work/rebuild/'+tag,'','blocked')
            raise
        past[key]=dict(seconds=round(time.perf_counter()-t,3),digests=[sha(f)for f in files],at=stamp())
        save(history,past)
        print(key,past[key]['seconds'],'s',flush=True)
        if args.pause_after==key:
            record('REPLAY',f'按要求暂停在 {key}，恢复命令 python lab/replay.py。','work/rebuild/'+tag,status='paused')
            return
    matches={}
    for g in 'AB':
        results=read(target/'runs'/g/'held.json');ref=read('runs/'+g+'/held.json')
        matches[g]=dict(weight_hash_equal=sha(target/g/'weights.npz')==sha(g+'/weights.npz'),poem_equal=sum(x['poem']==y['poem'] for x,y in zip(results,ref)),total=len(ref))
    print(matches)
    save('reports/replay.json',dict(run=tag,steps=past,matches=matches))
    total=sum(a['poem_equal']for a in matches.values())
    record('REPLAY',f'独立重建完成，{total}/768 首与封存版逐字相同；逐阶段摘要见报告。','reports/replay.json',status='done' if total==768 else 'check')
if __name__=='__main__':main()

