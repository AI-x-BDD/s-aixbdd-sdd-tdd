# /// script
# dependencies = ["numpy"]
# ///
"""以已核准的原聲和時間戳重建純旁白定稿。"""
import json,subprocess
from pathlib import Path
import numpy as np
rate=44100
def decode(path):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ac','2','-ar',str(rate),'-f','f32le','-'])
    return np.frombuffer(raw,dtype='<f4').reshape(-1,2)
def sample(t): return round(t*rate)
def save(path,x):
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(rate),'-ac','2','-i','-','-c:a','pcm_s24le',path],input=x.astype('<f4').tobytes(),check=True)
voice=np.zeros((sample(60),2))
script=Path('script.txt').read_text().splitlines()
def source(name):
    return decode('.private/'+name+'.mp3'),json.loads(Path('.private/'+name+'.json').read_text())
speech,original=source('six')
assert len(original)==251

def place(audio,words,cuts,stop,end,dest):
    # 原音、字幕和焦點一起平移。只在原有靜音區接段。
    for (i,start,gap),(j,finish,_) in zip(cuts,cuts[1:]+[(stop,end,0)]):
        dest=round(dest+gap,3)
        clip=audio[sample(start):sample(finish)].copy()
        clip[:100]*=np.linspace(0,1,100)[:,None]
        clip[-100:]*=np.linspace(1,0,100)[:,None]
        k=sample(dest)
        voice[k:k+len(clip)]=clip
        for w in words[i:j]:
            for key in ('start','end'): w[key]=round(w[key]+dest-start,3)
        dest=round(dest+finish-start,3)
    return dest

audio1,first=source('intro')
end1=place(audio1,first,[(0,0,.52),(47,8.94,.12)],len(first),len(audio1)/rate,0)
audio2,second=source('order2')
end2=place(audio2,second,[(0,0,.20)],len(second),len(audio2)/rate,end1)
end4=place(speech,original,[(86,16.08,.20),(96,17.8,.24),(113,21.26,.24),(118,22.36,.14),(137,25.91,.20),
    (145,27.52,.15),(153,29.19,.28),(163,31.07,.28)],172,32.77,end2)
audio5,fifth=source('fact5')
end5=place(audio5,fifth,[(0,0,.16)],len(fifth),len(audio5)/rate,end4)
end6=place(speech,original,[(212,40.96,.14),(222,43.16,.24),(235,45.6,.24),(245,47.45,.24)],251,len(speech)/rate,end5)
assert end6<59
parts=[first,second,original[86:145],original[145:172],fifth,original[212:]]
assert len(script)==len(parts)
for line,part in zip(script,parts):
    assert ''.join(line.split())==''.join(w['text'] for w in part).replace(' ','')
groups=[(0,[0,12]),(0,[22,31,40]),(0,[47,51,61]),(1,[0,6,10]),(2,[0,14,27]),(2,[32,51]),
        (3,[0,8,18]),(4,[0,9,18]),(4,[24,31,35]),(5,[0,11,37])]
scenes=[]
for n,indices in groups:
    beats=[parts[n][i]['start'] for i in indices]
    scenes.append(dict(start=beats[0],beats=beats))
scenes[0]['start']=0
captions=[]
starts=[[0,12,22,31,40,47,56],[0,10,15,19,26],[0,10,20,32,42,51],[0,8,18],[0,9,18,24,31],[0,10,23,33]]
for part,indices in zip(parts,starts):
    for i,j in zip(indices,indices[1:]+[len(part)]):
        line=''.join(w['text'] for w in part[i:j]).replace('AI',' AI ').replace('三十秒',' 30 秒')
        end=min(part[j]['start'] if j<len(part) else 60,part[j-1]['end']+.12)
        captions.append(dict(start=part[i]['start'],end=round(end,3),text=line))
        print(part[i]['start'],line)
story=dict(scenes=scenes,captions=captions,example=parts[5][23]['start'],
           order=[second[i]['start'] for i in [15,19,26]])
Path('public/story.json').write_text(json.dumps(story,ensure_ascii=False,indent=2))
# 全片固定增益，保留原聲停頓與動態。原音量測為 −17.86 LUFS。
save('out/voice.wav',voice)
subprocess.run(['ffmpeg','-v','error','-y','-i','out/voice.wav','-af','volume=1.86dB',
                '-ar','48000','-c:a','pcm_s24le','public/narration.wav'],check=True)
# 舊樣片資料不在版控。只製作定稿時不載入樣片。
sample_data=Path('public/data.json')
if not sample_data.exists():
    sample_data.write_text('{"segs":{}}')
