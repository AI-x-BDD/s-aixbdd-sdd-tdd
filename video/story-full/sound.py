"""保留語速，在各句間留時間看畫面。"""
import numpy as np, json, subprocess, sys, wave
from pathlib import Path
out=Path(sys.argv[3])
timing=json.loads(Path('timing.json').read_text())
R=48000
def idx(t):return round(t*R)
def read(path):
    return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ar',str(R),'-ac','2','-f','f32le','-']),dtype='f').reshape(-1,2)
voice,track=map(read,sys.argv[1:3])
vox=np.zeros((R*126,2),'f')
bed=np.zeros_like(vox)
def put(layer,samples,start,gain,fade_in=.01,fade_out=.03):
    v=samples.copy()
    for side,d in ((v,fade_in),(v[::-1],fade_out)):
        side[:idx(d)]*=np.linspace(0,1,idx(d))[:,None]
    layer[idx(start):idx(start)+len(v)]+=v*gain
cuts=[0]+[s-.13 for s in timing['st'][1:-1]]+[96.72]
for i,t in enumerate(timing['dest']):
    if t is None:continue
    a,b=cuts[i:i+2]
    v=voice[idx(a):idx(b)]
    gain=np.clip(.105/np.mean(v*v)**.5,.5,3)
    put(vox,v,t+a-timing['st'][i],gain,.004,.012)
extra=read('../.private/story-full/reconnect.mp3')
for a,b,d in [(0,23,26.9),(23,29.04,114.21)]:
    v=extra[idx(a):idx(b)]
    put(vox,v,d,.105/np.mean(v*v)**.5,.004,.012)
for d,a,l,g in [(0,0,7,.15),(9.9,8,17,.1),(27,32,4.5,.1),(50.5,4,6,.063),(59.9,20,11.5,.09),(71.5,32,13,.096),(88.7,8,8.5,.082),(97.5,42,17,.09),(114.5,50.5,11.5,.092)]:
    put(bed,track[idx(a):idx(a+l)],d,g,.1,.38)
def tone(at,hz,g=.07,length=.38,bend=0):
    t=np.arange(idx(length))/R
    s=np.sin(np.pi*2*(hz*t+bend*(1-np.exp(-50*t))))*np.exp(-5*t/length)
    put(bed,s[:,None],at,g,.002,.02)
for t in [2.16,11.38,13.82,14.64,15.94,17.28,27.1,46.4,50.9,64.33,78.26,78.81,79.74,80.58,92.6,114.6]:
    tone(t,117,.115,.39,3)
for t in [34.6,35.6,36.6]:tone(t,880,.059,.22)
for t in [7,37.6,47.2,56.5,68.1,111.28]:
    tone(t,98,.113,1.15,2);tone(t,147,.055,.83)
for t in [5.45,23,42.55,54.66,88.85,112.6,117,121]:
    for i,h in enumerate([293.66,440,587.33]):tone(t+i*.102,h,.054,.55)
for i in range(5):tone(102.39+i*.19,330*2**(i/6),.04,.29)
mix=vox+bed
for i,t in enumerate(timing['dest']):
    if t is None:continue
    end=t+timing['st'][i+1]-timing['st'][i]-.22
    sl=slice(idx(t),idx(end))
    margin=10*np.log10(np.mean(vox[sl]**2)/(1e-10+np.mean(bed[sl]**2)))
    print(i+1,round(float(margin),1))
    assert margin>10
mix=np.tanh(mix*1.46)
with wave.open(str(out/'mix.wav'),'wb') as f:
    f.setparams((2,2,R,0,'NONE','NONE'))
    f.writeframes(np.int16(mix*(24000/np.max(np.abs(mix)))).tobytes())
