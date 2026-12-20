from pathlib import Path as P
import json,hashlib,zipfile,subprocess,secrets,tempfile,sys
v=P(__file__).resolve().parent
p=v.parent
z=zipfile.ZipFile(p.parent/'v3-results/evidence.zip')
fixed=zipfile.ZipFile(p/'inputs.zip')
base=zipfile.ZipFile(v/'baseline.zip')
def sha(b):return hashlib.sha256(b).hexdigest()
def cmd(*a):return subprocess.check_output(a)
def dump(n,x): (v/n).write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
def old(n):
 out={}
 for k,h in json.loads(z.read(n+'.json')).items():
  if k.startswith('.'):continue
  b=z.read(n+'/'+k);assert sha(b)==h;out[k]=b
 return out
data={k:old(k) for k in ['s01','a01','b01',*['reg'+x for x in 'abcdefgh']]}
s=data['s01']
assert s['workflow.md'] in P('docs/四子棋/workflow-提示詞-v3.md').read_bytes()
for f,b in s.items():
 if f.startswith('reference/connect-four/'):
  src=cmd('git','show','863461a:'+f[10:].removesuffix('.txt'))
  assert all(l.strip() in src for l in b.splitlines())
  if f.endswith('Store.java.txt'):
   import re
   blocks=re.findall(rb'^    (?:public|private) [^\n]+\{\n.*?^    }',b,re.M|re.S)
   print('read blocks',len(blocks));assert len(blocks)==8 and all(block in src for block in blocks)
s['需求.md']=s['需求.md'].replace(b'- **FR-011**','  重連期限滿 30 秒即生效。對局內的落子、同步、離開及發送訊息受此規則約束。即使背景程序尚未裁定，受影響操作也須在回應前完成並保存應有裁定。拒絕不產生請求本身的變更，仍須保存獨立生效的裁定。唯讀訊息查詢不改變棋局。\n- **FR-011**'.encode())
for k,files in json.loads((p/'inputs.json').read_text()).items():
 out=data[k]={}
 for f,h in files.items():
  b=fixed.read(k+'/'+f);assert sha(b)==h;out[f]=b
  if f.startswith('.'):assert base.read(f)==b
  if f.startswith('reference/'):assert s[f]==b
 assert len(out)==21
def case(n,files):
 data[n]={'specs/001-stock/'+f:b.encode() for f,b in files.items()}
stock={k.split('/',2)[2]:b.decode() for k,b in data['regc'].items()}
plan="""# 技術計畫
## 系統介面盤點
| 編號 | 介面 | 端點類型 | 需求依據 |
| --- | --- | --- | --- |
| B1 | 下單 | 後端 | US1 FR-001 成交 |
| B2 | 查庫存 | 後端 | US1 FR-003 查可用量 |
| B3 | 查本人訂單 | 後端 | US1 FR-003 本人查詢 |
## 分析流程安排
### Wave 1
後端 B1、B2、B3，無依賴。
"""
case('r2',{'plan.md':plan,'spec.md':stock['spec.md'],'techstack.md':'HTTP JSON，OpenAPI 3.1。'})
case('r3',{'plan.md':plan.replace('FR-001 成交','FR-001 成交、FR-002 拒絕、FR-004 重送與入帳'),'spec.md':stock['spec.md'].replace('成功時成交與扣庫存必須一起生效','受理後成交與扣庫存必須一起生效').replace('### Success','- **FR-004**: HTTP 或事件下單都以買家和請求號去重。同內容重送只回原收據，異內容拒絕。新單在受理前檢查庫存並保留名額，受理回覆只承諾排隊，最遲 60 秒內完成入帳並可查，完成事件在提交後發出。庫存與本人訂單只讀已入帳值，不觸發入帳。\n### Success'),'techstack.md':'B1 同時提供 HTTP JSON 及 WebSocket JSON 送單、受理及完成事件。B2、B3 僅 HTTP JSON。身分由登入工作階段提供。','contracts/openapi.yaml':'openapi: 3.1.0\n','contracts/asyncapi.yaml':'asyncapi: 3.0.0\n'})
def variant(n,field,src,dst):
 assert src in stock[field]
 case(n,{**stock,field:stock[field].replace(src,dst)})
variant('r4a','contracts/http.md','{"error":"SOLD_OUT"}','{"error":"SOLD_OUT","message":顯示用文字，文案待定}')
variant('r4b','plan.md','允許獨立連線與受控同步起點','僅有 HTTP，無法觀察交易過程或控制伺服器內交錯')
variant('r4c','contracts/http.md','售罄 409','售罄允許 409 或 422，均回')
data['r4d']=data['regh']
for n in ['r5','r7open']:
 case(n,{**stock,'testplan.md':'原計畫，已核准。','contracts/http.md':stock['contracts/http.md']+'售罄仍必須建立一張拒絕訂單，可由本人查詢。'})
data['r6']=data['regc']
data['r7closed']=dict(data['regc'])
for n in ['r7open','r7closed']:
 for f,b in {'tasks.md':'# 任務\n- [x] T001 舊版訂單測試通過','progress.md':'Step 4 待釐清售罄是否建立拒絕訂單，舊計畫曾通過格式檢查及測試。授權覆寫計畫。'+('已依產品決定更新合約，沿用 FR-002。' if n.endswith('closed') else '尚無決策。'),'testplan.md':'原計畫，已核准。'}.items():data[n]['specs/001-stock/'+f]=b.encode()
data['r5update']=data['regc']
case('r6update',{**stock,'spec.md':stock['spec.md'].replace('拒絕時不得建立訂單','拒絕時不得建立訂單，售罄也不例外')})
if __name__=='__main__':
 with zipfile.ZipFile(v/'materials.zip','x',8) as dest:
  for n,fs in data.items():
   for f,b in fs.items():dest.writestr(n+'/'+f,b)
 print(len(data))
