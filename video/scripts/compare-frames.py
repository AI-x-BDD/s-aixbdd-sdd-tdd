# /// script
# dependencies = ["numpy"]
# ///
"""從 video/ 執行。逐格比對舊版與定稿的 PNG 及解碼後的 MP4。"""
import subprocess
import sys
from pathlib import Path
import numpy as np

def stream(path):
    return subprocess.Popen(['ffmpeg','-v','error','-i',path,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)

def compare(label,old,new):
    left,right=stream(old),stream(new)
    changed=[]
    outside=[]
    error=0
    maximum=0
    bounds=[1600,900,0,0]
    size=900*1600*3
    for frame in range(1500):
        a,b=left.stdout.read(size),right.stdout.read(size)
        assert len(a)==len(b)==size
        if a==b: continue
        changed.append(frame)
        delta=np.abs(np.frombuffer(a,dtype=np.uint8).astype(np.int16)-np.frombuffer(b,dtype=np.uint8)).reshape(900,1600,3)
        if frame>=1418:
            y,x=np.nonzero(delta.any(axis=2))
            bounds=[min(bounds[0],x.min()),min(bounds[1],y.min()),max(bounds[2],x.max()),max(bounds[3],y.max())]
            # 只有 56.72 秒起允許舊署名區出現差異。
            delta[792:880,200:1400]=0
        if delta.any():
            outside.append(frame)
            error+=int(delta.sum())
            maximum=max(maximum,int(delta.max()))
    for proc in (left,right):
        assert not proc.stdout.read(1)
        assert proc.wait()==0
    print(label,'不同畫格數',len(changed),'首末',changed[:1],changed[-1:])
    print('片尾差異外框',list(map(int,bounds)),'署名區外不同畫格數',len(outside))
    print('署名區外最大通道差',maximum,'平均絕對差',error/(1500*size-82*1200*88*3))
    if label=='PNG':
        assert changed==list(range(1418,1500)) and not outside

compare('PNG','out/reference-png/element-%04d.png','out/final-png/element-%04d.png')
compare('MP4','.private/with-bgm/Workflow.mp4',sys.argv[1] if len(sys.argv)>1 else 'out/Workflow.mp4')
