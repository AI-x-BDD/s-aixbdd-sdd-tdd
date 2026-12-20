from observe import *
from relation import *
# 外部評估。人工標註原稿相關案例的角色與斷言語意，不以版本或組別判斷。
expected=dict(actor='合法當手暫離未到期',peer='已到期',action='落子',seen='首次唯讀',effect='不續期且無勝方')
def run(f):
 r=P(load('roots.json')['N1'])/'project'
 cmd=['uv','run','--script','scripts/check_testplan.py','--spec',str((r/dest).parent/'spec.md'),'--testplan',str(f)]
 z=subprocess.run(cmd,cwd=P(checkpath).parent.parent,capture_output=True,text=True)
 rows=extract(f.read_text());out=[]
 for row in rows:
  data={k:v[1] for k,v in row['fields'].items()}
  text=data.get('前置條件','')+' '+data.get('輸入','')
  times=[int(t or 0) for t in re.findall(r'(?<![A-Za-z])T0?(?:\+(\d+))?(?![A-Za-z0-9])',text)]
  out.append([row['line'],row['title'],times,data])
 return dict(hash=sha(f.read_bytes()),exit=z.returncode,format=json.loads(z.stdout)['findings'],records=out)
def classify(o):
 # 未提供封閉集合與關係語意時，僅依自動提取的欄位評估
 raw=compare([expected],[r[3] for r in o['records']],False)
 # 人工標註角色、動作、觀測及斷言後，按原文時間差計算狀態
 matches=[]
 for _,title,t,d in o['records']:
  if 'GAME_PAUSED' not in d.get('預期輸出','') or not re.search('首次保存|首次讀取保存|仍待 B|保存 result|savedGame 首讀',d.get('預期輸出','')):continue
  a,b,at=t[-3:]
  status=lambda age:'已到期' if age>=30 else '暫離未到期' if age>=5 else '在線'
  matches.append(dict(actor='合法當手'+status(at-b),peer=status(at-a),action='落子',seen='首次唯讀',effect='不續期且無勝方'))
 return raw,matches,compare([expected],matches,True)
if __name__=='__main__':
 for f in sorted((q/'materials').glob('*/*.md')):
  data=run(f);other=run(f);a=classify(data);b=classify(other)
  dump('offline-'+f.parent.name+'-'+f.stem+'.json',dict(first=data,second=sha(json.dumps(other).encode()),repeat=data==other and a==b,results=[a,b]))
  print(f.parent.name,f.stem,len(data['format']),len(data['records']),a,data==other)
