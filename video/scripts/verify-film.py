# /// script
# dependencies = ["numpy","pillow"]
# ///
"""核對預覽影音封包、解碼後前綴、全片單焦點與第三章時間表。"""
import subprocess as sp,json,csv,hashlib,math,sys
from pathlib import Path
import numpy as np
from PIL import Image
D=Path('out/chapter3')
frames=D/'frames'
frames.mkdir(exist_ok=True)
preview='out/Part1-3.mp4'
film=sys.argv[1] if len(sys.argv)>1 else 'out/chapter3/final.mp4'
def run(*args):return sp.check_output(args)
def sha(file):return hashlib.sha256(Path(file).read_bytes()).hexdigest()
assert sha(preview)=='6eb437f6832c3c91be591f97d7fb26d1c37faa0ddf200092fe84151442ae07be'
probe=json.loads(run('ffprobe','-v','error','-show_entries','stream=codec_name,width,height,duration,start_time,nb_frames,r_frame_rate:format=duration','-of','json',film))
print(probe)
assert all(float(s['duration'])==115 for s in [*probe['streams'],probe['format']])
assert probe['streams'][0]['nb_frames']=='2875'
def packets(file,kind):
 rows=json.loads(run('ffprobe','-v','error','-select_streams',kind,'-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256','-of','json',file))['packets']
 return [tuple(x[k] for k in ('pts','dts','duration','data_hash')) for x in rows]
for kind in 'va':
 a,b=packets(preview,kind),packets(film,kind)
 assert a==b[:len(a)] and b[len(a)][0]==65*(90000 if kind=='v' else 48000)
 print('identical packets',kind,len(a),'join PTS',b[len(a)][0])
def pcm(f,*params):return run('ffmpeg','-v','error','-i',f,*params,'-map','0:a','-ac','1','-ar','48000','-f','f32le','-')
audio=pcm(film,'-t','115')
prefix=pcm(preview,'-t','65')
assert audio[:len(prefix)]==prefix and len(prefix)==65*48000*4
print('PCM SHA256',hashlib.sha256(prefix).hexdigest())
def loud(f,start,end):
 log=sp.run(['ffmpeg','-v','info','-nostats','-i',f,'-vn','-af',f'atrim={start}:{end},asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
 info=json.loads(log[log.rindex('{'):log.rindex('}')+1])
 print('LUFS, true peak',start,end,info['input_i'],info['input_tp'])
for start,end in [(0,115),(0,65),(65,115)]:loud(film,start,end)
samples=np.frombuffer(audio,dtype='<f4')
loud_samples=np.flatnonzero(np.abs(samples)>10**(-32/20))
join=65*48000
print('join silence -32 dBFS',max(loud_samples[loud_samples<join])/48000,min(loud_samples[loud_samples>join])/48000)
source=np.frombuffer(pcm('public/chapter3/voice.wav'),dtype='<f4')
# AAC 的末包在 MP4 軌道只佔 896 個樣本。裸解碼會保留 128 個靜音填補樣本。
pad=len(samples)-join-len(source)
assert pad in (0,128)
assert not np.any(samples[join:join+pad])
corr=np.corrcoef(samples[join+pad:],source)[0,1]
print('join padding',pad,'samples; chapter3 correlation',corr)
assert corr>.99
d=json.loads(Path('public/chapter3/timing.json').read_text())
S=d['starts'];caps=d['captions']
def ceil(t):return math.ceil(t*25-1e-6)
selected={1623,1624,1625,1626,1627,2874}
for a,b in zip(S,S[1:]+[50]):
 i=1625+ceil(a)
 selected.update([i-2,i-1,i,i+1,i+2,1625+ceil((a+b)/2),1624+ceil(b)])
for c in caps:
 selected.update([1625+ceil((c['start']+c['end'])/2),1624+ceil(c['end'])])
for t in [14.47+.25,14.47+.50,20.51,21.26,21.94,43.58,43.73,43.94]:
 selected.update(range(1624+ceil(t),1627+ceil(t)))
def decode(f):
 return sp.Popen(['ffmpeg','-v','error','-i',f,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
old=decode(preview);new=decode(film)
size=1600*900*3
early=list(csv.DictReader(open('out/part123/check.csv')))
assert len(early)==1625 and max(float(r['green rectangles']) for r in early)==1
def center(mask):
 x=np.flatnonzero(mask.any(axis=0))
 return (x[0]+x[-1])/2 if len(x) else -1
def green(img):
 r,g,b=img.transpose(2,0,1)
 return (r>178)&(g>194)&(b<174)&(b>80)
def rectangle(img):
 # 檢查長條連續色線，排除文字與底部進度條。
 r,g,b=img.transpose(2,0,1)
 mask=green(img)|((r>205)&(g<175)&(b<175)&(g>82)&(b>82))
 coarse=mask[:,:-144:4]&mask[:,36:-108:4]&mask[:,72:-72:4]&mask[:,108:-36:4]&mask[:,144::4]
 rows=[]
 for y in np.flatnonzero(coarse.any(axis=1)):
  e=np.diff(np.r_[0,mask[y],0])
  if np.max(np.flatnonzero(e==-1)-np.flatnonzero(e==1))>145:rows.append(y)
 bands=[x for x in np.split(rows,np.where(np.diff(rows)>1)[0]+1) if 3<=len(x)<=12]
 return [(int(a[0])+160,int(a[-1])+160,center(mask[a])) for a in bands]
errors=[];centers=[];labels=[];active=0
with open(D/'all-frames.csv','w') as f:
 out=csv.writer(f);out.writerow(['frame','sec','chapter','beat','frames','cx','caption_x','label_x'])
 for i in range(2875):
  raw=new.stdout.read(size)
  assert len(raw)==size
  if i<1625:
   assert raw==old.stdout.read(size),i
   row=early[i]
   out.writerow([i,i/25,1 if i<675 else 2,*[row[k] for k in ('beat','green rectangles','center x','caption center','label center')]])
   active+=int(float(row['green rectangles']))
  else:
   a=np.frombuffer(raw,dtype='u1').reshape(900,1600,3)
   t=(i-1625)/25
   beat=sum(t>=s for s in S)-1
   expected=any(c['start']<=t<c['end'] for c in caps)
   sub=center(a[812:886,:,1]>180)
   tag=center(green(a[717:783]))
   if sub>=0:centers.append(sub)
   if tag>=0:labels.append(tag)
   bands=rectangle(a[160:690])
   cx=bands[0][-1] if bands else -1
   if len(bands)==2:active+=1
   want=1094 if beat==0 or beat>=22 else 448 if beat in (12,15,17,18,19) else 1152 if beat in (13,16,20) else 800
   if (len(bands)!=2 or (beat!=21 and abs(cx-want)>8) or expected!=(sub>=0) or (sub>=0 and abs(sub-800)>16) or (beat!=10 and abs(tag-800)>2) or (beat==10 and tag>=0)):
    errors.append((i,beat,bands,sub,tag,want))
   out.writerow([i,i/25,3,beat,len(bands)/2,cx,sub,tag])
  if i in selected:Image.frombytes('RGB',(1600,900),raw).save(frames/f'{i:04d}.png',compress_level=1)
for p in [old,new]:assert p.stdout.read(1)==b'' and p.wait()==0
print('prefix RGB 1625/1625 identical; total 2875; single',active,'saved',len(selected),'subtitle x',min(centers),max(centers),'tag x',min(labels),max(labels))
print('errors',len(errors),errors[:4])
assert not errors
