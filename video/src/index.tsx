import React from 'react';
import {Composition, registerRoot, staticFile} from 'remotion';
import {Audio} from '@remotion/media';
import {Stage,Header,C,MONO,Callout,Subtitles,seg,useT,ramp,FPS,W,H} from './lib';

const Board=()=> <div style={{display:'grid',gridTemplateColumns:'repeat(7, 30px)',gap:6,margin:'12px auto',width:246}}>
  {Array.from({length:42},(_,i)=><div key={i} style={{width:30,height:30,borderRadius:'50%',boxSizing:'border-box',background:i===38?C.warn:C.bg,border:i===39?'3px dashed '+C.focus:'none'}}/>)}
</div>;

type Card = [string, React.ReactNode, string, string, string?];
type Scene = {title:string;kicker:string;cards:Card[];beats:number[]};
const Panel:React.FC<Scene>=({title,kicker,cards,beats})=>{
  const t=useT();
  const index=beats.filter(x=>x<=t).length-1;
  const move=ramp(t,beats[Math.max(0,index)],.38);
  const triple=cards.length===3, pitch=triple?465:655, w=triple?398:524;
  const center=(i:number)=>800+(i-(cards.length-1)/2)*pitch;
  const x=center(Math.max(index,0));
  const zoom=1+.18*(index>0?1:move);
  const pan=(800-x+(index>0?pitch*(1-move):0))*(triple ? .02 : .06)*(index>0?1:move);
  const step=story.order.filter(x=>x<=t).length-1;
  const callout=beats===story.scenes[3].beats && step>=0
    ? ['時間到了','系統還沒判勝負','玩家就在這時下棋'][step]
    : t>=story.example && index===1 ? '例如，沒有直接查資料庫' : cards[index]?.[3];
  return <>
    <Header t={t+.5} kicker={kicker} title={title}/>
    <div style={{position:'absolute',top:423,left:0,width:1600,height:0,transform:`translateX(${pan}px) scale(${zoom})`}}>
      {cards.map(([name,value,desc,,color],i)=><div key={i} style={{position:'absolute',left:center(i)-w/2,top:-163,width:w,height:326,background:C.surface,borderRadius:22,textAlign:'center',overflow:'hidden'}}>
        <div style={{fontSize:26,letterSpacing:2,color:C.muted,fontWeight:600,marginTop:27}}>{name}</div>
        {typeof value==='string'?<><div style={{fontSize:Math.min(triple?62:68,(w-30)/value.replace(/[a-zA-Z0-9 ]/g,'x').split('').reduce((sum,c)=>sum+(c==='x' ? .64 : 1),0)),fontFamily:/^(HTTP|null|timeout)/.test(value)?MONO:undefined,fontWeight:800,lineHeight:'90px',margin:'32px 0 20px',color:color||C.ink}}>{value}</div>
        <div style={{fontSize:Math.min(30,(w-25)/desc.length),fontWeight:600}}>{desc}</div></>:value}
        {i!==index && <div style={{position:'absolute',inset:0,background:'rgba(32,29,49,.70)'}}/>}
      </div>)}
      {index>=0 && <div style={{position:'absolute',left:x-w/2,top:-163,width:w,height:326,borderRadius:22,boxSizing:'border-box',border:'7px solid '+C.focus}}/>}
    </div>
    {index>=0 && <Callout x={800} y={695} text={callout} anchor="center" o={ramp(t,beats[index],.18)}/>}
  </>;
};
const Opening=()=>{
  const t=useT(), {starts:s,focus:f}=seg(1);
  const second=t>=f[2];
  return <>
    {second?<Panel kicker="BE-26   /   863461a   /   測試示意" title="落子被拒絕後，誰贏了？" beats={f.slice(2)} cards={[
      ['01   /   對手離線','30 秒','送出落子請求','剛滿 30 秒，還沒裁定勝負'],
      ['02   /   系統回應','HTTP 409','棋盤仍只有一顆棋','系統拒絕這一步'],
      ['03   /   立即讀取','null','勝方欄位是空的','拒絕後立刻查，勝負還沒存',C.warn]
    ]}/>:<Panel kicker="CHALLENGE 04   /   TESTPLAN" title="用測試規劃 Workflow 找出四子棋漏測的情境" beats={f.slice(0,2)} cards={[
      ['01   /   WORKFLOW','測試規劃','列出可能漏測的情境','先找出測試沒涵蓋的時點'],
      ['02   /   四子棋',<Board/>,'','對手剛好離線 30 秒，還能下嗎？']
    ]}/>}
    {(t<s[2]-.6 || second) && <Subtitles n={1}/>}
  </>;
};
const Preview=()=> <Stage><Audio src={staticFile('v3.wav')}/><Opening/></Stage>;
import story from '../public/story.json';

const Score=({count}:{count:number})=><div style={{marginTop:24}}>
  <div style={{fontSize:72,fontWeight:800}}>{count} / 5</div>
  <div style={{display:'flex',justifyContent:'center',gap:15,marginTop:26}}>
    {[1,2,3,4,5].map(i=><div key={i} style={{width:38,height:38,borderRadius:19,background:i<=count?C.focus:C.bg,border:'2px solid '+C.dim}}/>)}
  </div>
</div>;
const Message=()=> <div style={{margin:'30px auto',width:360}}>
  <div style={{borderRadius:'22px 22px 2px 22px',background:C.ink,color:C.bg,padding:14,fontSize:44,fontWeight:800}}>好棋</div>
  <div style={{fontSize:28,color:C.warn,marginTop:22}}>已新增訊息　＋1</div>
</div>;
const sections:Omit<Scene,'beats'>[]=[
  {kicker:'AI × TDD   /   四子棋',title:'開發四子棋時，測試計畫漏了一個情境',cards:[
    ['四子棋',<Board/>,'','我用測試驅動流程開發四子棋'],
    ['測試計畫','漏列一種情境','落子剛好碰上對手斷線到期','對手斷線到期時，另一位玩家還能下棋嗎？']]},
  {kicker:'四子棋   /   線上對戰示意',title:'落子被拒絕，勝負存了嗎？',cards:[
    ['對手斷線 30 秒','剛好到期','系統還沒判定勝負','對手斷線 30 秒'],
    ['另一位玩家下棋','拒絕落子','棋盤沒有多一顆棋','這一步沒有下成功'],
    ['立刻查資料庫','勝方是空的','系統漏存了勝負','要在下一次同步前檢查',C.warn]]},
  {kicker:'開發時的測試   /   BE-28',title:'AI 寫測試時，補上了計畫沒列的情境',cards:[
    ['問題出在哪裡？','漏存勝負','下一次同步前先查資料庫','開發時就發現了這個錯誤'],
    ['AI 寫測試時','加測第三種','deadline 分支','AI 自行加測剛好到期的那一步'],
    ['測試抓到錯誤','紅燈 → 綠燈','863461a → 5a8f0c1','先重現漏存，修正後測試通過']]},
  {kicker:'舊測試計畫   /   落子與逾時',title:'舊計畫漏了哪一種順序？',cards:[
    ['第一種　已列','先下棋','下棋後，對手才到期','第一種，先下棋再到期'],
    ['第二種　已列','先判勝負','判定勝負後才下棋','第二種，先判勝負再下棋'],
    ['第三種　漏列','剛好到期','還沒判勝負，玩家就下棋','漏掉的是第三種順序',C.warn]]},
  {kicker:'測試計畫   /   候選情境表',title:'把每種情況逐條列成表',cards:[
    ['改寫測試計畫','先列情境','請 AI 列出可能的情況','先列清楚，再決定怎麼測'],
    ['誰、狀態、時間、動作','玩家下棋','對手斷線剛滿 30 秒','誰在什麼狀態、什麼時間做什麼？'],
    ['列成表後','逐條檢查','還有什麼需要問清楚？','這一步被拒絕時，勝負要存好了嗎？']]},
  {kicker:'S6   /   兩批各五次',title:'AI 會主動問「勝負什麼時候存」嗎？',cards:[
    ['改版前',<Score count={0}/>,'','五次都沒有主動問'],
    ['改版後',<Score count={5}/>,'','五次都主動問了']]},
  {kicker:'BE-26   /   同一支測試',title:'落子被拒絕後，立刻查勝負',cards:[
    ['照新計畫寫測試','查資料庫','調整兩項測試前提','兩個版本都檢查同一件事'],
    ['有錯的版本   /   863461a','紅燈','查不到勝方','舊版本漏存了勝負',C.warn],
    ['修好的版本   /   5a8f0c1','綠燈','小華獲勝','修好後，立刻就能查到勝方',C.focus]]},
  {kicker:'四子棋   /   聊天測試示意',title:'斷線滿 30 秒的玩家，還能發訊息嗎？',cards:[
    ['用在作品上','測試聊天','把同一套寫法用在發訊息','換個操作，看看有沒有漏測'],
    ['斷線滿 30 秒的玩家','已到期','不應再發新訊息','玩家斷線剛滿 30 秒'],
    ['修正前   /   小周',<Message/>,'','系統竟然收下了這則訊息']]},
  {kicker:'測試驅動開發   /   發訊息',title:'先重現錯誤，再修程式',cards:[
    ['先寫測試','紅燈','多了一則訊息','測試重現了錯誤',C.warn],
    ['再修程式','先判定勝負','再檢查發訊資格','拒絕到期玩家的新訊息'],
    ['重跑測試','綠燈','沒有新增訊息','測試通過了',C.focus]]},
  {kicker:'測試計畫   /   舊測試覆核',title:'新版重寫計畫，還需要人工核對',cards:[
    ['舊測試完整保留','25 / 42','','先把新版和舊測試逐條對照'],
    ['少了部分檢查','17 個 → 人工補回','', '十七個舊測試少了部分檢查'],
    ['補齊後','42 / 42','','人工補回後，才涵蓋全部舊測試']]}
];
const Full=()=>{
  const t=useT();
  const i=story.scenes.filter(s=>s.start<=t).length-1;
  const line=story.captions.find(c=>t>=c.start&&t<c.end);
  return <Stage>
    <Audio src={staticFile('narration.wav')}/>
    <Panel {...sections[i]} beats={story.scenes[i].beats}/>
    {line && <div style={{position:'absolute',left:0,right:0,top:812,textAlign:'center',fontSize:38,fontWeight:700}}>{line.text}</div>}
  </Stage>;
};
const Root=()=> <>
  {seg(1) && <Composition id="Fixed" component={Preview} width={W} height={H} fps={FPS} durationInFrames={300}/>}
  <Composition id="Workflow" component={Full} width={W} height={H} fps={FPS} durationInFrames={1500}/>
</>;
registerRoot(Root);
