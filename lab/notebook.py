"""Create a self-contained notebook without a poetry archive or Drive access."""
import io,base64,hashlib,zipfile,textwrap
from state import *
def produce():
    cells=[]
    def put(s,md=False):
        c=dict(cell_type='markdown' if md else 'code',source=s.strip().splitlines(True),metadata={'id':f'sj_{len(cells)}'})
        if not md:c.update(execution_count=None,outputs=[])
        cells.append(c)
    put('# 诗境  ·  Project Shijing\n\n离线五绝实验 A / B6。依次运行，核验两组各 384 首的文本指纹，再在末尾改题目和种子。只依赖 NumPy、PyTorch，无需挂载云盘、访问语料或外部推理服务。默认使用 CPU。包内包含 MIT 数据来源声明。',True)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED)as z:
        for f in [g+'/'+k for g in 'AB'for k in ('model.py','model.json','weights.npz')]+['licenses/chinese-poetry.txt','shijing.py','lab/protocol.json']:
            z.writestr(f,(R/f).read_bytes())
    payload=buf.getvalue()
    put('''#@title 1  展开并核验权重包
import base64, io, zipfile, tempfile, pathlib, hashlib, sys, json, time
import numpy as np, torch
data = base64.b64decode("""
'''+ '\n'.join(textwrap.wrap(base64.b64encode(payload).decode(),110)) +'''
""")
assert hashlib.sha256(data).hexdigest()=='''+repr(hashlib.sha256(payload).hexdigest())+'''
root=pathlib.Path(tempfile.mkdtemp(prefix="shijing_"))
with zipfile.ZipFile(io.BytesIO(data)) as z:z.extractall(root)
sys.path.insert(0,str(root))
torch.set_num_threads(2)
from A.model import Model as Hand
from B.model import Model as Heuristic
print("Ready", torch.__version__, np.__version__, torch.cuda.is_available())''')
    hashes={g:hashlib.sha256('\n'.join(x['poem']for x in read(f'runs/{g}/held.json')).encode()).hexdigest()for g in 'AB'}
    put('''#@title 2  在独立环境重跑所有固定种子
device="cpu" #@param ["cpu","cuda"]
models={"A":Hand(device),"B":Heuristic(device)}
protocol=json.loads((root/"lab/protocol.json").read_text(encoding="utf-8"))
expected='''+repr(hashes)+'''
pairs=[(t,s) for t in protocol['test'] for s in protocol['test_seeds']]
for g,m in models.items():
    poems=[]
    tic=time.perf_counter()
    for i in range(0,len(pairs),64):
        title,seed=zip(*pairs[i:i+64])
        poems.extend(x["poem"] for x in m.generate(title,seed))
    check=hashlib.sha256("\\n".join(poems).encode()).hexdigest()
    print(g,len(poems),"MATCH" if check==expected[g] else "DIFF",check[:16],round(time.perf_counter()-tic,3),"s")''')
    put('''#@title 3  作诗
title="寒灯读信" #@param {type:"string"}
seed=71 #@param {type:"integer"}
for g,m in models.items():
    poem=m.generate([title],[seed])[0]["poem"]
    print(g,"《"+title+"》",poem[:12],poem[12:],sep="\\n")''')
    save('Shijing.ipynb',dict(nbformat=4,nbformat_minor=0,metadata=dict(kernelspec=dict(name='python3',display_name='Python 3'),colab=dict(name='Shijing.ipynb')),cells=cells))
if __name__=='__main__':produce()
