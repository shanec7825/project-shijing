from state import *
import math,statistics
def unblind():
    q=read('reports/blind.json');key=read('reports/blind-key.json');responses=read('reports/reader.json')
    assert len(responses)==len(q)==len(key)==12
    wins={'A':0,'B':0,'平':0};scores={'A':[],'B':[]}
    text='# 匿名评阅原稿与揭盲\n\n一名独立 AI 评阅者仅接收了 blind.json。每首按切题、文辞自然、起承转合、余味各评 0–5 分，再独立判断整体偏好。题内顺序由固定伪随机序列指定，均为事先指定的种子 71。没有人工改诗。\n\n'
    for case,k,(i,a,b,v,note) in zip(q,key,responses):
        assert i==k['id']==case['id']
        scores[k['甲']].append(a);scores[k['乙']].append(b)
        win=k.get(v,'平');wins[win]+=1
        text+=f"## {i}　{case['title']}\n\n- 甲 · {k['甲']}　{case['甲']}　{a}\n- 乙 · {k['乙']}　{case['乙']}　{b}\n\n{win}　{note}\n\n"
    n=wins['A']+wins['B']
    p=min(1,2*sum(math.comb(n,j) for j in range(min(wins['A'],wins['B'])+1))/2**n)
    d=dict(wins=wins,sign_p=p,mean={g:[statistics.mean(x) for x in zip(*s)]for g,s in scores.items()},total={g:statistics.mean(map(sum,s))for g,s in scores.items()})
    save('reports/盲评.md',text);save('reports/judgement.json',d)
    print(d)
    record('BLIND',f"独立 AI 单评阅者。A 胜 {wins['A']}，B 胜 {wins['B']}，平 {wins['平']}。剔平双侧符号检验 p={p:.3f}，不足以判胜。",'reports/盲评.md',dict(literary_winner=None,reader=d))
if __name__=='__main__':unblind()
