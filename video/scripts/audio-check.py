# /// script
# dependencies = ["numpy"]
# ///
"""核對整片響度、真峰值、長度和旁白對齊。"""
import json
import subprocess
import sys
import numpy as np

def pcm(path):
    raw = subprocess.check_output(['ffmpeg','-v','error','-i',path,'-ar','48000','-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,dtype='<f4').reshape(-1,2).astype(np.float64)

def loudness(path):
    result = subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',path,'-vn','-af',
        'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json','-f','null','-'],
        capture_output=True,text=True,check=True)
    stats = json.loads(result.stderr[result.stderr.rindex('{'):result.stderr.rindex('}')+1])
    print(path,stats['input_i'],'LUFS',stats['input_tp'],'dBTP')
    return float(stats['input_i']),float(stats['input_tp'])

file = sys.argv[1] if len(sys.argv)>1 else 'out/Workflow.mp4'
probe = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',
    'stream=duration,start_time,codec_name,nb_frames,width,height,r_frame_rate:format=duration','-of','json',file]))
print(probe)
video,audio = probe['streams']
assert (video['codec_name'],audio['codec_name'])==('h264','aac')
assert (video['width'],video['height'],video['nb_frames'],video['r_frame_rate'])==(1600,900,'1500','25/1')
assert all(float(stream['duration'])==60 for stream in [video,audio,probe['format']])
assert all(float(stream['start_time'])==0 for stream in [video,audio])
loudness('out/voice.wav')
integrated,peak=loudness(file)
assert abs(integrated+16)<=.5 and peak<=-1
ref=pcm('public/narration.wav')
actual=pcm(file)[:len(ref)]
assert len(actual)==len(ref)==60*48000
def corr(a,b):
    return float(np.sum(a*b)/(np.linalg.norm(a)*np.linalg.norm(b)))
active=[corr(a,b) for a,b in zip(np.split(actual,60),np.split(ref,60)) if np.max(abs(b))>.001]
print('解碼音軌與純旁白相關係數',corr(actual,ref),'有聲秒最低值',min(active))
print('最後三秒最大振幅',np.max(abs(actual[-3*48000:])))
assert min(active)>.99 and np.max(abs(actual[-3*48000:]))<1e-5
