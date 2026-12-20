// 第三章只輸出兩張獨立的靜態檢視圖，無音訊與影片時間軸。
import {chromium} from '../../connect-four/frontend/node_modules/@playwright/test/index.mjs';
import {writeFileSync,mkdirSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
const browser=await chromium.launch();
const folder='out/part123/';
mkdirSync(folder,{recursive:true});
const p=await browser.newPage({viewport:{width:1600,height:900}});
const ink='#F4F0FF',soft='#C4BDD5',green='#D8EF8A',red='#FF8A8A',muted='#847B97';
const label=(x,y,s,size,color=ink,align='middle',weight=600)=>`<text x="${x}" y="${y}" text-anchor="${align}" font-size="${size}" fill="${color}" font-weight="${weight}">${s}</text>`;
const rect=(x,y,w,h,color,stroke='none',width=0)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${color}" rx="16" stroke="${stroke}" stroke-width="${width}"/>`;
for(const next of [false,true]){
 const color=next?green:red;
 const row=['在線玩家','對手已到期','剛滿 30 秒','送出合法落子'];
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900" font-family="PingFang TC,sans-serif">
 <rect width="1600" height="900" fill="#201D31"/>
 ${label(80,58,'03　/　TESTPLAN　　 四子棋線上對戰　・　情境示意',18,soft,'start')}
 ${label(80,119,next?'把漏掉的那一步，寫進候選情境表':'期限到了，系統還沒判勝負',44,ink,'start',800)}
 <path d="M80 148H840" stroke="${muted}" stroke-width="2"/>
 ${label(800,216,'對手斷線後，這一手發生在哪個時間點？',32,soft)}
 <path d="M180 314H1420l-20-14m20 14-20 14" fill="none" stroke="${muted}" stroke-width="5"/>
 ${[285,800,1315].map((x,i)=>`<circle cx="${x}" cy="314" r="12" fill="${i===1?color:muted}"/>${label(x,282,['斷線滿 30 秒','在線玩家落子','系統裁定勝負'][i],34,i===1?color:soft)}`).join('')}
 <path d="M800 328V380" stroke="${color}" stroke-width="4" stroke-dasharray="8 6"/>
 ${rect(155,380,1290,174,'#373249',color,7)}
 ${next?row.map((s,i)=>label(320+i*320,442,['操作者','對方狀態','時間點','操作'][i],26,soft)+label(320+i*320,507,s,38,green)).join(''):label(800,450,'舊計畫的缺口',32,red)+label(800,513,'漏了「已到期、還沒裁定就落子」這一列',42,red)}
 ${next?`<path d="M800 558V621m-12-14 12 14 12-14" fill="none" stroke="${green}" stroke-width="4"/>${label(800,671,'拒絕後、同步前的首次讀取',36)}${label(800,726,'查資料庫，確認勝方已保存',30,soft)}`:label(800,676,'原本只列「先落子」和「先裁定」',36,soft)}
 ${label(800,853,next?'我改用候選情境表，列出誰在什麼狀態、何時做什麼。':'對手斷線剛滿三十秒，系統還沒判勝負。',38)}
 </svg>`;
 const file=folder+(next?'candidate':'gap');
 writeFileSync(file+'.svg',svg);
 await p.goto(pathToFileURL(file+'.svg').href);
 await p.screenshot({path:file+'.png'});
}
await browser.close();
