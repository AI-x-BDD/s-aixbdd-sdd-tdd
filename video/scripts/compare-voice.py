"""逐樣本核對未重錄段落。比較混音前的雙聲道人聲。"""
import subprocess
from pathlib import Path
def pcm(path):
    return subprocess.check_output(['ffmpeg','-v','error','-i',path,'-f','s24le','-ar','44100','-ac','2','-'])
def section(track,start,end):
    return track[round(start*44100)*6:round(end*44100)*6]
old=pcm('.private/pre-intro/voice.wav')
new=pcm('out/voice.wav')
for n,a,b,delay in [(2,12.48,20.24,1),(3,20.44,32.70,1),(4,32.85,38.66,1),(5,38.82,46.90,1),(6,47.04,55.52,1)]:
    assert section(old,a,b)==section(new,a+delay,b+delay),n
    print(n,a,b,round(a+delay,2),round(b+delay,2),'PCM identical')
