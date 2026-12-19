# /// script
# dependencies = ["numpy"]
# ///
"""逐格讀取成片，核對綠框及各卡片標題區的亮度。"""
import numpy as np, json, subprocess, sys, csv
from pathlib import Path
name=sys.argv[1]
legacy=name.endswith('sample')
full=name in ('Workflow','Workflow-next')
if full:
 story=json.load(open('public/story.json'))
 scenes=story['scenes']
else:
 data=json.load(open('public/data.json'))['segs']['1']
 f=data['focus']
 scenes=[dict(beats=f[:2],start=0),dict(beats=f[2:],start=4.76 if legacy else f[2])]
p=subprocess.Popen(['ffmpeg','-v','error','-i','out/'+name+'.mp4','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
csvfile=open('out/'+name+'-frames.csv','w')
out=csv.writer(csvfile)
out.writerow(['frame','sec','scene','expected','lit','borders','caption','maxima'])
errors=[]; prev=None; frame=0
while True:
 raw=p.stdout.read(1600*900*3)
 if not raw: break
 a=np.frombuffer(raw,dtype=np.uint8).reshape(900,1600,3)
 t=frame/25
 scene=max(i for i,s in enumerate(scenes) if s['start']<=t)
 beats=scenes[scene]['beats']
 want=[i+1 for i,b in enumerate(beats) if b<=t][-1:] 
 centers=[335,800,1265] if len(beats)==3 else [472,1128]
 maxima=[int(a[246:348,c-145:c+145,1].max()) for c in centers]
 lit=[i+1 for i,m in enumerate(maxima) if m>137]
 strip=a[330:490:10]
 idx=np.where(np.all((strip[:,:,0]>165)&(strip[:,:,1]>190)&(strip[:,:,2]<166),axis=0))[0]
 edges=[int(i[0]) for i in np.split(idx,np.where(np.diff(idx)>2)[0]+1) if len(i)>=3]
 caption=bool(a[812:886,:,1].max()>172)
 row=[frame,t,scene,want,lit,edges,caption,maxima]
 out.writerow(row)
 if (scene,lit,len(edges))!=prev: print(frame,t,scene,lit,edges,maxima)
 prev=(scene,lit,len(edges))
 if not legacy:
  if full:
   lines=story['captions']
   expected=any(c['start']<=t<c['end'] for c in lines)
  else: expected=.72<=t<=10.21 and not (data['starts'][2]-.6<=t<5.12)
  if lit!=want or len(edges)!=2*len(want) or caption!=expected: errors.append(row)
 frame+=1
assert p.wait()==0
print('frames',frame,'errors',len(errors),errors[:2])
assert frame==(1500 if full else 300) and not errors
