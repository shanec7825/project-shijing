"""Compile B: hand-designed mechanisms and corpus projections."""
import json
import numpy as np
from pathlib import Path
from lexicon import ORDER,TAGS,TOPIC,words,METER
HERE=Path(__file__).resolve().parent
def compile_weights(rows):
    for x in rows:
        for tag,keys in {'春':'杏柳燕莺', '秋':'雁荻','暮':'暮晚夕斜','晓':'晓晨','夜':'夜月','雪':'雪','雨':'雨','江':'舟船艇潮','山':'山岭','庭':'院户窗门','村':'村','光':'烛','风':'风'}.items():
            if any(c in keys for c in x['w']) and tag not in x['tags']:x['tags']+=tag
    n=len(rows)
    f={}; E=[]
    def group(name,keys,field):
        start=len(E)
        for k in keys:E.append([float(k in field(x)) for x in rows])
        f[name]=slice(start,len(E))
    args=sorted({x['give'] for x in rows if x['give']})
    rh=sorted({x['r'] for x in rows if x['r']})
    turns='ear near person loss path far future home letter night wait after lack'.split()
    chars=sorted(set(''.join(x['w'] for x in rows)))
    group('tag',TAGS,lambda x:x['tags'])
    group('arg',args,lambda x:[x['give']])
    group('turn',turns,lambda x:x['turn'].split())
    group('rhyme',rh,lambda x:[x['r']])
    group('spell',chars,lambda x:x['w'])
    E=np.array(E,dtype='f').T.copy()
    H=['title','link','scene','turn','rhyme','balance','agent']
    # W_Q and W_K have a positional part (12) and content part (20).
    # The key part and positional embeddings are fixed identity maps.
    P=np.zeros((len(H),12,12),dtype='f')
    P[0,:,0]=17
    P[1]=np.eye(12)*17
    P[2,:,0]=-8
    P[3,:,9]=17
    P[4,:,6]=17
    P[5,3,1]=P[5,5,3]=P[5,8,6]=P[5,10,9]=15
    P[6,2,1]=P[6,5,4]=P[6,8,7]=P[6,11,10]=17
    gain=np.array([0,0,.22,0,0,.08,0],dtype='f')
    chunks=[]; U=[]; gates=[]; W=[]; biases=[]
    def val(h,field):
        s=f[field]; idx=list(range(s.start,s.stop))
        off=len(chunks); chunks.extend((H.index(h),j) for j in idx)
        U.extend([np.zeros(n,'f') for j in idx])
        return slice(off,len(chunks))
    def linear(h,field,weights):
        s=val(h,field); U[s]=list(weights)
    def rect(h,field,positions,weights,threshold=.25):
        # Hidden units read one head channel and a positional bias.
        s=val(h,field)
        for j,w in zip(range(s.start,s.stop),weights):
            gates.append(j); W.append(w)
            biases.append([-threshold if k in positions else -12. for k in range(12)])
    tags=E[:,f['tag']].T
    norm=np.maximum(1,tags.sum(0))**.55
    compat=np.eye(len(TAGS),dtype='f')
    for clash in ['春夏秋冬','晓暮','晓夜','雨雪']:
        for x in clash:
            for y in clash:
                if x!=y:compat[TAGS.index(x),TAGS.index(y)]=-2.25
    for a,b in ['雪夏','庭江']:
        if b in TAGS: compat[TAGS.index(a),TAGS.index(b)]=compat[TAGS.index(b),TAGS.index(a)]=-.45
    linear('title','tag',2.20*(compat@tags)/norm)
    linear('title','spell',2.65*E[:,f['spell']].T)
    linear('scene','tag',1.12*(compat@tags)/norm)
    # Lexical arguments are not hard filters. They are read through ReLU.
    take=np.array([[a in x['take'] for x in rows] for a in args],dtype='f')
    rect('link','arg',[1,2,4,5,7,8,10],take*17)
    rect('rhyme','rhyme',[9],E[:,f['rhyme']].T*36)
    rect('turn','turn',[9,10,11],E[:,f['turn']].T*5.4)
    rect('balance','arg',[3],-E[:,f['arg']].T*6.)
    rect('balance','tag',[3,5,8,10],-tags*.89)
    restrictions={
      'man':'画堂 小庭 竹扉 翠微 钓矶 碧流 荻花 柳枝', 'soul':'钓矶 远汀 古津 断桥 碧流 野田 麦田',
      'boat':'画堂 小庭 竹扉 石门 野田 麦田 小楼 故园 古城 驿亭 驿楼 翠微',
      'lamp':'江水 溪水 归客 乡梦 故山 远村 野田 麦田 翠微 远洲 浅滩 碧流 古城',
      'shade':'孤枕 乡梦 归梦 村舍 村巷', 'rain':'云岭 千嶂 归梦 乡梦',
      'sound':'归艇 孤艇 行客 归客 书案 素笺 客心', 'mist':'窗纸 归梦 乡梦',
      'tide':'松径 孤寺 空谷 书案 归梦 乡梦 征马','bird':'书案 孤枕 乡梦 归梦 梦魂 客心 素笺',
      'stream':'画堂 小庭 竹扉 翠微 故山 野田 麦田 远洲 客舟 钓舟 画船 素笺 客心 古城 驿亭 短篷',
      'wind':'野田 画堂 碧苔 素笺 苇丛 古墙',
      'out':'夜漏 夜雨 细雨', 'by':'旧宅 旧井 故址 古道 石径 野径 鸟道',
      'guess':'麦苗 故园 远村 小庭 一峰 一江 一溪 一庭 一窗 万山 半床',
      'deep':'一村 石桥 一峰', 'far':'一庭 一窗 半床 绿苔 碧苔 径苔 月钩 月痕',
      'near':'小庭 故园 半床 一窗 远村 石桥 一江 一溪 一村'}
    forbid=np.array([[x['w'] in restrictions.get(a,'').split() for x in rows] for a in args],dtype='f')
    rect('agent','arg',[2,5,8],-forbid*11)
    incompatible=np.where(compat<-1.,-1.,0.)
    rect('scene','tag',list(range(1,12)),(incompatible@tags)*14,.016)
    # Content addressed predicate selection. Avoid impossible subjects for gated predicates.
    ban={'圆':'晓星 一星 钓灯 烛花 月痕 远帆','红':'月钩 晓星 一星 月痕','青':'月钩 晓星 一星',
         '斜':'烛花 钓灯', '黄':'月钩 一星 晓星','鸣':'雁行','归':'雁行','遥':'石桥'}
    # Use specific feature pairs without complete phrases or line entries.
    s=val('link','spell')
    for k,v in ban.items():
        for c in k:
            if c in chars:
                U[s.start+chars.index(c)]=np.array([-7. if x['slot']=='l' and x['w'] in v.split() else 0. for x in rows],dtype='f')
    # Accumulate conflicts from any earlier line. One threshold unit per feature.
    # Incompatible actions are specified as classes, not as poem templates.
    relax=[
        ('去后 去远 欲别 已去','花 云 潮'),('散尽','人 君 潮 花'),('退尽','人 君 云 花'),
        ('落尽','人 君 云'),('杏花 柳花 一莺 乳燕 春风','雪霜冷寒冬'),
        ('雪花 冻雨','荷莲燕莺杏柳暖夏春'),('暮潮 夜潮 钓舟 一帆 短篷 客帆 渔灯 渔舟','山径林寺峰涧'),
        ('舟 船 舟人 归艇 短篷 橹响 画船 客舟','舟船艇楫篷'),
        ('月色 月影 半轮 一轮 素蟾 夜蟾 明月','雨雪云日阳霞晴'),
        ('砧声 夜色 夜深 夜久 夜鼓 漏声 夜钟 断梦 漏断 夜潮','晨晓曙朝日阳'),
        ('晓烟 晨钟 朝阳 晨光','夜暮夕晚星月灯烛更宿'),
        ('落日 夕晖 夕烟 晚磬 斜阳 残阳','夜月灯晓晨星'),
        ('秋来 断鸿 过鸿 雁信 雁声','桃杏柳春燕莺夏荷莲'),
        ('炉 冬','蝉莲荷夏'),('古道 旧寺 石径 野径 旧井 故址','舟船帆渡桡'),
        ('归舟 渔舟 轻舟','艇船帆舟'),('故里 故国 旧里 旧隐 旧友 旧梦 故园','忆思乡故'),
        ('归艇 轻舟 归舟','驿马径村岭山竹林'),('旅人 征人 行人 游人','客人'),
        ('翻 开 书 题','舟船渡江棹'),('一枝 杏花 落花 柳花','冬秋雪雁霜'),
        ('始觉 忽觉 又听 但听 忽听','听闻响'),('寻 看','夜黑'),('夜深 客宵','夜月'),
        ('别后 几日','明年朝来'),('坐久 夜久','去回归行登'),
        ('远客 故友 一人 故交 远人','旧友故交人客'),('扣 柴扉','沙舟江'),
        ('更见 只见 但见','看见观'),('一灯 烛花 灯前 挑灯','晓日阳'),
        ('重','阶庭津江'),('欲别 已去','今前'),('微','夜星灯') ]
    penalty=np.zeros((len(chars),n),'f')
    for bad,trigger in relax:
        for z in trigger:
            if z in chars:
                penalty[chars.index(z)]-=np.array([float(x['w'] in bad.split()) for x in rows])*6.
    used=np.flatnonzero(penalty.any(1))
    chunks.extend((2,f['spell'].start+j) for j in used)
    U.extend([np.zeros(n,'f') for _ in used])
    for jj,z in enumerate(used):
        gates.append(len(chunks)-len(used)+jj)
        W.append(penalty[z]*3.2)
        biases.append([-.02]*12)
    # Selectional restrictions between the predicate and its complement.
    clash={'穿':'江岸 荷叶 深院 江水 纱幔 孤艇','过':'云岭 千嶂 松竹 修竹 窗纸',
      '响':'怀','侵':'荷浦 归艇','围':'山馆 荷叶 荷浦','明':'远林 归客 旅人 行客',
      '度':'故乡 竹扉 小楼','送':'征衣 客衣 旅人 客身','入':'古墙 旧墙 征衣',
      '浮':'汀渚 沙渚','沿':'山馆','到':'小湾 竹扉 浅滩','隔':'古墙 旧墙 竹扉',
      '绕':'旧墙 夕烟 竹扉 叶舟','落':'古城 旧津','满':'钓舟 归舟',
      '下':'故林 竹林 旧林','湿':'竹扉','通':'山馆 孤寺 归艇'}
    for word,targets in clash.items():
        if word in chars:
            chunks.append((1,f['spell'].start+chars.index(word)))
            U.append(np.array([-5. if x['slot'] in 'ef' and x['w'] in targets.split() else 0. for x in rows],'f'))
    # A pooled scene head gates scene changes. Cold and warm imagery compete as well.
    for context,targets in [
        ('山','客船 钓舟 一帆 钓船 一舟 客帆 渔舟 渔灯 画船 客舟 钓灯 旧津 小舟 舟人 江头 一鸥 野舟 临流 浪花 钓矶 轻舟'),
        ('庭','一帆 钓船 一舟 客帆 渔舟 客舟 江头 画船 野舟 钓矶'),
        ('江','登台 登高 孤寺 远林 古寺 绿苔 碧苔 旧宅 旧寺 旧井'),
        ('秋','雪花 春风 柳花 黄鹂'),('冬','落花 杏花 草痕 野花 柳丝 竹阴凉 绿苔 飞花 乳燕 碧苔 草痕'),
        ('春','雪花 夜霜 断雁 断鸿 清霜 严霜'),('夜','黄鹂 乳燕 飞花 晚霞 鸟语 暮霞 斜阳 落日 夕阳 日暮'),
        ('晓','夜鼓 夜笛 夜雨 一灯 漏声 落日 落照 夕阳 晚照 斜阳 夜月'),
        ('暮','旭日 晓磬 晓烟'),('雨','暮霞 夕阳 残阳 素月 一轮 半轮'),
        ('雪','春风 飞花 落花 草痕 绿苔 碧苔 黄鹂 野花')]:
        ix=TAGS.index(context)
        t=np.array([1. if x['w'] in targets.split() else 0. for x in rows],'f')
        chunks.append((0,ix));U.append(-3.2*t)
        chunks.append((2,ix));U.append(np.zeros(n,'f'))
        gates.append(len(chunks)-1);W.append(-10*t);biases.append([-.02]*12)
    # Reduce spatial / temporal jolts between the third line and the coda.
    # Semantic dimensions tied to scene and intent, supplied to every prediction.
    fields= [('泉山林径寺峰钟岭松','一帆 船 客帆 一鸥 钓船 短篷 断鸿'),
                        ('夜灯烛月梦','春风 秋来 日暮 落日'),
                        ('庭窗户砌灯','一帆 一江 远山 暮潮 远汀 远关'),
                        ('江潮橹帆舟船桡','书阁 故址 手札 灯前 远山 绿苔 故宅'),
                        ('客归旧思故旅','旧友 故交 一人'),
                        ('花','云散 散尽'),('潮','落后 落尽'),('如今','欲别'),
                        ('舟船水江','隔水 隔岸'),('霜雪冬冷寒','春来 落花 飞花 柳花'),
                        ('春花暖柳荷','经秋 旧林 细雪 寒风'),('月','夜蟾 素蟾'),('夕暮晚','明朝 晓星')]
    for trigger,bad in fields:
        select=np.array([float(any(c in trigger for c in x['w'])) for x in rows])
        if not select.any():continue
        idx=E.shape[1]; E=np.column_stack((E,select))
        chunks.append((2,idx)); U.append(np.zeros(n,'f'))
        gates.append(len(chunks)-1)
        W.append(np.array([-9. if x['w'] in bad.split() else 0. for x in rows],'f'))
        biases.append([-.012]*12)
    preferences={
       '江':'临流 停桡 停舟 江头 江水 暮潮 钓舟 客船 江烟',
       '山':'古寺 禅院 山径 穿林 远山 山馆 千嶂 野寺 松径 松风',
       '庭':'推窗 开轩 竹影 阶石 书阁 书室 书幌 竹扉 旧简',
       '村':'村舍 篱落 归来 犬吠 野田',
       '雨':'雨脚 夜雨 细雨 檐声 敲 沾 湿 滴',
       '客':'驿楼 孤馆 羁旅 旅人 行客 故里 经年 远信',
       '别':'尺素 短札 故人 人 君 无 去后 去雁 旧札 远信 远艇',
       '夜':'一灯 夜深 夜久 听 旧札 灯前 远笛 残梦',
       '声':'闻 听 远笛 寺钟 钟声 砧声 叩户',
       '静':'坐久 窗前 鸟语 古寺 竹阴',
       '夏':'池面 荷叶 池水 凉风 荷浦',
       '春':'乳燕 细柳 野花 飞花 春风 柳色 落絮',
       '秋':'落叶 秋风 清霜 夜笛 断雁 芦岸',
       '冬':'细雪 早梅 梅树 梅径 寒风',
       '雪':'细雪 梅树 寒风 早梅 大雪',
       '行':'征衣 行客 轻舟 旅人 游人 穿林'}
    for tag,items in preferences.items():
        chunks.append((0,TAGS.index(tag)))
        U.append(np.array([1.05 if x['w'] in items.split() else 0. for x in rows],'f'))
    # Two complementary sensory channels in the first couplet.
    contrast=np.zeros_like(tags)
    for a,b in [('光','声'),('声','光'),('山','江'),('庭','山')]:
        contrast[TAGS.index(a)]+=tags[TAGS.index(b)]*1.15
    rect('balance','tag',[3],contrast)
    mask=np.array([[x['slot']==s for x in rows] for s in ORDER])
    # Orthographic constraint, not a semantic table.
    shared=(E[:,f['spell']]@E[:,f['spell']].T)>0
    W=np.array(W,dtype='f')
    # Remove dead hidden units and selectors; share identical value addresses.
    active=np.any(W!=0,axis=1)
    W=W[active]
    gates=np.array(gates)[active]; biases=np.array(biases)[active]
    compact={}; new=[]
    for j,(h,c) in enumerate(chunks):
        if not U[j].any() and j not in gates:continue
        key=(h,c)
        if key not in compact:compact[key]=len(compact);new.append(np.zeros(n,'f'))
        new[compact[key]]+=U[j]
    gates=[compact[chunks[j]]for j in gates]
    chunks=list(compact); U=new
    out=dict(E=E,P=P,gain=gain,src=np.array(chunks,dtype='i').T.copy(),
             U=np.array(U,dtype='f'),gate=np.array(gates,dtype='i'),
             bias=np.array(biases,dtype='f').T.copy(),W=W,mask=mask,shared=shared)
    meta=dict(tags=TAGS,topic=TOPIC,chars=''.join(chars),heads=H,order=ORDER,
              words=[x['w'] for x in rows],meter=METER,
              fields={k:[v.start,v.stop] for k,v in f.items()})
    return out,meta
if __name__=='__main__':
    assert not (HERE/'seal.json').exists(),'Build in a fresh directory'
    from statistics_b import statistical_weights
    rows=words()
    out,meta=compile_weights(rows)
    out,meta=statistical_weights(rows,meta,out)
    np.savez_compressed(HERE/'weights.npz',**out)
    (HERE/'model.json').write_text(json.dumps(meta,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    print(len(meta['words']),'tokens',sum(x.size for x in out.values() if x.dtype.kind=='f'),'floats')

