"""Fast acceptance. Copy minimal runtime to a blank directory, block network, deny project reads."""
from state import *
import sys,tempfile,shutil,subprocess,json
import numpy as np,torch,importlib
sys.path.insert(0,str(R))
def check():
    torch.set_num_threads(2)
    result={}
    for g in 'AB':
        verify(g)
        m=importlib.import_module(g+'.model').Model()
        d=read('runs/'+g+'/held.json')
        r=m.generate(['寒灯读信'],[71],trace=True)[0]
        assert r['poem']==next(q['poem'] for q in d if q['title']=='寒灯读信' and q['seed']==71)
        assert not any(v.requires_grad for v in vars(m).values() if isinstance(v,torch.Tensor))
        X=torch.cat((torch.tensor(m.prompt('寒灯读信'))[None],m.E[r['ids'][:-1]].float()),0)
        # Dense reference scores. Independent, full masked sequence vs. prefix calculation.
        tri=torch.ones((12,12),dtype=torch.bool).tril()
        sim=X[:,:m.nt]@X[:,:m.nt].T
        scores=(m.P+m.gain[:,None,None]*sim).masked_fill(~tri,-torch.inf)
        att=scores.softmax(-1)
        worst=0.
        for i in range(12):
            z,a=m.forward(X[None,:i+1],i)
            worst=max(worst,float((att[:,i,:i+1]-a[0]).abs().max()))
            assert torch.isfinite(z).all()
            assert all(len(h)==i+1 and abs(sum(h)-1)<.002 for h in r['trace'][i]['attention'].values())
        assert worst<1e-5
        unusual=m.generate(['','XYZ','𠮷','雨'*32],[0,1,2,3])
        assert all(len(x['poem'])==24 for x in unusual)
        with tempfile.TemporaryDirectory()as td:
            tmp=Path(td)
            for name in ('model.py','model.json','weights.npz'):
                shutil.copyfile(R/g/name,tmp/name)
            cmd="""import sys,os
def guard(k,args):
    if k in ('socket.connect','socket.getaddrinfo'):raise RuntimeError('No network')
    if k=='open' and isinstance(args[0],str):
        path=os.path.normcase(os.path.abspath(args[0]))
        if path.startswith(os.path.normcase(sys.argv[1])+os.sep) and not path.startswith(os.path.normcase(sys.prefix)+os.sep):
            raise RuntimeError('No project')
sys.addaudithook(guard)
sys.path.insert(0,os.getcwd())
from model import Model
import torch
torch.set_num_threads(2)
print(Model().generate(['寒灯读信'],[71])[0]['poem'])
"""
            text=subprocess.check_output([sys.executable,'-X','utf8','-I','-B','-c',cmd,str(R)],cwd=tmp).decode().strip()
            assert text==r['poem']
        result[g]=dict(offline=text,attention_error=worst,edge_inputs=len(unusual),empty_prompt=unusual[0]['poem'])
    print(json.dumps(result,ensure_ascii=False))
    save('reports/offline.json',result)
if __name__=='__main__':check()
