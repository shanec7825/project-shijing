"""Journal, atomic snapshots, integrity seals. All paths relative to the lab root."""
import json, os, hashlib
from pathlib import Path
from datetime import datetime, timezone
R=Path(__file__).resolve().parents[1]
def stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
def save(p,obj):
    p=R/p
    p.parent.mkdir(exist_ok=True,parents=True)
    q=p.with_suffix(p.suffix+".part")
    q.write_text(obj if isinstance(obj,str) else json.dumps(obj,ensure_ascii=False,indent=2)+"\n", encoding="utf-8")
    os.replace(q,p)
def read(p,default=None):
    p=R/p
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default
def sha(p):
    with open(R/p,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def seal(group):
    return {p.relative_to(R).as_posix():sha(p) for p in sorted((R/group).glob('*')) if p.is_file() and p.suffix in ('.py','.json','.npz','.txt') and p.name!='seal.json'}
def verify(g):
    if seal(g)!=read(g+'/seal.json'):
        raise ValueError('Frozen files differ: '+g)
PLAN=[
('A0','A','手工语义、格律与注意力回归，锁定文件'),
('DATA','B','取得公开数据、作者切分与去重'),
('B0','B','非梯度投影、共现与转移证据'),
('B1','B','开发集对照与消融，检查失败样本'),
('B2','B','调整末句生成顺序，引入不同转折'),
('B3','B','时间变化与跨句冲突'),
('B4','B','场景偏好与稀疏投影'),
('B5','B','跨句语义筛选'),
('B6','B','统计投影量化与候选选择'),
('B_LOCK','B','封存 B6，校验同构浮点对照'),
('SAMPLE','AB','固定题目生成、盲评材料'),
('TEST','AB','封存测试、查重、存储、吞吐、离线复现'),
('BLIND','AB','匿名文学评阅并揭盲'),
('CLOUD','AB','Colab 独立环境对照'),
('REPLAY','AB','隔离重构、离线与断点检查'),
('AUDIT','AB','独立技术检查与局限记录')]
def record(key,msg,evidence='',best=None,status='done'):
    hist=read('runs/history.json',[])
    row=dict(id=key,time=stamp(),message=msg,evidence=evidence,status=status)
    hist.append(row)
    save('runs/history.json',hist)
    done={r['id']:r for r in hist}
    for r in hist:
        if r['id']=='B2' and r['evidence']=='reports/locked.json':done['B_LOCK']=r
    for r in hist:
        if r['id']=='B2' and r['evidence']=='runs/B2/scan.json' and 'B_LOCK' in done:done['B2']={**r,'status':'done'}
    queue=[dict(id=k,group=g,task=t,depends=[PLAN[i-1][0]] if i else [],status=done.get(k,{}).get('status','pending'),evidence=done.get(k,{}).get('evidence','')) for i,(k,g,t) in enumerate(PLAN)]
    todo=[r['task'] for r in queue if r['status']!='done']
    nxt=todo[0] if todo else '本轮已结束。扩展前另立新测试集，保留既有冻结版。'
    bm=read('BEST_MODEL.json',{'A':None,'B':None,'literary_winner':None})
    if best: bm.update(best)
    bm['last_event']=row
    save('BEST_MODEL.json',bm)
    save('EXPERIMENT_QUEUE.json',dict(updated=row['time'],jobs=queue))
    save('PROJECT_STATE.md',f"# Shijing · {row['time']}\n\n{msg}\n\n进度 {len(queue)-len(todo)}/{len(queue)}。{nxt}\n\n用 BEST_MODEL.json 定位模型。A 冻结后只能读，不从 B 回写。证据见 {evidence or 'runs/history.json'}。\n")
    save('RESEARCH_LOG.md','# 研究记录 · UTC\n\n'+'\n'.join(f"- {r['time']}  **{r['id']}**  {r['message']}  {r['evidence']}" for r in hist)+'\n')
    save('NEXT_STEPS.md','# 后续\n\n'+'\n'.join('- '+t for t in (todo or [nxt,'以新作者、新题组做盲测，优先解决具体人物动作、应题和末句复现率。','设计新对照，保持 B 词表不变，只关闭统计通道。把最终文学评价交给多位独立读者。','详见 reports/研究报告.md。保留不显著及失败实验。']))+'\n')
    save('RESUME_PROMPT.md','# 复现实验与后续研究\n\n从 README.md 运行离线检验。用 python lab/replay.py 重建，断点按签名续跑。语料仅存放于工作目录 work/。研究日志在 RESEARCH_LOG.md，版本和摘要在 BEST_MODEL.json。实验队列见 EXPERIMENT_QUEUE.json。\n\nA 保持纯手工，不能用 B 的语料统计回写。禁止梯度训练、预训练权重和检索原诗生成。已公开的测试集只用于回归，新的研究需另设保留集。\n')
if __name__=='__main__':
    if not (R/'runs/history.json').exists():
        record('START','先做仄起首句不入韵五绝。A 手写，B 在 A 封存后开始。')
