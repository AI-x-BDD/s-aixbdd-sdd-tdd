// 在既有 online-e2e 隔離服務操作。只記錄公開畫面和元素座標。
import {chromium,expect} from '../../connect-four/frontend/node_modules/@playwright/test/index.mjs';
import {writeFileSync,mkdirSync} from 'node:fs';
const folder='public/part123/';
mkdirSync(folder,{recursive:true});
const browser=await chromium.launch();
const shots={},errors=[],requests=[];
const button=(p,name)=>p.getByRole('button',{name,exact:true});
const board=p=>p.getByRole('grid');
async function page(){
  const ctx=await browser.newContext({viewport:{width:1280,height:720},deviceScaleFactor:2});
  const p=await ctx.newPage();
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(['error','warning'].includes(m.type())) errors.push(m.type())});
  p.on('response',r=>{if(r.url().includes('/api/'))requests.push(r.status())});
  await p.goto('http://127.0.0.1:5194/');
  await expect(button(p,'線上雙人')).toBeVisible();
  return p;
}
async function shot(p,name,locator){
  await p.mouse.move(1,1);
  await p.waitForTimeout(750);
  await p.evaluate(()=>document.fonts.ready);
  const b=await locator.boundingBox();
  if(!b)throw Error(name);
  shots[name]={...b,view:p.viewportSize()};
  await p.screenshot({path:folder+name+'.png'});
  console.log(name,b);
}
const move=(p,n)=>button(p,'第 '+n+' 欄').click();
const empty=p=>p.getByRole('gridcell',{name:/空位$/});
try{
 const p=await page();
 await shot(p,'menu',p.locator('.mode-options'));
 await button(p,'雙人對戰').click();
 for(const n of [4,3,5,4,6,5])await move(p,n);
 await expect(empty(p)).toHaveCount(36);
 await shot(p,'local',board(p));
 const bot=await page();
 await button(bot,'與機器人對戰').click();
 await move(bot,4);
 await expect(bot.getByText('第 3 手')).toBeVisible();
 await expect(empty(bot)).toHaveCount(40);
 await shot(bot,'bot',bot.getByRole('region',{name:'機器人',exact:true}));
 const host=await page(),guest=await page();
 await button(host,'線上雙人').click();
 await host.getByLabel('暱稱').fill('小林');
 await button(host,'建立房間').click();
 const code=host.getByTestId('room-code');
 await expect(code).toBeVisible();
 await shot(host,'room',code);
 await button(guest,'線上雙人').click();
 await button(guest,'加入').click();
 await guest.getByLabel('暱稱').fill('小周');
 await guest.getByLabel('房碼').fill(await code.textContent());
 await button(guest,'加入房間').click();
 await expect(host.getByText('小周',{exact:true})).toBeVisible();
 await shot(host,'ready',button(host,'準備'));
 await Promise.all([host,guest].map(p=>button(p,'準備').click()));
 for(const p of [host,guest])await expect(empty(p)).toHaveCount(42);
 const first=await host.getByTestId('online-turn').textContent()==='輪到你'?host:guest;
 const second=first===host?guest:host;
 for(const [who,n] of [[first,4],[second,3],[first,4],[second,5]]){
  await expect(who.getByTestId('online-turn')).toHaveText('輪到你');
  await move(who,n);
 }
 for(const p of [host,guest])await expect(empty(p)).toHaveCount(38);
 const pair=[first,second];
 const cell=p=>p.locator('[data-row="6"][data-column="6"]');
 const turn=p=>p.getByTestId('online-turn');
 for(const p of pair){
   await p.setViewportSize({width:1280,height:1000});
   await p.mouse.move(1,1);
   await expect(p.getByTestId('room-code')).toHaveText(await code.textContent());
 }
 await expect(turn(first)).toHaveText('輪到你');
 await expect(turn(second)).toHaveText('輪到對手');
 await first.waitForTimeout(800);
 const state=async(p,name)=>{
   const data={};
   for(const [key,el] of Object.entries({turn:turn(p).locator('..'),cell:cell(p),board:board(p),column:button(p,'第 6 欄')})){
     data[key]=await el.boundingBox();
   }
   data.state=await turn(p).locator('..').innerText();
   data.value=await cell(p).getAttribute('aria-label');
   data.view=p.viewportSize();
   shots[name]=data;
   await p.screenshot({path:folder+name+'.png'});
   console.log(name,data.state,data.value);
 };
 await Promise.all(pair.map((p,i)=>state(p,'before'+i)));
 await button(first,'第 6 欄').hover();
 await expect(first.getByRole('img',{name:'落點預覽'})).toBeVisible();
 await state(first,'hover0');
 await move(first,6);
 await Promise.all([expect(turn(first)).toHaveText('輪到對手'),expect(turn(second)).toHaveText('輪到你')]);
 for(const p of pair) {
   await p.mouse.move(1,1);
   await expect(empty(p)).toHaveCount(37);
   await expect(cell(p)).not.toHaveAttribute('aria-label',/空位$/);
 }
 await first.waitForTimeout(1050);
 await Promise.all(pair.map((p,i)=>state(p,'after'+i)));
 if(shots.after0.value!==shots.after1.value)throw Error('兩頁不同步');
 if(errors.length||requests.some(n=>n>=400))throw Error('瀏覽器或服務錯誤');

 writeFileSync(folder+'shots.json',JSON.stringify(shots,null,2));
 console.log('API',requests.length,'HTTP failures',requests.filter(n=>n>=400),'console',errors);
}finally{await browser.close()}
