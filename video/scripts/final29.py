"""只讀已合成的第 29 句，使用語音模型提供的逐詞起點。"""
import json,subprocess as sp
from pathlib import Path
words=json.loads(Path('.private/final29.json').read_text())
lines=Path('chapter3/narration-118s.txt').read_text().splitlines()
assert lines[:-1]==Path('chapter3/narration-115s.txt').read_text().splitlines()[:-1]
assert ''.join(w['text'] for w in words)==lines[-1]
assert len(words)==43 and words[-1]['end']==8.8
assert all(w['end']<=n['start'] for w,n in zip(words,words[1:]))
caps=[]
for i,j in [(0,7),(7,15),(15,25),(25,35),(35,43)]:
    text=''.join(w['text'] for w in words[i:j]).replace('四十二個','42 個').replace('十七個',' 17 個')
    caps.append({'text':text,'start':words[i]['start'],'end':words[j-1]['end']})
data=dict(words=words,captions=caps,marked=words[16]['start'],restored=words[38]['start'])
Path('public/final29/timing.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
# 舊音軌在 108.328 秒靜音封包結束，補 72 毫秒讓新句與 108.400 秒影格對齊。
sp.run(['ffmpeg','-v','error','-y','-i','.private/final29.mp3','-af','loudnorm=I=-15.7:TP=-2:LRA=11,aresample=48000,adelay=72:all=1,apad=whole_dur=10.072','-ar','48000','-ac','1','-t','10.072','-c:a','pcm_s24le','public/final29/voice.wav'],check=True)
for c in caps:print(round(108.4+c['start'],3),c['text'])
