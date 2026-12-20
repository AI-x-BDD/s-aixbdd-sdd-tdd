import React from 'react';
import {Composition,registerRoot} from 'remotion';
import {Stage,Header,Callout,C,MONO,useT,ramp} from '../src/lib';
import data from '../public/chapter3/timing.json';
import records from '../public/chapter3/records.json';

const S=data.starts;
const at=(i:number)=>data.words[i].start;
const ink=C.ink,soft=C.muted,green=C.focus,red=C.warn;
const label=(x:number,y:number,s:string,size=36,color=ink,weight=600,mono=false)=>
 <text x={x} y={y} fontFamily={mono?MONO:undefined} fontWeight={weight} fontSize={size} fill={color} textAnchor="middle">{s}</text>;
const card=(x:number,y:number,w:number,h:number,border?:string,fill=C.surface)=>
 <rect x={x} y={y} width={w} height={h} fill={fill} rx={16} stroke={border??C.dim} strokeWidth={border?7:2}/>;
const arrow=(x:number,y:number,w:number)=><path d={`M${x} ${y}h${w}l-14 -12m14 12l-14 12`} stroke={C.dim} strokeWidth={4} fill="none"/>;
const line=(x:number,y:number,h:number,color=green)=><path d={`M${x} ${y}v${h}l-11 -12m11 12l11 -12`} stroke={color} strokeWidth={4} fill="none"/>;
const steps=['規格','技術研究','系統分析','測試計畫','任務拆解'];
function Plan({t,end}:{t:number;end:boolean}){
 const reveal=end?ramp(t,S[21],.72):1;
 const active=Math.min(3,Math.floor(reveal*4));
 const added=end&&t>=S[22],done=end&&t>=S[23];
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
    {added&&<rect x={232+1136*25/42} y={504} width={1136*17/42*ramp(t,S[22],.45)} height={28} rx={14} fill={done?green:red}/>}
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
function Timeline({t,b}:{t:number;b:number}){
 const morph=ramp(t,S[7],.5), insert=ramp(t,S[3],.42);
 const zoom=1+.085*ramp(t,S[7],.52)-.085*ramp(t,S[10]+1.28,.68);
 const accent=morph<.5?red:green;
 const row=['在線玩家','對手已到期','剛滿 30 秒','送出合法落子'];
 const captions=[['',''],['對手斷線','重連期限剛到'],['舊計畫的缺口','時間到了，還沒裁定勝負'],['在線玩家落子','系統拒絕了這一步'],['拒絕後立刻查資料庫','勝方是空的'],['開發時，AI 自己多測了','『期限剛到』的情況'],['原測試抓到漏存','有錯的版本亮紅燈，修好後轉綠']];
 const show=b>=7;
 const connect=ramp(t,S[10],.53);
 return <g transform={`translate(800 464) scale(${zoom}) translate(-800 -464)`}>
  {label(800,209,'對手斷線後，這一手發生在哪個時間點？',32,soft)}
  {arrow(180,314,1240)}
  {[285,800,1315].map((x,i)=><g key={i} opacity={i===1?insert:1} transform={i===1?`translate(0 ${-36*(1-insert)})`:undefined}>
    <circle cx={x} cy={314} r={12} fill={i===1?accent:C.dim}/>
    {label(x,282,['斷線滿 30 秒','在線玩家落子','系統裁定勝負'][i],34,i===1?accent:soft)}
  </g>)}
  <path d="M800 328V380" stroke={accent} strokeWidth={4} strokeDasharray="8 6"/>
  <rect x={155} y={380} width={1290} height={174} rx={16} fill={C.surface} stroke={accent} strokeWidth={7}/>
  {!show?<g>
    {label(800,450,captions[b][0],34,soft)}
    {label(800,515,captions[b][1],42,red,750)}
  </g>:<g>
    {row.map((value,i)=><g key={value} opacity={ramp(t,S[7]+i*.06,.32)}>
     {i>0&&<path d={`M${160+320*i} 405v${126*morph}`} stroke={C.dim} strokeWidth={2}/>}
     {label(320+i*320,442,['操作者','對方狀態','時間點','操作'][i],27,soft)}
     <g opacity={ramp(t,[at(70),at(74),at(76),at(78)][i],.18)}>
       {label(320+i*320,507,value,38,green,750)}
     </g>
    </g>)}
  </g>}
  {b===10&&<g>
   {line(800,558,45*connect)}
   <g opacity={connect}>
    {label(800,646,'拒絕後、同步前的首次讀取',38,ink,750)}
    {label(800,704,'去向：一個測試案例／確認勝方已保存',32,soft)}
   </g>
  </g>}
 </g>
}
function Compare({b}:{b:number}){
 const question=b===11,score=b===12||b===13,hist=b>=14&&b<=16;
 if(question)return <>
   {card(189,297,1222,242,green)}
   {label(800,389,'拒絕落子前，',46,soft)}
   {label(800,477,'要先存好勝負嗎？',62,green,800)}
 </>;
 if(b===14)return <>
   {card(189,294,1222,255,green)}
   {label(800,390,'保留同一項檢查',36,soft)}
   {label(800,481,'落子被拒後，立刻查資料庫',54,ink,800)}
 </>;
 const active=score?(b===13?1:0):hist?(b===16?1:0):(b===20?1:0);
 const cards=score?[['課程版','0 / 5','五次都沒有主動問'],['新版','5 / 5','五次都主動問了']]:
 hist?[['有錯的版本','紅燈','查不到勝方'],['修好的版本','綠燈','逾時勝方已保存']]:
 [['修正前','新增 1 則','到期後還能送出「好棋」'],['修正後','新增 0 則','拒絕到期者的新訊息']];
 return <>
  {label(800,218,score?'兩批各五次，只比較是否主動問保存時點':hist?'同一支測試，拒絕落子後先讀資料庫':'小周斷線滿 30 秒，送出「好棋」',31,soft)}
  {cards.map(([title,value,detail],i)=><g key={title} opacity={active===i?1:.40}>
   {card(106+704*i,265,684,319,active===i?green:undefined)}
   {label(448+704*i,339,title,34,soft)}
   {label(448+704*i,452,value,76,score?ink:i===0?red:green,800)}
   {label(448+704*i,527,detail,34)}
  </g>)}
  {score?<g>
   {Array.from({length:5},(_,i)=><circle key={i} cx={668+i*66} cy={646} r={19} fill={active?green:C.bg} stroke={C.dim} strokeWidth={2}/>)}
  </g>:hist?label(800,649,active?records.green:records.red,32,soft,600,true):
  label(800,649,active?`green.log   status=${records.after.status}   messages=${records.after.messages}`:`red.log   status=${records.before.status}   messages=${records.before.messages}`,32,soft,600,true)}
 </>;
}
const notes=['回到四子棋的測試計畫','計時已滿 30 秒','判定勝負之前，還有一個空檔','這一手原本可以下','下一次同步可能會補上結果','舊計畫沒有列出這種順序','在開發時抓到錯誤','把漏掉的情境寫成一列','誰在什麼狀態下操作？','何時做了什麼？','','選測試案例前，先問清楚','課程版沒有主動問','新版五次都主動問','同一支測試，跑兩個版本','預期逾時，實際卻是空值','修正後，同一支測試通過','回到作品的聊天功能','玩家到期後仍能發訊息','三組到期發訊測試都重現問題','先保存裁定，再拒絕新訊息','回到測試計畫，逐案核對','原稿只完整保留 25 案','人工補回後，才涵蓋 42 案'];
const Chapter=({hold=false}:{hold?:boolean})=>{
 const t=useT(),b=hold?20:Math.max(0,S.filter(x=>x<=t).length-1);
 const c=!hold&&data.captions.find(x=>x.start<=t&&t<x.end);
 const title=b===0?'回到原本的測試計畫':b<7?'期限到了，系統還沒判勝負':b<11?'把漏掉的那一步，寫進候選情境表':b<14?'AI 會主動問勝負什麼時候存嗎？':b<17?'新計畫能抓到同一個錯誤嗎？':b<21?'到期的玩家，還能發訊息嗎？':'逐案核對，補回少掉的檢查';
 const kicker=b<7?'四子棋　·　情境示意':b<11?'候選情境表　·　節錄':b<14?'主動提問比較':b<17?'歷史版本回放':b<21?'作品測試紀錄':'舊案覆核';
 return <Stage>
   <Header t={t+1} kicker={(b>=11&&b<21?'03 / TESTPLAN · ':'03   /   TESTPLAN　　 ')+kicker} title={title}/>
   <svg width={1600} height={900} style={{position:'absolute'}}>
    {b===0||b>=21?<Plan t={t} end={b>=21}/>:b<=10?<Timeline b={b} t={t}/>:<Compare b={b}/>}
   </svg>
   {notes[b]&&<Callout text={notes[b]} x={800} y={697} anchor="center"/>}
   {c&&<div style={{position:'absolute',top:812,width:1600,textAlign:'center',fontSize:38,fontWeight:700}}>{c.text}</div>}
   {hold&&<div style={{position:'absolute',inset:0,background:'black',opacity:Math.min(11/12,Math.max(0,(Math.round(t*25)-1100)/12))}}/>}
 </Stage>
};
const Root=()=> <>
 <Composition id="Chapter3" component={Chapter} defaultProps={{hold:false}} durationInFrames={1250} fps={25} width={1600} height={900}/>
 <Composition id="Hold" component={Chapter} defaultProps={{hold:true}} durationInFrames={1112} fps={25} width={1600} height={900}/>
</>;
registerRoot(Root);
