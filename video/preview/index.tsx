import React from 'react';
import {Composition, Img, registerRoot, staticFile} from 'remotion';
import {Audio} from '@remotion/media';
import {C,Stage,Header,Callout,MONO,ramp,useT} from '../src/lib';
import timing from '../public/part123/timing.json';
import shots from '../public/part123/shots.json';

const starts=timing.starts;
const labels=['先寫測試','確認它能抓到錯','再動手做功能','寫下玩家想做的事','確認技術上怎麼做','規劃介面、資料與畫面','決定怎麼驗證','把案例拆成開發任務','失敗原因要符合預期','寫程式，讓同一個測試通過','整理程式，保留原來的行為','每改一小步，就重跑測試','三種對戰模式','兩人輪流落子','機器人回手','分享房碼','按下準備','甲與乙進入同一局','甲下在第六欄','乙看到同一顆棋子','現在換乙下','兩種斜線都沒通過','橫、直和兩種斜線都能辨識','前端測試全部通過','後端測試全部通過'];
const box=(on:boolean):React.CSSProperties=>({background:C.surface,borderRadius:18,boxSizing:'border-box',border:on?'7px solid '+C.focus:'2px solid '+C.dim,color:on?C.ink:C.muted,opacity:on?1:.63,display:'flex',justifyContent:'center',alignItems:'center',flexDirection:'column'});
const Flow=({beat,t}:{beat:number;t:number})=>{
 const top=['規格','技術研究','系統分析','測試計畫','任務拆解'];
 const bottom=['紅燈','綠燈','重構','重跑測試'];
 const intro=['寫下預期','確認能抓錯','實作功能'];
 const topY=beat<8?368-126*ramp(t,starts[3],.48):242;
 return <>
   {beat<3&&<div style={{position:'absolute',left:90,top:254,fontSize:32,color:C.muted}}>開發一個功能時，AI 先做什麼？</div>}
   {beat<3&&intro.map((s,i)=>i<=beat&&<React.Fragment key={s}>
     {i>0&&<div style={{position:'absolute',left:56+i*492,top:424,fontSize:48,color:C.dim}}>→</div>}
     <div style={{...box(i===beat),position:'absolute',top:354,left:115+i*492,width:386,height:207,fontSize:48,fontWeight:800}}>
     <span style={{fontSize:24,color:C.focus,fontFamily:MONO,marginBottom:15}}>0{i+1}</span>{s}</div>
   </React.Fragment>)}
   {beat>=3&&<div style={{position:'absolute',left:88,top:168,fontSize:27,letterSpacing:2,color:C.muted}}>規劃階段</div>}
   {top.map((s,i)=>i+3<=beat&&<React.Fragment key={s}>
     {i>0&&<div style={{position:'absolute',left:328+(i-1)*294,top:topY+31,fontSize:44,color:C.dim}}>→</div>}
     <div style={{...box(beat===i+3),position:'absolute',left:96+i*294,top:topY,width:232,height:124,fontSize:39,fontWeight:700,transform:'scale('+(1+.05*ramp(t,starts[i+3],.24))+')'}}>{s}</div>
   </React.Fragment>)}
   {beat>=8&&<>
    <svg width="1600" height="482" style={{position:'absolute',top:214,left:0}}>
     <path d="M1388 155 V180 Q1388 201 1367 201 H340 Q320 201 320 221 V263 M309 249 L320 263 L331 249" stroke={C.dim} strokeWidth="4" fill="none"/>
    </svg>
    <div style={{position:'absolute',left:88,top:396,fontSize:27,letterSpacing:2,color:C.muted}}>實作階段</div>
    {bottom.map((s,i)=>i+8<=beat&&<React.Fragment key={s}>
      {i>0&&<div style={{position:'absolute',left:454+(i-1)*325,top:538,fontSize:44,color:C.dim}}>→</div>}
      <div style={{...box(beat===i+8),position:'absolute',top:485,left:189+i*325,width:260,height:170,fontSize:42,fontWeight:800,transform:'scale('+(1+.05*ramp(t,starts[i+8],.2))+')'}}>
       <span style={{color:i===0?C.warn:C.focus}}>{s}</span>
       <span style={{fontSize:25,marginTop:10}}>{['測試如預期失敗','功能通過測試','每次只改一點','確認行為不變'][i]}</span>
      </div>
    </React.Fragment>)}
   </>}
 </>;
};
const keys=['menu','local','bot','room','ready'] as const;
const Game=({beat,t}:{beat:number;t:number})=>{
 const i=beat-12,key=keys[i], b=shots[key];
 const age=t-starts[beat], progress=ramp(t,starts[beat],.55);
 // 以實際定位框為中心。較小的房碼及按鈕保留左右脈絡。
 const scale0=[.48,.88,.86,.86,.86,.82][i], zoom=[1.05,1.18,1.50,1.88,1.88,1.70][i];
 const scale=scale0*(1+(zoom-1)*progress);
 const w=Math.min(1320,b.view.width*scale), h=Math.min(510,b.view.height*scale);
 const cx=b.x+b.width/2,cy=b.y+b.height/2;
 const left=Math.max(w-b.view.width*scale,Math.min(0,w/2-cx*scale));
 const top=Math.max(h-b.view.height*scale,Math.min(0,h/2-cy*scale));
 const bw=Math.max(560,b.width*scale+22),bh=b.height*scale+[24,22,42,54,40,32][i];
 const x=Math.max(8,Math.min(w-bw-8,left+cx*scale-bw/2));
 const y=Math.max(8,Math.min(h-bh-8,top+cy*scale-bh/2));
 return <div style={{position:'absolute',left:(1600-w)/2,top:417-h/2,width:w,height:h,borderRadius:14,overflow:'hidden',boxShadow:'0 16px 42px #100e1d'}}>
   <Img src={staticFile('part123/'+key+'.png')} style={{position:'absolute',left,top,width:b.view.width*scale,height:b.view.height*scale}}/>
   <div style={{position:'absolute',left:x,top:y,width:bw,height:bh,boxSizing:'border-box',borderRadius:12,
    border:age>=.55?'7px solid '+C.focus:'none',boxShadow:'0 0 0 2400px rgba(20,17,34,.70)'}}/>
 </div>
};
const Pair=({beat,t}:{beat:number;t:number})=>{
 const placed=t>=starts[18]+1.14;
 return <>{[0,1].map(i=>{
   const key=placed?(i?'after1':'after0'):i?'before1':beat===18?'hover0':'before0';
   const b=shots[key],left=74+i*748,W=704,H=492;
   const active=beat===17?false:beat===18?i===0:i===1;
   const target=beat===20?b.turn:b.cell,age=t-starts[beat];
   const pan=active?ramp(t,starts[beat],.55):0;
   const scale=.492*(1+.85*pan);
   const clamp=(n:number,low:number,high:number)=>Math.min(high,Math.max(low,n));
   const tx=scale*1280<W?(W-scale*1280)/2:clamp(W/2-(target.x+(beat===20?110:target.width/2))*scale,W-1280*scale,0);
   const ty=clamp(H/2-(target.y+target.height/2)*scale,H-1000*scale,0);
   const bw=beat===20?260:target.width*scale+22,bh=beat===20?65:target.height*scale+22;
   const x=tx+target.x*scale-11,y=ty+target.y*scale-(beat===20?22:11);
   return <React.Fragment key={i}>
    <div style={{position:'absolute',left,top:160,color:C.ink,fontWeight:800,fontSize:30}}>{i?'乙　／　後手':'甲　／　先手'}</div>
    <div style={{position:'absolute',left,top:210,width:W,height:H,overflow:'hidden',borderRadius:14,background:'#070b12'}}>
     <Img src={staticFile('part123/'+key+'.png')} style={{position:'absolute',left:tx,top:ty,width:1280*scale,height:1000*scale}}/>
     {active?<div style={{position:'absolute',left:x,top:y,width:bw,height:bh,boxSizing:'border-box',borderRadius:14,border:age>=.55?'7px solid '+C.focus:'none',boxShadow:'0 0 0 1700px rgba(20,17,34,.70)'}}/>:
      <div style={{position:'absolute',inset:0,background:beat===17?'transparent':'rgba(20,17,34,.70)'}}/>}
    </div>
    {active&&age>=.55&&<Callout text={labels[beat]} anchor="center" x={left+W/2} y={713}/>}
   </React.Fragment>
 })}{beat===17&&t-starts[17]>=.55&&<>
   <div style={{position:'absolute',left:65,top:201,width:1470,height:510,border:'7px solid '+C.focus,borderRadius:17,boxSizing:'border-box'}}/>
   <Callout text={labels[17]} anchor="center" x={800} y={714}/></>}</>;
};
const Results=({beat}:{beat:number})=>{
 const stats=beat>=23;
 const items=stats?[['前端','72 / 72','7 單元 ＋ 36 原模式 ＋ 29 線上'],['後端','148 / 148','31 單元 ＋ 117 整合']]:
 [['首次執行','紅燈','兩種斜線的測試都失敗'],['補上四方向','綠燈','勝方連線測試 7 / 7']];
 return <>{items.map(([name,value,note],i)=><div key={name} style={{...box(i===beat-(stats?23:21)),position:'absolute',left:148+680*i,top:255,width:622,height:347}}>
   <div style={{fontWeight:700,fontSize:34}}>{name}</div>
   <div style={{fontSize:78,fontWeight:800,color:!stats&&!i?C.warn:C.focus,margin:'24px 0'}}>{value}</div>
   <div style={{fontSize:30}}>{note}</div>
 </div>)}</>;
};
const Main=()=>{
 const t=useT(),beat=starts.filter(x=>x<=t).length-1;
 const line=timing.captions.find(c=>c.start<=t&&t<c.end);
 const title=beat<12?'道館四｜AI × TDD Workflow':beat<17?['四子棋｜選擇模式','同機雙人｜輪流落子','人機對戰｜機器人回手','線上對戰｜用房碼邀請朋友','線上對戰｜兩位玩家準備'][beat-12]:beat<21?'同一局線上對戰｜從甲落子到乙接手':beat<23?'怎麼知道哪些棋子該圈起來？':'四子棋｜完整回歸測試';
 return <Stage>
  <Audio src={staticFile('part123/voice.wav')}/>
  <Header t={t+.5} title={title} kicker={beat<12?'01   /   WORKFLOW':beat<21?'02   /   CONNECT FOUR     ·     本機實拍':beat<23?'02   /   008   ·   終局提示開發紀錄':'02   /   後續完整驗收'}/>
  {beat<12?<Flow beat={beat} t={t}/>:beat<17?<Game beat={beat} t={t}/>:beat<21?<Pair beat={beat} t={t}/>:<Results beat={beat}/>}
  {beat>=0&&(beat<12||beat>=21||(beat<17&&t-starts[beat]>=.55))&&<Callout anchor="center" text={labels[beat]} x={800} y={697}/>}
  {line&&<div style={{position:'absolute',top:812,width:1600,textAlign:'center',fontSize:38,fontWeight:700}}>{line.text}</div>}
 </Stage>;
};
const Root=()=> <Composition id="Part1-3" component={Main} durationInFrames={timing.frames} fps={25} width={1600} height={900}/>;
registerRoot(Root);
