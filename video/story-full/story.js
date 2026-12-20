const tl=gsap.timeline({paused:true}), q=s=>document.querySelector(s)
window.__timelines=window.__timelines||{}
window.__timelines.main=tl
const enter=(s,t,y=38,d=.36)=>tl.from(s,{opacity:0,y,duration:d,ease:'power3.out'},t)
const leave=(s,t,d=.22)=>tl.to(s,{opacity:0,duration:d},t)
function el(parent,cls,content='',css={}){
 const o=document.createElement('div')
 o.className=cls;o.innerHTML=content;Object.assign(o.style,css);parent.append(o);return o
}
const px=n=>n+'px'
function page(start,end){
 const o=el(q('main'),'page')
 tl.set(o,{visibility:'hidden'},0).set(o,{visibility:'visible'},start)
 leave(o,end-.21,.21);tl.set(o,{visibility:'hidden'},end)
 return o
}
function type(p,t,x,y,size,txt,cls='',center=false){
 const o=el(p,'type '+cls,txt,{left:px(x),top:px(y),fontSize:px(size)})
 if(center)gsap.set(o,{xPercent:-50})
 enter(o,t,Math.min(45,size*.58));return o
}
function title(p,t,tag,msg){
 type(p,t,108,175,36,tag,'tag')
 type(p,t+.12,104,250,82,msg)
}
function disc(p,t,x,y,r,cls=''){
 const o=el(p,'disc '+cls,'',{left:px(x-r),top:px(y-r),width:px(r*2),height:px(r*2)})
 tl.from(o,{opacity:0,scale:.05,ease:'back.out(1.7)',duration:.35},t)
 return o
}
function beam(p,t,x,y,w,color='#355260',d=.5){
 const o=el(p,'beam','',{left:px(x),top:px(y),width:px(w),background:color})
 tl.from(o,{scaleX:0,duration:d,ease:'power1.inOut'},t);return o
}
function set(s,t,txt,color){tl.set(s,{textContent:txt,...(color?{color}:{})},t)}
for(const [t,end,str] of subs){
 const s=document.createElement('span');s.textContent=str;q('#sub').append(s)
 enter(s,t-.045,9,.1);leave(s,end-.09,.085)
}
for(const [t,n] of [[.01,'01　/　四子棋'],[9.87,'02　/　開發流程'],[26.85,'03　/　歷史情境重現'],[56.37,'04　/　追查漏測'],[71.4,'05　/　改造測試計畫'],[97.38,'06　/　實驗與驗證'],[114.37,'07　/　修正後重現']])set('#top',t,n)
tl.from('#rail',{scaleX:0,duration:126,ease:'none'},0)
tl.from('#footage',{scale:1.06,x:-44,duration:2.85,ease:'power2.out'},0)
enter('#hero .kicker',.04);enter('h1',.15,88);enter('#hero p',.58)
tl.fromTo('#wipe',{x:-2300},{x:2300,duration:.49,ease:'power1.inOut'},2.8)
leave('#one',3.02,.02);enter('#two',3.04,0,.02)
q('#matrix').innerHTML='<div class="dot"></div>'.repeat(220)
gsap.utils.toArray('.dot').forEach((o,i)=>tl.from(o,{scale:.1,opacity:0,duration:.2,ease:'back.out(1.8)'},3.19+i*.0102))
enter('#score .kicker',3.12)
tl.fromTo('#total',{textContent:0},{textContent:220,snap:{textContent:1},duration:2.24,ease:'none'},3.19)
enter('#score h2',5.43);enter('#parts',3.85)
leave('#score',6.93);tl.to('#matrix',{scale:1.55,opacity:.19,duration:.45},6.93)
enter('#hole',7.09,0);enter('#gaptext',7.1)
tl.from('#hole',{scale:3,duration:.52,ease:'expo.out'},7.09)
leave('#two',9.65)
{
 const p=page(9.87,18.9)
 title(p,9.88,'WORKFLOW　/　規劃','從一句需求，到一項任務')
 const line=type(p,10.33,110,426,60,'「連成四顆，讓贏的棋子<b>亮起來</b>。」')
 beam(p,10.66,180,687,1510)
 const steps=['規格','技術研究','系統分析','測試計畫','任務拆解']
 steps.forEach((s,i)=>{
   const x=186+377*i,t=[11.38,13.82,14.64,15.94,17.28][i]
   disc(p,10.4+i*.15,x,690,46,'empty')
   disc(p,t,x,690,46)
   type(p,t,x,783,51,s,'',true)
   if(i<4)beam(p,t+.25,x+47,687,282,'#40ddd2',.5)
 })
}
{
 const p=page(18.89,26.85)
 title(p,18.91,'TDD　/　實作','斜向連四，哪四顆要亮？')
 const xs=[210,373,536,699]
 for(let i=0;i<4;i++){
   const y=782-117*i
   disc(p,19.15+i*.16,xs[i],y,57)
   const ring=disc(p,22.88+i*.14,xs[i],y,72,'empty')
   Object.assign(ring.style,{border:'7px solid #ffe368',background:'transparent',boxShadow:'0 0 38px #ffce4b55'})
 }
 ;[['01','先寫測試','兩種斜線都失敗','red'],['02','補齊四個方向','連線測試  7 / 7','cyan'],['03','重構','重跑測試','gold']].forEach(([n,s,m,c],i)=>{
   let t=[19.27,22.43,24.35][i],y=418+i*162
   type(p,t,920,y,40,n,c+' mono');type(p,t,1020,y-10,55,s)
   type(p,t+.34,1020,y+61,39,m,c);beam(p,t,918,y+129,810)
 })
}
q('#three').remove()
function board(p,t){
 const o=el(p,"replay","",{position:'absolute',right:'86px',top:'140px',width:'900px',height:'780px'})
 o.innerHTML='<img src="board.png">'
 enter(o,t,20);return o
}
{
 const p=page(26.83,43.71)
 board(p,26.9)
 type(p,26.9,105,182,39,'線上雙人　/　重連規則','tag')
 type(p,27,104,284,77,'<b>小明</b>　對戰　<em>小華</em>')
 const status=type(p,27.4,108,458,63,'兩人都在線')
 set(status,29.55,'輪到小華下棋')
 set(status,30.68,'小明斷線了','#ffcb4d')
 set(status,32.44,'小明的重連期限','#ffcb4d')
 const count=type(p,32.48,101,565,112,'30 秒','mono gold')
 const hua=type(p,30.96,110,803,50,'小華仍在線','cyan')
 set(hua,34.83,'小華沒有 30 秒落子限制')
 beam(p,32.6,112,747,718,'#f7d154',5.01)
 set(count,37.57,'重連逾時','#ff6a89')
 set(status,37.57,'小明仍未連回')
 set(hua,40.18,'小華一直在線')
 set(status,41.37,'小明逾時落敗')
 set(count,42.49,'小華獲勝','#55ffee')
}
{
 const p=page(43.69,50.4)
 const img=board(p,43.75)
 type(p,43.81,104,200,39,'缺陷版　/　重連期限剛到','tag')
 type(p,44.09,104,325,68,'小華點了第 5 欄')
 const mark=el(img,'','',{position:'absolute',left:'522px',top:'655px',border:'6px dashed #ffe258',borderRadius:'50%',width:'103px',height:'103px'})
 enter(mark,45.21,0)
 tl.to(mark,{backgroundColor:'#fc3861',scale:.85,duration:.18,repeat:1,yoyo:true},46.33)
 type(p,47.18,104,502,71,'落子被拒絕','red')
 type(p,48.49,104,700,57,'有記錄小華獲勝嗎？','gold')
}
{
 const p=page(50.44,59.82)
 title(p,50.48,'DATABASE　/　缺陷版','同一局，晚一步查就變了')
 beam(p,50.84,181,612,1500)
 disc(p,50.91,279,615,32,'miss')
 type(p,50.85,182,450,54,'拒絕後立即讀取')
 type(p,51.41,182,700,78,'勝方　<em>null</em>')
 disc(p,53.5,982,615,25,'empty')
 type(p,53.52,982,509,40,'下一次同步','gold',true)
 disc(p,54.66,1590,615,32)
 type(p,54.66,1270,450,54,'同步後再讀取')
 type(p,54.74,1270,700,78,'勝方　<b>小華</b>')
 const cursor=disc(p,51.29,279,615,12)
 tl.to(cursor,{x:1311,duration:1.22,ease:'power2.inOut'},53.52)
 tl.to(cursor,{x:0,duration:.65},56.68)
 type(p,57.26,183,816,40,'關鍵就在第一次讀取','red')
}
{
 const p=page(59.81,71.36)
 title(p,59.86,'TESTPLAN　/　原計畫 BE-28','AI 寫測試時，多測了哪一種？')
 beam(p,60.2,207,571,1506)
 ;['期限前','剛滿 30 秒','已經裁定'].forEach((s,i)=>{
   const t=[60.5,64.33,61.1][i],x=350+610*i
   disc(p,t,x,574,43,i===1?'miss':'')
   type(p,t,x,433,54,s,i===1?'red':'',true)
   type(p,t+.26,x,685,54,['先落子，再到期','裁定前送出落子','先裁定，再落子'][i],'',true)
 })
 const tag=type(p,64.8,960,794,44,'原計畫漏列','red',true)
 leave(tag,67.72);type(p,68.0,960,794,53,'換個新對話，還會想到嗎？','gold',true)
}
{
 const p=page(71.35,84.91)
 title(p,71.42,'SKILL　/　testplan  v7','把漏掉的一手，寫進候選情境表')
 const example=type(p,72.1,106,505,92,'<em>剛滿 30 秒</em>，還沒裁定。')
 leave(example,74.46)
 const values=['在線玩家','對手已斷線','剛滿 30 秒','送出落子']
 ;['操作者','對方狀態','時間點','操作'].forEach((s,i)=>{
   const x=110+i*436,t=74.63+i*.46
   type(p,t,x,456,42,'0'+(i+1)+'　'+s,'grey')
   beam(p,t+.1,x,554,383)
   const a=[78.26,78.81,79.74,80.58][i]
   beam(p,a,x,554,383,'#43eee4',.25)
   type(p,a,x,612,57,values[i],'cyan')
 })
 type(p,82.16,111,803,51,'預期結果還不確定？　<span class="gold">先釐清，再選案例。</span>')
}
{
 const p=page(84.89,93.96)
 type(p,84.98,104,185,37,'AI 提問　/　保存時點','tag')
 type(p,85.24,104,280,78,'拒絕落子前，要先存好勝負嗎？')
 type(p,88.62,110,424,55,'<b>要。</b> 先保存，再回覆。')
 beam(p,88.84,180,692,1530)
 ;['保存勝負','回覆拒絕','立刻查資料庫','下次同步'].forEach((s,i)=>{
   const x=260+i*465,t=[89.0,90.48,92.52,91.39][i]
   disc(p,t,x,695,35,i===3?'empty':'')
   type(p,t,x,779,50,s,i===2?'gold':'',true)
 })
}
{
 const p=page(93.95,97.4)
 title(p,93.99,'check_testplan.py　/　逐列核對','這個情境，最後去哪裡？')
 type(p,94.27,109,484,67,'剛滿 30 秒落子　<b>→　測試案例 BE-26</b>')
 type(p,95.01,110,674,46,'其他去向　／　待釐清問題　／　附理由的不適用','grey')
 type(p,95.5,110,785,43,'腳本查欄位與去向，實際抓錯還要跑測試。','gold')
}
{
 const p=page(97.38,104.94)
 title(p,97.43,'S6　/　同題跨批比較，各五次','AI 會主動問保存時點嗎？')
 ;['課程版','新版 v7'].forEach((s,i)=>{
   const y=493+196*i,t=[100.5,102.39][i]
   type(p,98.02+i*.44,130,y-43,63,s)
   for(let j=0;j<5;j++)disc(p,t+.19*j,630+167*j,y,47,i?'':'empty')
   type(p,t+.72,1460,y-63,96,i?'5 / 5':'0 / 5',i?'cyan mono':'grey mono')
 })
 type(p,101.44,129,825,40,'固定拒絕回應、比較首次讀取結果　／　新版 3 份計畫做到。','gold')
}
{
 const p=page(104.93,114.41)
 title(p,104.95,'BE-26　/　歷史版本回放','新對話，照計畫寫一支測試')
 type(p,105.46,112,402,44,'只提供需求與計畫，不提供舊測試和實作。','grey')
 type(p,107.68,112,490,42,'調整加入房間的回應碼、未裁定的資料格式。目標斷言不變。','gold')
 ;['缺陷版　863461a','修正版　5a8f0c1'].forEach((s,i)=>{
   const x=110+i*894,t=i?112.38:110.93
   beam(p,109.89,x,606,798)
   type(p,109.89,x,646,42,s,'mono')
   type(p,t,x,735,66,i?'通過　勝方為小華':'失敗　勝方為空',i?'cyan':'red')
 })
}
{
 const p=page(114.39,120.87)
 board(p,114.48)
 type(p,114.56,106,217,38,'修正版　/　小華仍在線','tag')
 type(p,115.32,104,315,88,'小明重連逾時')
 type(p,116.88,109,524,60,'①　記錄<b>小華獲勝</b>')
 type(p,118.82,109,682,60,'②　拒絕落子，棋盤不變')
}
{
 const p=page(120.86,125.97)
 for(let i=0;i<4;i++)disc(p,120.92+.15*i,756+136*i,313,52)
 type(p,121.1,960,463,85,'這一次，AI 多想了一步。','',true)
 type(p,122.52,960,602,85,'下一次，測試計畫裡就有。','cyan',true)
 type(p,123.26,960,817,35,'CONNECT FOUR     /     AI × TDD','tag',true)
}
tl.to('main',{opacity:0,duration:.65},125.35)
tl.seek(0)
