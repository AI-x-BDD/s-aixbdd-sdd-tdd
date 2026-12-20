# /// script
# dependencies = ["numpy","pillow"]
# ///
"""以已解碼像素及封包比對，檢查字幕、焦點及無黑場淡出。"""
import csv,hashlib,json,subprocess as sp,sys
from pathlib import Path
from PIL import Image
import numpy as np
root=Path('out/hold')
F=root/'frames'
F.mkdir(exist_ok=True)
old=Path('out/closing/final.mp4')
new=Path(sys.argv[1] if len(sys.argv)>1 else 'out/道館四介紹影片.mp4')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(old)=='aa47ff7ab78de03f93a63a815f076438303d9e3c3b1544a52ccbe2ed19077bcb'
def probe(f,*options):return json.loads(sp.check_output(['ffprobe','-v','error',*options,'-of','json',f]))
meta=probe(new,'-show_entries','stream=duration,nb_frames,r_frame_rate,width,height,codec_name,start_time:format=duration')
print(meta)
assert all(float(m['duration'])==109.48 for m in [*meta['streams'],meta['format']])
def packets(f,k):
 rows=probe(f,'-select_streams',k,'-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256')['packets']
 return [tuple(x[key] for key in ('pts','dts','duration','data_hash')) for x in rows]
a,b=packets(old,'a'),packets(new,'a')
assert a[:len(b)]==b
print('identical AAC packets',len(b))
a,b=packets(old,'v'),packets(new,'v')
assert a[:1681]==b[:1681] and a[2513:2710]==b[2513:2710] and len(b)==2737
assert all(x[:3]==y[:3] for x,y in zip(a[:2710],b[:2710]) if x[0]<67.24*90000 or x[0]>=100.52*90000)
def pcm(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',f,'-vn','-ar','48000','-ac','1','-f','f32le','-']),dtype='<f4')
a,b=pcm(old),pcm(new)
assert np.array_equal(a[:len(b)],b)
print('PCM identical',len(b),'last above -32dBFS',np.flatnonzero(abs(b)>10**(-32/20))[-1]/48000,'last nonzero',np.flatnonzero(b)[-1]/48000)
loud=sp.run(['ffmpeg','-hide_banner','-nostats','-i',new,'-vn','-af','loudnorm=I=-16:TP=-1.5:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
stats=json.loads(loud[loud.rindex('{'):loud.rindex('}')+1])
print(stats['input_i'],'LUFS',stats['input_tp'],'dBTP')
def decode(f,n):return sp.Popen(['ffmpeg','-v','error','-i',f,'-frames:v',str(n),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
a,b=decode(old,2710),decode(new,2737)
size=1600*900*3
original=list(csv.DictReader(open('out/closing/frames.csv')))
timing=json.loads(Path('public/chapter3/timing.json').read_text())
caps=timing['captions'][:-2]
saved={1680,1681,1874,1875,1908,1941,1942,1962,1986,1987,2283,2293,2322,2342,2377,2378,2419,2443,2472,2487,2512,2513,2662,2682}
saved.update(range(2695,2737))
def center(mask):
 x=np.flatnonzero(mask.any(axis=0))
 return (x[0]+x[-1])/2 if len(x) else -1
def rects(img):
 r,g,z=img.astype('i2').transpose(2,0,1)
 peak=img.max()
 mask=((g>peak*.78)&(g-z>peak*.20)&(r-z>peak*.13))|((r>peak*.78)&(r-g>peak*.26)&(r-z>peak*.26))
 coarse=mask[:,:-144:4]&mask[:,36:-108:4]&mask[:,72:-72:4]&mask[:,108:-36:4]&mask[:,144::4]
 rows=[]
 for y in np.flatnonzero(coarse.any(axis=1)):
  edges=np.diff(np.r_[0,mask[y],0])
  if np.max(np.flatnonzero(edges==-1)-np.flatnonzero(edges==1))>145:rows.append(y)
 bands=[x for x in np.split(rows,np.where(np.diff(rows)>1)[0]+1) if 3<=len(x)<=12]
 return [center(mask[x]) for x in bands]
errors=[];peaks=[];count=0;differences=[];unchanged=0
with open(root/'frames.csv','w') as f:
 out=csv.writer(f);out.writerow(['frame','sec','focus_count','border_x','caption','peak'])
 for i in range(2737):
  raw=b.stdout.read(size)
  assert len(raw)==size
  if i<2710:
   before=a.stdout.read(size)
   if i<1681 or i>=2513:assert raw==before,i
   if raw==before:unchanged+=1
  if i<1681:
   row=original[i]
   n=int(float(row['focus_count']));count+=n
   out.writerow([i,i/25,n,row['border_center'],'unchanged',''])
   continue
  img=np.frombuffer(raw,dtype='u1').reshape(900,1600,3)
  expected=float(original[min(2709,i)]['border_center'])
  sub=bool(img[812:886,:,1].max()>180)
  t=(i-1625)/25
  peaks.append(int(img.max()))
  lines=rects(img[160:690])
  if len(lines)==2:count+=1
  if len(lines)!=2 or any(abs(x-expected)>8 for x in lines) or sub!=any(c['start']<=t<c['end'] for c in caps):
   errors.append((i,lines,expected,sub))
  if i>=2702:assert img[805:,:,:].max()<75,i
  if i<2710 and raw!=before:
   diff=np.abs(img.astype('i2')-np.frombuffer(before,dtype='u1').reshape(img.shape))
   if 1875<=i<1987:diff[400:540,180:1420]=0
   if 2268<=i<2378:diff[290:366,865:1439]=0
   if 2419<=i<2513:diff[290:366,119:1480]=0
   differences.append((i,int(diff.max()),float(diff.mean())))
  out.writerow([i,i/25,len(lines)/2,lines[0] if lines else -1,int(sub),peaks[-1]])
  if i in saved:Image.frombytes('RGB',(1600,900),raw).save(F/f'{i:04d}.png')
for p in [a,b]:assert not p.stdout.read(1) and p.wait()==0
print('same RGB frames before hold',unchanged,'max outside text',max(differences,key=lambda x:x[1]),'mean max',max(differences,key=lambda x:x[2]))
print('peaks',peaks[-13:],'total',2737,'single',count,'errors',len(errors),errors[:6])
assert min(peaks)>0 and max(np.diff(peaks[-12:]))<0
assert not errors
print(sha(new))
