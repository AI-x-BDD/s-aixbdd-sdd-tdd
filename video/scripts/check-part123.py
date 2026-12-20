# /// script
# dependencies = ["numpy","pillow"]
# ///
"""檢查 65 秒預覽，保存全尺寸中段、尾端與換焦前後畫格。"""
import subprocess as sp, json, csv, math
from pathlib import Path
from PIL import Image
import numpy as np
D=Path('out/part123')
frames=D/'frames'
frames.mkdir(exist_ok=True,parents=True)
data=json.load(open('public/part123/timing.json'))
S=data['starts']
T=data['captions']
path='out/Part1-3.mp4'
probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,duration,nb_frames,r_frame_rate:format=duration','-of','json',path]))
assert all(float(s['duration'])==65 for s in [*probe['streams'],probe['format']])
print(probe)
selected=set()
def boundary(t):return math.ceil(t*25-1e-7)
for a,b in zip(S,S[1:]+[65]):
  i=boundary(a)
  selected.update([i-1,i,i+1,boundary((a+b)/2),boundary(b)-1])
for c in T:selected.update([boundary((c['start']+c['end'])/2),boundary(c['end'])-1])
for s in S[12:21]+[42.54]:
 i=boundary(s+(.55 if s!=42.54 else 0))
 selected.update(range(i-2,i+3))
def runs(ar):
 idx=np.where(ar)[0]
 return [v for v in np.split(idx,np.where(np.diff(idx)>1)[0]+1) if len(v)>=3]
def center(mask):
 x=np.where(np.any(mask,axis=0))[0]
 return float(x[0]+x[-1])/2 if len(x) else -1
def mask(img):
 r,g,b=img.transpose(2,0,1)
 return (r>175)&(g>200)&(b<177)&(b>78)
p=sp.Popen(['ffmpeg','-v','error','-i',path,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
errors=[];align=[];frames_with_box=0
with open(D/'check.csv','w') as f:
 out=csv.writer(f);out.writerow(['frame','sec','beat','green rectangles','center x','caption center','label center','caption'])
 for i in range(1625):
  a=np.frombuffer(p.stdout.read(1600*900*3),dtype='u1').reshape(900,1600,3)
  t=i/25
  beat=sum(t>=s for s in S)-1
  title=next((c['text'] for c in T if c['start']<=t<c['end']),'')
  sub=center(a[812:886,:,1]>180)
  label=center(mask(a[720:785]))
  g=mask(a[158:(712 if beat==17 else 692)])
  # 長水平連續亮綠線至少 75px、相鄰三列以上。排除亮綠字。
  # 先篩選，再確認是連續的框線，避免文字筆畫誤判。
  coarse=g[:,0:-72:4]&g[:,12:-60:4]&g[:,24:-48:4]&g[:,36:-36:4]&g[:,48:-24:4]&g[:,60:-12:4]&g[:,72::4]
  valid=np.zeros(len(g),dtype=bool)
  for row in np.where(coarse.any(axis=1))[0]:
   edges=np.diff(np.r_[0,g[row],0])
   valid[row]=np.max(np.where(edges==-1)[0]-np.where(edges==1)[0])>=75
  ys=runs(valid)
  lines=[(int(row[0]+158),int(row[-1]+158)) for row in ys]
  pos=center(g[ys[0][len(ys[0])//2]:ys[0][len(ys[0])//2]+1]) if ys else -1
  expected=beat>=0 and (beat<12 or beat>=21 or t-S[beat]>=.55)
  if expected:
   frames_with_box+=1
   xs=[308,800,1292,212,506,800,1094,1388,319,644,969,1294,800,800,800,800,762,800,426,1174,1018,459,1139,459,1139]
   assert abs(pos-xs[beat])<12,(i,beat,pos,xs[beat])
   want_label=426 if beat==18 else 1174 if beat in (19,20) else 800
   assert abs(label-want_label)<2,(i,label,want_label)
  if (len(lines)!=2*int(expected) or bool(title)!=(sub>=0) or (sub>=0 and abs(sub-800)>15) or (label>=0)!=expected):
   errors.append([i,beat,lines,sub,label,expected])
  if sub>=0:align.append(sub)
  out.writerow([i,t,beat,len(lines)/2,pos,sub,label,title])
  if i in selected: Image.fromarray(a).save(frames/f'{i:04d}.png',compress_level=1)
 assert p.stdout.read(1)==b'' and p.wait()==0
print('frames',i+1,'saved',len(selected),'single expected',frames_with_box,'caption center',min(align),max(align),'errors',len(errors),errors[:6])
measure=sp.run(['ffmpeg','-hide_banner','-nostats','-i',path,'-vn','-af','loudnorm=I=-16:TP=-1.5:print_format=json','-f','null','-'],capture_output=True,text=True,check=True).stderr
print(measure[measure.rindex('{'):measure.rindex('}')+1])
assert not errors
