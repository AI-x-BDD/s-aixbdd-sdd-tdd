import React from 'react';
import {Composition,registerRoot} from 'remotion';
import {C,Stage,Header,useT} from '../src/lib';

// 沿用 preview/index.tsx 的兩排座標、節點尺寸與折線。掃過後只留輪廓。
const rows=[
  [['規格',''],['技術研究',''],['系統分析',''],['測試計畫',''],['任務拆解','']],
  [['紅燈','測試如預期失敗'],['綠燈','功能通過測試'],['重構','每次只改一點'],['重跑測試','確認行為不變']]
];
const Closing=()=>{
 const frame=Math.round(useT()*25);
 const step=Math.floor(frame/4),group=frame>=36;
 const fade=Math.min(1,(59-frame)/10);
 return <Stage>
   <Header t={1} kicker="01   /   WORKFLOW" title="道館四｜AI × TDD Workflow"/>
   <div style={{position:'absolute',left:88,top:168,fontSize:27,letterSpacing:2,color:C.muted}}>規劃階段</div>
   <div style={{position:'absolute',left:88,top:396,fontSize:27,letterSpacing:2,color:C.muted}}>實作階段</div>
   <svg width="1600" height="482" style={{position:'absolute',top:214,left:0,opacity:group ? .26:1}}>
    <path d="M1388 155 V180 Q1388 201 1367 201 H340 Q320 201 320 221 V263 M309 249 L320 263 L331 249" stroke={C.dim} strokeWidth="4" fill="none"/>
   </svg>
   {rows.map((row,r)=>row.map(([name,desc],i)=>{
     const id=i+r*5, chosen=group&&r===1&&i<3, on=!group&&id===step;
     const opacity=on||chosen?1:group ? .24:id<step ? .63:.42;
     const arrow=group&&r===1&&i<3;
     return <React.Fragment key={name}>
       {i>0&&<div style={{position:'absolute',left:r?454+(i-1)*325:328+(i-1)*294,top:r?538:273,
         fontSize:44,color:arrow?C.focus:C.dim,opacity:arrow?1:group ? .24:.9}}>→</div>}
       <div style={{position:'absolute',left:r?189+i*325:96+i*294,top:r?485:242,
          width:r?260:232,height:r?170:124,borderRadius:18,boxSizing:'border-box',
          transform:'scale(1.05)',background:C.surface,display:'flex',alignItems:'center',justifyContent:'center',
          flexDirection:'column',border:on?'7px solid '+C.focus:'2px solid '+C.dim,opacity}}>
        <span style={{fontSize:r?42:39,fontWeight:r?800:700,color:r&&i===0?C.warn:on||chosen?C.focus:C.ink}}>{name}</span>
        {desc&&<span style={{fontSize:25,fontWeight:800,marginTop:10}}>{desc}</span>}
       </div>
     </React.Fragment>;
   }))}
   {group&&<div style={{position:'absolute',left:162,top:468,width:965,height:206,borderRadius:26,boxSizing:'border-box',border:'7px solid '+C.focus}}/>}
   <div style={{position:'absolute',inset:0,background:'black',opacity:1-fade*fade*(3-2*fade)}}/>
 </Stage>
};
const Root=()=> <Composition id="Closing" component={Closing} width={1600} height={900} fps={25} durationInFrames={60}/>;
registerRoot(Root);
