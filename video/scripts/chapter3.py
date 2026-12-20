# /// script
# dependencies = ["numpy"]
# ///
"""只處理第 18–29 句。詞和音訊同步移動，保持原速。"""
import json,subprocess as sp,re
from pathlib import Path
import numpy as np
out=Path('public/chapter3')
out.mkdir(exist_ok=True,parents=True)
hz=48000
audio=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i','.private/chapter3.mp3','-ac','1','-ar',str(hz),'-f','f32le','-']),dtype='<f4')
words=json.loads(Path('.private/chapter3.json').read_text())
lines=Path('chapter3/narration-115s.txt').read_text().splitlines()
sentences=[0,9,25,40,60,81,91,103,120,141,159,173,196]
assert len(words)==196 and len(lines)==12
for line,i,j in zip(lines,sentences,sentences[1:]):
    assert ''.join(line.split())==''.join(w['text'] for w in words[i:j])
# 原始波形中的停頓，預留讀圖時間。起點相對第三章。
cuts=[(0,0,0),(9,1.60,.39),(18,3.42,.21),(25,4.93,.43),(33,6.63,.25),(40,8.26,.41),
      (60,12.10,.58),(68,13.72,.29),(76,15.35,.23),(81,16.46,.47),(91,18.39,.67),
      (103,21.07,.51),(113,23.02,.31),(120,24.54,.55),(128,26.17,.24),(136,27.82,.34),
      (141,29.10,.46),(159,32.90,.41),(165,34.25,.32),(173,35.87,.40),(183,37.54,.28)]
arr=np.zeros(50*hz,dtype='f')
offset=0
for (i,start,gap),(j,end,_) in zip(cuts,cuts[1:]+[(196,len(audio)/hz,0)]):
    offset=round(offset+gap,3)
    clip=audio[round(hz*start):round(hz*end)].copy()
    clip[:100]*=np.linspace(0,1,100)
    clip[-100:]*=np.linspace(1,0,100)
    k=round((start+offset)*hz)
    arr[k:k+len(clip)]=clip
    for w in words[i:j]:
        for key in ['start','end']:w[key]=round(w[key]+offset,3)
def at(i):return words[i]['start']
caption=[0,9,25,40,54,60,68,81,91,103,113,120,128,136,141,145,159,165,173,183,196]
caps=[]
for i,j in zip(caption,caption[1:]):
    text=''.join(w['text'] for w in words[i:j]).replace('AI','AI ').replace('三十秒',' 30 秒').replace('四十二個',' 42 個').replace('十七個',' 17 個')
    caps.append(dict(start=at(i),end=round(min(at(j) if j<196 else 50,words[j-1]['end']+.15),3),text=text))
beats=[0,9,18,25,33,40,54,60,68,76,81,91,103,113,120,128,136,141,154,159,165,173,183,188]
timing=dict(words=words,starts=[at(i) for i in beats],sentences=[at(i) for i in sentences[:-1]],captions=caps)
(out/'timing.json').write_text(json.dumps(timing,ensure_ascii=False,indent=2))
for i in beats:print(i,words[i]['text'],at(i),round(at(i)+65,3))
print('end',words[-1])
sp.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(hz),'-ac','1','-i','-','-af','loudnorm=I=-15.7:TP=-2:LRA=11','-ar',str(hz),'-c:a','pcm_s24le',str(out/'voice.wav')],input=arr.tobytes(),check=True)
# 只引用可核對的測試輸出欄位，不載入識別碼、憑證或整份日誌。
base=Path('../docs/挑戰4/第三題-計畫對照/evidence/close')
def excerpt(name,idx):
    log=(base/(name+'.log')).read_text().splitlines()
    rows=[re.search(r'^BE-44 op=messages other=(\d+) status=(\d+) .* messages=(\d+) ',row).groups() for row in log[idx-1:idx+2]]
    assert [r[0] for r in rows]==['29000','1000','0']
    assert len(set(r[1:] for r in rows))==1
    return {'status':rows[0][1],'messages':rows[0][2]}
game=Path('../specs/skill-engineering/10-testplan-候選情境表/game/run')
red=(game/'compatible-863461a.log').read_text().splitlines()[107].split('==> ')[-1]
green=(game/'compatible-5a8f0c1.log').read_text().splitlines()[105].split('[INFO] ')[1].split(', Errors')[0]
assert red=='expected: <timeout> but was: <null>' and 'Failures: 0' in green
(out/'records.json').write_text(json.dumps(dict(red=red,green=green,before=excerpt('red',101),after=excerpt('green',405))))
