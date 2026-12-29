"""Outside both models. Set-membership check, NOT disambiguation."""
from pathlib import Path
import re
from collections import defaultdict
RAW=Path(__file__).resolve().parents[1]/'work'/'raw'
Z='ZZPPZPPZZPPPPZZZZZPP'
def load(path=RAW/'ping.html'):
    text=path.read_text(encoding='utf8')
    groups=re.findall(r'<p>([^<\n]{1,10})<span style="[^"]*120%[^"]*">(.+?)</span>\s*</p><p>(.*?)</p>',text,re.S)
    assert len(groups)==106,len(groups)
    tone=defaultdict(set)
    rhyme=defaultdict(set)
    for i,(part,name,raw) in enumerate(groups):
        for ch in re.sub('<[^>]*>','',raw):
            if '\u3400'<=ch<='\u9fff':
                tone[ch].add('P' if i<30 else 'Z')
                if i<30:rhyme[ch].add(name)
    return tone,rhyme
def inspect(poem,tone,rhyme,pattern=Z):
    lines=re.findall('[\u3400-\u9fff]+',poem)
    if list(map(len,lines))!=[5]*4: return {'form':False,'tones':False,'rhyme':False}
    text=''.join(lines)
    return dict(form=True,tones=all(p in tone[c] for c,p in zip(text,pattern)),
                rhyme=bool(rhyme[text[9]]&rhyme[text[19]]) and text[9]!=text[19],
                ambiguous=sum(len(tone[c])>1 for c in text),unknown=sum(not tone[c] for c in text))
if __name__=='__main__':
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
    from A.lexicon import words
    tone,rhyme=load()
    for k,pat in zip('acebdfghijlk','ZZ P PZ PP Z ZP PP P ZZ ZZ ZP P'.split()):
        items=[x for x in words() if x['slot']==k]
        print(k,pat,' '.join(x['w'] for x in items if any(p not in tone[c] for p,c in zip(pat,x['w'])) or (x['r'] and x['r'] not in rhyme[x['w'][-1]])))
