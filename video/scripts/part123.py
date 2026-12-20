# /// script
# dependencies = ["numpy"]
# ///
"""只合併原預覽第 2–11 句、新開頭與第二章新增語句。"""
import numpy as np, subprocess as sp,json,re
from pathlib import Path
out=Path('public/part123')
out.mkdir(exist_ok=True,parents=True)
if not Path('public/data.json').exists():Path('public/data.json').write_text('{"segs":{}}')
hz=48000
def tick(t):return round(hz*t)
def load(name):
    audio=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','.private/'+name+'.mp3','-ar','48000','-ac','1','-f','f32le','-']),dtype='f')
    words=json.loads(Path('.private/'+name+'.json').read_text())
    return audio,words
old=load('part123')
new=load('ch12')
data=np.zeros(tick(65),dtype='f')
spans=[]
def place(src,cuts,end,stop):
    audio,words=src
    for (i,start,dest),(j,finish,_) in zip(cuts,cuts[1:]+[(stop,end,0)]):
        clip=audio[tick(start):tick(finish)].copy()
        clip[:100]*=np.linspace(0,1,100)
        clip[-100:]*=np.linspace(1,0,100)
        k=tick(dest)
        assert not np.any(data[k:k+len(clip)])
        data[k:k+len(clip)]=clip
        spans.append((dest,round(dest+finish-start,3)))
        for word in words[i:j]:
            for key in ('start','end'): word[key]=round(word[key]+dest-start,3)
# 原音停頓點 → 預覽成片起點。所有語音均為原速。
place(new,[(0,0,.52),(10,2.14,2.93),(17,3.61,4.72)],4.94,23)
place(old,[(27,4.95,6.50),(31,5.92,7.85),(41,8,10.36),(49,9.58,12.25),(57,11.20,14.48),
           (65,13.03,16.57),(73,14.45,18.44),(81,16.1,20.60),(94,18.96,23.62)],20.92,103)
place(old,[(103,20.92,27),(114,23,29.58),(129,25.6,32.68),(139,27.56,35.23),(151,30.09,38.31),(157,31.23,39.78)],32.08,161)
place(new,[(23,4.94,41.30),(29,6.4,43.69),(45,9.43,47.25),(57,12.62,51.22),
           (74,16.58,55.65),(84,18.92,58.80)],23.76,104)
w=new[1][:23]+old[1][27:]+new[1][23:]
raw=Path('part123.txt').read_text().splitlines()
assert len(raw)==2 and len(w)==238
assert ''.join(''.join(raw).split())==''.join(x['text'] for x in w).replace(' ','')
def at(i):return w[i]['start']
def oldat(i):return old[1][i]['start']
def newat(i):return new[1][i]['start']
caps=[]
for part,indices in [(new[1],[0,10,23]),(old[1],[27,41,57,73,81,94,103,114,129,139,151,161]),(new[1],[23,29,45,57,74,84,94,104])]:
    for a,b in zip(indices,indices[1:]):
        line=''.join(x['text'] for x in part[a:b]).replace('AI',' AI ').replace('七十二','72').replace('一百四十八','148')
        caps.append(dict(start=part[a]['start'],end=round(part[b-1]['end']+.08,3),text=line))
for a,b in zip(caps,caps[1:]):a['end']=min(a['end'],b['start'])
beats=[newat(i) for i in [0,10,17]]+[oldat(i) for i in [27,32,37,41,49,57,73,81,90,103,114,129,139,151,157]]+[newat(i) for i in [23,29,45,57,74,84,94]]
assert beats==sorted(beats)
sp.run(['ffmpeg','-y','-v','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af','loudnorm=I=-15.7:TP=-2:LRA=11','-ar','48000','-c:a','pcm_s24le',str(out/'voice.wav')],input=data.tobytes(),check=True)
(out/'timing.json').write_text(json.dumps(dict(frames=1625,starts=beats,captions=caps,words=w,spans=spans),ensure_ascii=False,indent=2))
print(spans)
print(list(enumerate(beats)))
for cap in caps:print(cap)
