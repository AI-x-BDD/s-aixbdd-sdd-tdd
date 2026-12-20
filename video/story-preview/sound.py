"""使用原片語音與原創配樂，按取樣位置混音。"""
import array
import math
import subprocess
import sys
import wave

rate = 48000
mix = array.array('f', [0]) * (rate * 15 * 2)


def play(path, start, stop, dest, gain=1, fade=.015):
    samples = array.array('f', subprocess.check_output([
        'ffmpeg', '-v', 'error', '-ss', str(start), '-i', path, '-t',
        str(stop-start), '-ar', str(rate), '-ac', '2', '-f', 'f32le', '-']))
    offset = round(dest*rate)*2
    for i, value in enumerate(samples):
        mix[offset+i] += value * gain * min(1, i/480, (len(samples)-i)/(2*rate*fade))


def tone(start, length, freq, gain, decay, pitch=0):
    offset = round(start*rate)*2
    for i in range(round(length*rate)):
        t = i/rate
        phase = freq*t + pitch*(1-math.exp(-52*t))
        sample = gain*math.sin(math.tau*phase)*math.exp(-decay*t)
        for channel in (0, 1):
            mix[offset+2*i+channel] += sample


play(sys.argv[2], 0, 8.1, 0, .16, .34)
for cue in [(26.94,29.33,.34), (58.74,63.8,3), (64.89,66.82,8.23), (66.96,70.85,10.24)]:
    play(sys.argv[1], *cue)
tone(2.21, .5, 100, .25, 17, 4)
for beat in (10.28,11.08,11.88):
    tone(beat, .3, 880, .085, 31)
for hz in (98,196):
    tone(12.68, 1.85, hz, .14, 4)
scale = 28800/max(map(abs,mix))
with wave.open('mix.wav','wb') as out:
    out.setparams((2,2,rate,0,'NONE','NONE'))
    out.writeframes(array.array('h',(int(v*scale) for v in mix)).tobytes())
