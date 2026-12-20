# /// script
# dependencies = ["numpy","pillow"]
# ///
"""驗證第 28 句以前的影音、完整靜音尾段和解碼後的每一個焦點。"""
from pathlib import Path
import csv,json,sys,hashlib,subprocess as sp
import numpy as np
from PIL import Image
D=Path('out/closing')
F=D/'frames'
F.mkdir(exist_ok=True)
old=Path('out/final29/final.mp4')
new=Path(sys.argv[1] if len(sys.argv)>1 else 'out/道館四介紹影片.mp4')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(*cmd):return sp.check_output(cmd)
def probe(f,*options):return json.loads(read('ffprobe','-v','error',*options,'-of','json',f))
assert sha(old)=='eca2debcaf950f677d7739a3698c9e5384b516ea9a4b9fbe4c4e7e769b1a0411'
meta=probe(new,'-show_entries','stream=duration,nb_frames,r_frame_rate,width,height,codec_name,start_time:format=duration')
print(meta)
assert all(float(m['duration'])==110.8 for m in [*meta['streams'],meta['format']])
assert meta['streams'][0]['nb_frames']=='2770'
def packets(f,k):
 rows=probe(f,'-select_streams',k,'-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256')['packets']
 return [tuple(x[key] for key in ('pts','dts','duration','data_hash')) for x in rows]
for kind,n in [('v',2710),('a',5079)]:
 a,b=packets(old,kind),packets(new,kind)
 assert a[:n]==b[:n]
 print('identical packets',kind,n,'cut',b[n][0]/(90000 if kind=='v' else 48000))
def samples(f):
 return np.frombuffer(read('ffmpeg','-v','error','-i',f,'-vn','-ar','48000','-ac','1','-f','f32le','-'),dtype='<f4')
a,b=samples(old),samples(new)
cut=round(108.328*48000)
assert np.array_equal(a[:cut],b[:cut])
end=np.flatnonzero(abs(b)>10**(-32/20))[-1]/48000
print('PCM identical before',cut/48000,'last above -32dBFS',end,'last nonzero',np.flatnonzero(b)[-1]/48000)
assert not b[round(108.4*48000):].any()
loud=sp.run(['ffmpeg','-hide_banner','-nostats','-i',new,'-vn','-af','loudnorm=I=-16:TP=-1.5:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
measured=json.loads(loud[loud.rindex('{'):loud.rindex('}')+1])
print(measured['input_i'],'LUFS',measured['input_tp'],'dBTP')
def decoder(f,n):
 return sp.Popen(['ffmpeg','-v','error','-i',f,'-frames:v',str(n),'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
a=decoder(old,2710);b=decoder(new,2770)
early=list(csv.DictReader(open('out/final29/frames.csv')))[:2710]
assert len(early)==2710 and max(float(x['frames']) for x in early)==1
nodes=['規格','技術研究','系統分析','測試計畫','任務拆解','紅燈','綠燈','重構','重跑測試','紅燈 → 綠燈 → 重構']
cx=[212,506,800,1094,1388,319,644,969,1294,644]
size=900*1600*3
peaks=[];count=0
with open(D/'frames.csv','w') as f:
 out=csv.writer(f)
 out.writerow(['frame','sec','focus_count','target','border_center','peak'])
 for i in range(2770):
  raw=b.stdout.read(size)
  assert len(raw)==size
  if i<2710:
   assert raw==a.stdout.read(size),i
   r=early[i]
   n=int(float(r['frames']))
   out.writerow([i,i/25,n,'原片',r['cx'],''])
   count+=n
  else:
   j=i-2710
   im=np.frombuffer(raw,dtype='u1').reshape(900,1600,3)
   peak=int(im.max());peaks.append(peak)
   assert im[690:].max()<78 and im[:15].max()<78 and im[:,:40].max()<78 and im[:,1560:].max()<78,i
   # 綠框的兩條長水平線。依淡出亮度調低色彩門檻。
   r,g,z=im[160:690].astype('i2').transpose(2,0,1)
   mask=(g>peak*.80)&(g-z>peak*.20)&(r-z>peak*.13)
   ys=np.where(mask.sum(axis=1)>175)[0]
   bands=[v for v in np.split(ys,np.where(np.diff(ys)>1)[0]+1) if len(v)>=3]
   stage=min(9,j//4)
   if j<=56:
    assert len(bands)==2,(i,bands)
    xs=np.flatnonzero(mask[bands[0][len(bands[0])//2]])
    center=(int(xs[0])+int(xs[-1]))/2
    assert abs(center-cx[stage])<5 and (bands[0][0]<150)==(stage<5),(i,center,stage)
    assert (len(xs)>800)==(stage==9)
    count+=1
    out.writerow([i,i/25,1,nodes[stage],center,peak])
   else:
    assert peak<70 and len(bands)<=2
    out.writerow([i,i/25,'淡出','同一組淡出','',peak])
  if i>=2707 or i in (2620,2662,2680,2696,2700):
   Image.frombytes('RGB',(1600,900),raw).save(F/f'{i:04d}.png')
for p in [a,b]:assert p.stdout.read(1)==b'' and p.wait()==0
assert max(np.diff(peaks[49:]))<=0 and peaks[-1]<=2
print('RGB identical 2710/2710; full 2770; clear single focus',count,'fade',peaks[49:],'double 0; end silence 60/60 frames')
print('SHA256',sha(new))
