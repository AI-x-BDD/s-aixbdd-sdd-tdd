import React from 'react';
import {Composition,registerRoot} from 'remotion';
import {Stage,Header,Callout,C,useT,ramp} from '../src/lib';
import timing from '../public/final29/timing.json';
const S=[0,timing.marked,timing.restored];
const ink=C.ink,soft=C.muted,green=C.focus,red=C.warn;
const label=(x:number,y:number,s:string,size=36,color=ink,weight=600,mono=false)=>
 <text x={x} y={y} fontFamily={mono?'SF Mono':undefined} fontWeight={weight} fontSize={size} fill={color} textAnchor="middle">{s}</text>;
const card=(x:number,y:number,w:number,h:number,border?:string,fill=C.surface)=>
 <rect x={x} y={y} width={w} height={h} fill={fill} rx={16} stroke={border??C.dim} strokeWidth={border?7:2}/>;
const arrow=(x:number,y:number,w:number)=><path d={`M${x} ${y}h${w}l-14 -12m14 12l-14 12`} stroke={C.dim} strokeWidth={4} fill="none"/>;
const line=(x:number,y:number,h:number,color=green)=><path d={`M${x} ${y}v${h}l-11 -12m11 12l11 -12`} stroke={color} strokeWidth={4} fill="none"/>;
const steps=['規格','技術研究','系統分析','測試計畫','任務拆解'];
function Plan({t,end}:{t:number;end:boolean}){
 const reveal=end?ramp(t,S[0],.72):1;
 const active=Math.min(3,Math.floor(reveal*4));
 const added=end&&t>=S[1],done=end&&t>=S[2];
 return <>
  {steps.map((s,i)=><g key={s} opacity={i===active?1:.53}>
    {i>0&&arrow(56+i*294,283,32)}
    {card(96+i*294,221,232,124,i===active?green:undefined)}
    {label(212+i*294,297,s,39,i===active?green:ink,700)}
  </g>)}
  {active===3&&<>
   {line(1094,349,53)}
   {end?<g>
    {card(154,413,1292,244,undefined)}
    {label(800,471,'舊案例覆核　／　42 案',34,soft)}
    <rect x={232} y={504} width={1136} height={28} rx={14} fill={C.bg}/>
    <rect x={232} y={504} width={1136*25/42} height={28} rx={14} fill={green}/>
    {added&&<rect x={232+1136*25/42} y={504} width={1136*17/42*ramp(t,S[1],.45)} height={28} rx={14} fill={done?green:red}/>}
    {label(550,606,'原稿完整保留 25 案',40)}
    {added&&label(1135,606,done?'人工補回 17 案':'17 案少了部分檢查',38,done?green:red)}
   </g>:<g>
    {card(154,413,1292,222)}
    {label(800,483,'舊計畫只列兩種順序',42)}
    {label(485,571,'先落子，再到期',37,soft)}
    {label(1115,571,'先裁定，再落子',37,soft)}
    <path d="M800 530V590" stroke={C.dim} strokeWidth={2}/>
   </g>}
  </>}
 </>;
}

const LastLine=()=>{
 const t=useT();
 const c=timing.captions.find(x=>x.start<=t&&t<x.end);
 return <Stage>
   <Header t={t+1} kicker="03   /   TESTPLAN　　 舊案覆核" title="逐案核對，補回少掉的檢查"/>
   <svg width={1600} height={900} style={{position:'absolute'}}><Plan t={t} end={true}/></svg>
   <Callout text="17 個測試少了部分檢查 → 人工補回" x={800} y={697} anchor="center"/>
   {c&&<div style={{position:'absolute',top:812,width:1600,textAlign:'center',fontSize:38,fontWeight:700}}>{c.text}</div>}
 </Stage>
};
const Root=()=> <Composition id="LastLine" component={LastLine} durationInFrames={250} fps={25} width={1600} height={900}/>;
registerRoot(Root);
