"""Offline, title-conditioned five-character quatrains. No file under lab/ is used."""
from pathlib import Path
import sys,json,argparse,importlib
import torch
def main():
    p=argparse.ArgumentParser(description="诗境 · 手写权重五言绝句。未登录的题字会退回到词义标签或无题模式。")
    p.add_argument('title',nargs='?',help='题目，例如 秋江夜泊')
    p.add_argument('-m','--model',choices=['A','B','both'],default='B')
    p.add_argument('-s','--seed',type=int,default=71)
    p.add_argument('-n','--count',type=int,default=1)
    p.add_argument('--width',type=int,default=8)
    p.add_argument('--temp',type=float,default=.91)
    p.add_argument('--device',choices=('cpu','cuda'),default='cpu')
    p.add_argument('--off',nargs='*',default=[],help='关闭一个或多个注意力头，或使用 ffn / stats / discourse')
    p.add_argument('--trace',action='store_true',help='输出逐词注意力与词表编号 JSON')
    p.add_argument('--interactive',action='store_true')
    a=p.parse_args()
    if not(1<=a.count<=64 and a.seed>=0 and 1<=a.width<=256 and .05<=a.temp<=5):p.error("数量 1–64，种子非负，宽度 1–256，温度 0.05–5")
    if a.device=='cuda' and not torch.cuda.is_available(): p.error('CUDA 不可用，可使用 --device cpu')
    torch.set_num_threads(2)
    groups='AB' if a.model=='both' else a.model
    models={g:importlib.import_module(g+'.model').Model(a.device)for g in groups}
    for g,m in models.items():
        unknown=set(a.off)-set(m.m['heads']+['attention','uniform','ffn']+(['stats','discourse']+m.m['extra'] if g=='B' else []))
        if unknown:p.error(f'{g} 不支持关闭 {unknown}')
    def write(title,seed):
        for g,m in models.items():
            if not a.trace and not m.prompt(title).any():
                print(f'{g} 没有识别到题意，按无题生成。')
            for k in range(0,a.count,8):
                size=min(8,a.count-k)
                for r in m.generate([title]*size,range(seed+k,seed+k+size),a.width,a.temp,a.off,a.trace):
                    if a.trace:
                        if g=='A':
                            for s in r['trace']:s['max_logit']=s.pop('logit')
                        print(json.dumps(dict(model=g,**r),ensure_ascii=False))
                    else:
                        print(f"\n《{r['title'] or '无题'}》  {g} · {r['seed']}")
                        print(r['poem'][:12]+'\n'+r['poem'][12:])
    if not a.interactive:write(a.title if a.title is not None else '秋江夜泊',a.seed)
    else:
        print('输入题目后回车。直接回车换一组，输入 q 退出。')
        last=a.title or '秋江夜泊';seed=a.seed
        while True:
            try:t=input('\n题目  ').strip()
            except (EOFError,KeyboardInterrupt):break
            if t.lower() in ('q','退出'):break
            if t and t!=last:last=t;seed=a.seed
            write(last,seed)
            seed+=a.count
if __name__=='__main__':main()
