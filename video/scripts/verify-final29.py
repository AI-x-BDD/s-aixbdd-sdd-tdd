# /// script
# dependencies = ["numpy","pillow"]
# ///
"""驗證與 115 秒版相同的前綴以及新尾句每一格。"""
import subprocess as sp,json,csv,hashlib,math,sys
from pathlib import Path
import numpy as np
from PIL import Image
D=Path('out/final29')
frames=D/'frames'
frames.mkdir(exist_ok=True)
preview='out/chapter3/final.mp4'
film=sys.argv[1] if len(sys.argv)>1 else 'out/final29/final.mp4'
def run(*args):return sp.check_output(args)
def sha(file):return hashlib.sha256(Path(file).read_bytes()).hexdigest()
assert sha(preview)=='d2b6bd6b3123141a7b5d1b690f4fb5f51655fb072606b98866fdc8a2c531830d'
probe=json.loads(run('ffprobe','-v','error','-show_entries','stream=codec_name,width,height,duration,start_time,nb_frames,r_frame_rate:format=duration','-of','json',film))
print(probe)
assert all(float(s['duration'])==118.4 for s in [*probe['streams'],probe['format']])
assert probe['streams'][0]['nb_frames']=='2960'
def packets(file,kind):
 rows=json.loads(run('ffprobe','-v','error','-select_streams',kind,'-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256','-of','json',file))['packets']
 return [tuple(x[k] for k in ('pts','dts','duration','data_hash')) for x in rows]
for kind,count in [('v',2710),('a',5079)]:
 a,b=packets(preview,kind),packets(film,kind)
 assert a[:count]==b[:count]
 print(kind,'identical packets',count,'join',b[count][0]/(90000 if kind=='v' else 48000))
def pcm(f,*params):return run('ffmpeg','-v','error','-i',f,*params,'-map','0:a','-ac','1','-ar','48000','-f','f32le','-')
def loud(f,start,end):
 log=sp.run(['ffmpeg','-v','info','-nostats','-i',f,'-vn','-af',f'atrim={start}:{end},asetpts=PTS-STARTPTS,loudnorm=I=-16:TP=-1.5:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
 info=json.loads(log[log.rindex('{'):log.rindex('}')+1])
 print('LUFS, true peak',start,end,info['input_i'],info['input_tp'])
for a,b in [(0,118.4),(0,108.328),(108.4,118.4)]:loud(film,a,b)
oldwave=np.frombuffer(pcm(preview),dtype='<f4')
newwave=np.frombuffer(pcm(film),dtype='<f4')
cut=round(108.328*48000)
assert np.array_equal(oldwave[:cut],newwave[:cut])
print('PCM identical to',cut/48000,'seconds')
peak=np.flatnonzero(abs(newwave)>10**(-32/20))
print('last pause / voice',peak[peak<cut].max()/48000,peak[peak>=cut].min()/48000,peak[-1]/48000)
print('first PCM difference',np.flatnonzero(oldwave!=newwave[:len(oldwave)])[0]/48000)
data=json.load(open('public/final29/timing.json'))
caps=data['captions']
select={2708,2709,2710,2711,2712,2959}
for c in caps:
 select.update([2710+round((c['start']+c['end'])*12.5),2709+round(c['end']*25)])
for t in [c['start'] for c in caps]+[.1,.2,.3,.5,.7,3.12,3.56,7.60,8.80]:
 select.update(range(2708+round(t*25),2713+round(t*25)))
def decode(f):
 return sp.Popen(['ffmpeg','-v','error','-i',f,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
old=sp.Popen(['ffmpeg','-v','error','-i',preview,'-frames:v','2710','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
new=decode(film)
size=1600*900*3
early=list(csv.DictReader(open('out/chapter3/all-frames.csv')))[:2710]
assert len(early)==2710 and max(float(r['frames']) for r in early)==1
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
tot=0
pos=[]
with open(D/'frames.csv','w') as f:
 out=csv.writer(f);out.writerow(['frame','sec','frames','cx','caption_x','label_x','label_bottom','caption_top'])
 for i in range(2960):
  raw=new.stdout.read(size)
  assert len(raw)==size
  if i<2710:
   assert old.stdout.read(size)==raw,i
   row=early[i]
   tot+=int(float(row['frames']))
   out.writerow([i,i/25,row['frames'],row['cx'],row['caption_x'],row['label_x'],'',''])
  else:
   t=(i-2710)/25
   img=np.frombuffer(raw,dtype='u1').reshape(900,1600,3)
   bands=rectangle(img[160:690])
   assert len(bands)==2 and abs(bands[0][-1]-bands[1][-1])<3,(i,bands)
   pos.append(bands[0][-1]);tot+=1
   m=green(img[690:800]); s=img[800:900,:,1]>180
   cx=center(m); sx=center(s)
   bottom=np.where(m.any(axis=1))[0][-1]+690
   top=np.where(s.any(axis=1))[0][0]+800 if sx>=0 else 900
   assert (sx>=0)==any(x['start']<=t<x['end'] for x in caps)
   assert abs(cx-800)<2 and (sx<0 or abs(sx-800)<14) and top-bottom>30
   out.writerow([i,i/25,1,pos[-1],sx,cx,bottom,top])
  if i in select:Image.frombytes('RGB',(1600,900),raw).save(frames/f'{i:04d}.png')
for p in [old,new]:assert p.stdout.read(1)==b'' and p.wait()==0
assert np.min(np.diff(pos))>=-2 and abs(pos[-1]-1094)<2
print('RGB 2710/2710 identical, 250 new frames checked, total',2960,'single',tot,'zero',2960-tot,'double 0, saved',len(select))
print('SHA256',sha(film))
