"""Prepare read-only corpus splits after A is sealed. Snippets never enter inference."""
import re, zipfile, hashlib,json,sys
from datetime import datetime,timezone
from pathlib import Path
from collections import Counter
from state import R,save,verify,sha,record,stamp
from prosody import RAW,load
CACHE=RAW.parent/'cache'
ID='b8594f81a89752241442f2ce267d6f66f96704ee'
URL='https://codeload.github.com/chinese-poetry/chinese-poetry/zip/'+ID
PING='https://zh.wikisource.org/zh-hans/%E5%B9%B3%E6%B0%B4%E9%9F%B5'
def meta(f):
    return dict(downloaded_utc=datetime.fromtimestamp(f.stat().st_mtime,timezone.utc).isoformat(),bytes=f.stat().st_size,sha256=sha(f))
def fetch():
    import urllib.request,os
    RAW.mkdir(exist_ok=True,parents=True)
    for name,url,hash_ in [('chinese-poetry.zip',URL,'76d51555298b4e210cd2ae77158e09dc7e75f9f3fcf8315be79a15b8c5b8ea0c'),('ping.html',PING,'')]:
        f=RAW/name
        if not f.exists():
            req=urllib.request.Request(url,headers={'User-Agent':'ShijingMetrics/0.1 (personal offline poetry research)'})
            with urllib.request.urlopen(req,timeout=240) as r:
                tmp=f.with_suffix('.tmp')
                tmp.write_bytes(r.read())
                os.replace(tmp,f)
        if hash_ and sha(f)!=hash_:raise ValueError('Unexpected archive; verify commit before using')
    load()
def prepare():
    verify('A'); fetch()
    import opencc
    source=Path(opencc.__file__).parent/'dictionary/TSCharacters.txt'
    table={}
    for line in source.read_text(encoding='utf-8').splitlines():
        if '\t' in line:
            a,b=line.split('\t',1)
            if len(a)==1:table[ord(a)]=b.split()[0]
    CACHE.mkdir(exist_ok=True,parents=True)
    z=zipfile.ZipFile(RAW/'chinese-poetry.zip')
    ledger=[dict(name='chinese-poetry archive',url=URL,license='MIT; see licenses/chinese-poetry.txt',**meta(RAW/'chinese-poetry.zip'),scale=len(z.namelist()),use='原始容器，分项见下',construct='B 仅唐诗训练作者',independent='仅留出部分',quality='存在繁简异体、缺字、重复、标点与题注噪声'),
       dict(name='OpenCC TSCharacters (opencc-python-reimplemented 0.1.7)',url='https://pypi.org/project/opencc-python-reimplemented/0.1.7/',license='Apache License, package metadata',**meta(source),scale=len(table),use='首候选单字繁转简',quality='非语境转换，可能合并异字',construct='B 预处理',independent='通用预处理'),
       dict(name='平水韵',url=PING,revision='8264804 (本次下载)',license='古代韵书公版，维基文库页面依其 CC BY-SA 条款，原页不随模型发布',**meta(RAW/'ping.html'),scale=106,use='每部正文首段，不取【词】补表，校对可能读音',quality='异体缺字、多音未消歧；开发可见',construct='无自动写入参数',independent='外部规则核验，非盲测')]
    bypart={}
    allseen=set()
    for family,regex in [('tang',r'/全唐诗/poet\.tang\.\d+\.json$'),('song',r'/全唐诗/poet\.song\.\d+\.json$'),('ci',r'/宋词/ci\.song\.\d+\.json$')]:
        paths=sorted(k for k in z.namelist() if re.search(regex,k))
        assert paths
        partnames=['train','dev','hold'] if family=='tang' else [family]
        handles={p:(CACHE/(p+'.part')).open('w',encoding='utf8',newline='\n') for p in partnames}
        authors={p:set() for p in partnames};stat=Counter()
        for k in paths:
            for row in json.loads(z.read(k)):
                stat['raw']+=1
                auth=(row.get('author')or'无名氏').strip().translate(table)
                lines=re.split('[，。！？；：,.?!、\\s]+',''.join(row['paragraphs']).translate(table))
                lines=[s for s in lines if re.fullmatch('[一-鿿]{2,16}',s)]
                if not lines:stat['invalid']+=1;continue
                key=hashlib.sha256(''.join(lines).encode()).digest()[:16]
                if key in allseen:stat['duplicate']+=1;continue
                allseen.add(key)
                f=int(hashlib.sha256(auth.encode()).hexdigest()[:10],16)%20
                p=('dev' if f==0 else 'hold' if f==1 else 'train') if family=='tang' else family
                authors[p].add(auth)
                stat[p]+=1;stat[p+'_segments']+=len(lines);stat[p+'_5']+=sum(len(l)==5 for l in lines)
                handles[p].write(' '.join(lines)+'\n')
        for p,h in handles.items():
            h.close()
            file=CACHE/(p+'.txt')
            (CACHE/(p+'.part')).replace(file)
            bypart[p]=dict(poems=stat[p],authors=len(authors[p]),segments=stat[p+'_segments'],five=stat[p+'_5'],bytes=file.stat().st_size,sha256=sha(file))
        for p in partnames:
            for q in partnames:
                if p!=q:assert not authors[p]&authors[q]
        ledger.append(dict(name=family,url=URL,downloaded_utc=ledger[0]['downloaded_utc'],license='MIT',files=len(paths),path_regex=regex,bytes=sum(z.getinfo(k).file_size for k in paths),scale=dict(stat),use='训练/开发/留出' if family=='tang' else '跨体裁或朝代查重及外部语言诊断',construct='B train' if family=='tang' else False,independent='hold' if family=='tang' else True,quality='过滤非纯汉字片段及跨分区全篇重复，诗句变体、局部重复及作者异名仍有可能'))
    ledger[1]['source_file_mtime']=ledger[1]['downloaded_utc']
    ledger[1]['downloaded_utc']=stamp()
    ledger[1]['timestamp_note']='复用依赖的本轮读取时刻；包内文件时间单列。'
    save('reports/DATA_MANIFEST.json',dict(sources=ledger,splits=bypart,method='train/dev/hold by sha256(canonical author) mod 20. First exact poem wins, Tang before Song before ci.'))
    print(json.dumps(bypart,ensure_ascii=False),flush=True)
    record('DATA',f"完成分区，唐诗构造 {bypart['train']['poems']} 篇，持出作者 {bypart['hold']['authors']}，宋诗及宋词不参与选参。",'reports/DATA_MANIFEST.json')
if __name__=='__main__':prepare()
