"""B's semantic extension. Senses, selectional preferences and discourse.
Each entry is at most two characters. There are no lines, continuations or poem IDs.
"""
import numpy as np
def order_scores(rows,slots,n):
    # Discourse head projections, with no token longer than two characters.
    motion='person appear sail bird'
    want={
       'wait':motion+' reply flower','person':motion+' silent time','letter':'reply silent shine time state person',
       'home':'state shine dark time person reply','near':'shine person boat appear reply',
       'far':'dark boat sail appear bird pass','future':'person sail flower earth',
       'loss':'earth flower grow wide state','path':'dark grow earth bird','night':'time silent shine state',
       'ear':'reply silent bell boat shine appear','lack':'linger bloom bird time flow','after':'mark bloom moon flow state grow'}
    scores=np.zeros((len(rows),n),'f')
    for a in slots[8]:
        prefs={p for t in rows[a]['turn'].split() for p in want[t].split()}
        if 'lack' in rows[a]['turn']:prefs.update(['linger','absent','lamp'])
        if 'night' in rows[a]['turn'] or 'letter' in rows[a]['turn']:prefs.update(['lamp','echo','silent'])
        if 'loss' in rows[a]['turn']:prefs.update(['gate','day','year','mark'])
        for b,k in enumerate(slots[9]):scores[a,b]=1.25 if rows[k]['give']in prefs else -.38
    # Predicates similar in meaning still require different arguments.
    avoid={'眠':'故人 故交 远人 那人 一人','寒':'夜更 客宵',
        '新':'竹阴','清':'步声','明':'客窗 一星 半窗 半轮 暮霞','低':'故山 远山 一峰 旧庭',
        '回':'一帆','迟':'一帆 一舟 客帆 钓舟','红':'绿苔 碧苔 一星',
        '青':'草痕 绿苔 碧苔','空':'万山 一庭 一窗 半床','昏':'草痕',
        '凉':'客窗','飞':'一枝 野花 杏花','香':'一枝 柳花','开':'落花 柳花',
        '深':'小窗 夜更 故园 客窗 客衾 石阶 一江 旧楼 故山','稀':'一枝 一灯 漏声','流':'野塘 浅滩 远滩','春':'碧苔 绿苔 草痕',
        '长':'鼓声 夜更','斜':'钓舟 短篷 野舟 小舟','圆':'半轮','生':'一江 野塘 暮江 绿苔 旧苔 草痕 浅滩 远滩','残':'鼓声 雁声 雨声'}
    for a in slots[9]:
        pred=rows[a]
        for b,k in enumerate(slots[10]):
            noun=rows[k]
            if noun['w'] in avoid.get(pred['w'],'').split():scores[a,b]=-5.
            if pred['give'] in ('bird','fly') and noun['w'] in ('一鸥','暮鸦','断鸿'):scores[a,b]+=.3
    for a in slots[10]:
        subj=rows[a];keys=set(subj['take'])
        sound=bool(keys.intersection(('bell','reply','silent','roll'))) and '书' not in subj['w']
        actor=bool(keys.intersection(('person','sail','appear')))
        letter='书' in subj['w']
        night=bool(keys.intersection(('time','state','shine','roll','silent','rest')))
        view=not (sound or letter or 'time' in keys)
        for b,k in enumerate(slots[11]):
            f=rows[k]; kind=f['give']
            yes={'absent':(actor and '人' in subj['w']),'query':actor and '人' in subj['w'],'find':sound,'when':night,
                 'only':view and ('人' not in subj['w']),'near':view,'frame':view,'far':view or sound,'deep':night or sound,
                 'guess':actor or sound or letter,'still':view or sound}.get(kind,True)
            if f['w']in ('忽觉','渐觉','始觉'):yes=night or sound or 'grow' in keys
            if f['w']in ('纸上','枕上'):yes=False
            if f['w']in ('雨后','雪后'):yes='earth' in keys or 'flower' in keys
            if f['w']in ('几度','几日','甚日'):yes=actor and '人' in subj['w']
            if kind=='near' and any(c in subj['w']for c in '万远江庭窗床园'):yes=False
            if kind=='far' and '庭' in subj['tags']:yes=False
            if kind=='frame' and ('庭' in subj['tags'] or '客' in subj['tags']):yes=False
            scores[a,b]=.25 if yes else -5.5
    return scores

