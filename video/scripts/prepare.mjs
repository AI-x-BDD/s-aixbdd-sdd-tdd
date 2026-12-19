import {readFileSync, writeFileSync, mkdirSync} from 'node:fs';
mkdirSync('public',{recursive:true});
mkdirSync('out',{recursive:true});
const words=JSON.parse(readFileSync('.private/v3.json','utf8'));
const lines=[],starts=[];
let line='';
const focus=[];
for(const word of words){
  const time=Math.round((word.start+.72+(lines.length>=2 ? .8 : 0))*1000)/1000;
  if(!line) starts.push(time);
  if(['這','四','剛','系','沒'][focus.length]===word.text[0]) focus.push(time);
  line+=word.text;
  if(/[，。]$/.test(line)){lines.push(line);line='';}
}
if(lines.length!==5 || focus.length!==5) throw Error('請核對樣片斷句及時長');
writeFileSync('public/data.json',JSON.stringify({segs:{1:{lines,starts,dur:words.at(-1).end+1.82,focus}}},null,2));
// 只在缺少原開場 WAV 時，從已保存的音檔無損重建剪輯。
import {existsSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
if(!existsSync('public/v3.wav')){
  const split=starts[2]-1.52;
  execFileSync('ffmpeg',['-v','error','-i','.private/v3.mp3','-filter_complex',
    '[0:a]atrim=end='+split+',asetpts=PTS-STARTPTS,adelay=720:all=1,apad=pad_dur=0.8[a];[0:a]atrim=start='+split+',asetpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=0:a=1,apad=whole_dur=12','public/v3.wav']);
}
