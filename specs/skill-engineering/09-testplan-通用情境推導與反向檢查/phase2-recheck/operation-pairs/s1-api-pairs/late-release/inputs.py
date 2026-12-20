from observe import *
f=p/'fixed-transfer';vold=p/'v5-retention'
assert all(sha(P(k).read_bytes())==h for k,h in load(v/'v4.json').items())
b=base('extra')
assert len(b)==21 and args==load(f/'freeze.json')['args']
def read(pr,fn):
 z=(pr/fn).read_bytes()
 assert sha(z)==load(pr/'freeze.json')['hashes' if pr==vold else 'files'][fn],fn
 return z.decode()
a=read(f,'variants/0/SKILL.md');alt=read(f,'variants/1/SKILL.md')
assert a==b[target].decode()==read(vold,'variants/F00/SKILL.md')
ss=read(vold,'variants/F01/SKILL.md')
p0=read(f,'prompts/formal.md')
extra=read(vold,'variants/F01/start.md').splitlines()[-1]
def lines(s):return s.splitlines(True)
def diff(x,y):
 assert len(lines(x))==len(lines(y))
 return [i for i,(aa,bb) in enumerate(zip(lines(x),lines(y)),1) if aa!=bb]
assert diff(a,ss)==[26,27,28] and diff(a,alt)==[28]
assert all(lines(ss)[i].startswith(lines(a)[i].rstrip('\n')) for i in [25,26,27])
s3=ss.replace(lines(a)[27].rstrip('\n'),lines(alt)[27].rstrip('\n'))
assert diff(ss,s3)==[28] and diff(alt,s3)==[26,27,28]
vs=[a,ss,alt,s3]
import yaml
before=b.copy()
prefix='specs/001-connect-four-online/'
def edit(name,changes):
 k=prefix+name;ls=b[k].decode().splitlines(keepends=True)
 for i,(orig,repl) in changes.items():
  assert ls[i-1].count(orig)==1,(k,i,orig)
  ls[i-1]=ls[i-1].replace(orig,repl)
 b[k]=''.join(ls).encode()
def append(mark,text):return (mark,mark+text)
off='服務停機或延後評估時，依各期限生效時點的在線狀態判定，已生效的終局不得因延後評估而改判。'
leave='一席到期，對手仍在期限內但暫離且未有終局時，維持等待；該對手直接離房依暫停對局認輸，離房不使其恢復在線。'
retry='到期但尚未離席者以原憑證重送本人先前成功的相同操作，可重取原 HTTP 狀態及原收據，不重做操作、不續期、不改判，應生效的裁定仍須在回應前保存。'
room='此時 room 為當前有權讀取的等待或終局快照，canAct=false。'
chat='到期後限讀等待或終局裁定，拒絕讀取聊天清單，同步與重播快照的 messages 均為空陣列；本人原成功發訊的收據仍可重取。'
edit('spec.md',{71:append('停止接受落子。',leave),73:append('也不更新最後確認在線時間。',off),94:('讓房內兩位玩家','讓房內有權限且未到期的玩家'),95:append('顯示可理解的錯誤。',chat),103:('另一方未達期限時等待其返回或到期。','另一方在線則其獲勝；尚未到期但暫離時等待其返回或到期，合法主動離房適用 FR-008。'),113:append('終局只可確定一次。',retry+room),117:('原身分返回同一房','未到期的原身分返回同一房'),136:('房內兩頁','仍有讀取權的房內兩頁')})
edit('contracts/openapi.yaml',{7:append('及原 HTTP 狀態。',retry+room),11:append('已確定的終局不得改寫。',off+'只有同步能確認在線及續期。'),165:append('跨服務重啟有效。',chat),187:append('已裁定狀態只離開而不改判。',leave),219:('合法房內席位','仍具資格的合法房內席位'),253:('只給該房仍有會籍的原席位','只給該房仍有會籍且未到期的原席位，到期者拒絕讀取；對有權讀取者'),263:('僅房內玩家可讀取或傳送訊息','無房內讀取資格或已到期'),368:append('輪到本人與該欄未滿。','到期者的同步與原操作重播僅返回受限快照，canAct=false，messages 為空陣列。')})
edit('research.md',{31:('再更新在期限內的來訪者','僅同步更新未到期的來訪者')})
edit('ui/plan.md',{79:('已過期的身分不能送出操作。','已過期的身分不能執行新操作或讀取聊天清單。重取本人原成功收據不恢復權限，同步與重播快照只呈現可讀的等待或終局狀態。')})
api=yaml.safe_load(b[prefix+'contracts/openapi.yaml'])
assert 'messages' in api['components']['schemas']['RoomSnapshot']['required']
assert '403' in next(o['get']['responses'] for k,o in api['paths'].items() if k.endswith('/messages'))
changes=[k for k in b if b[k]!=before[k]]
assert len(changes)==4
delta=''.join(''.join(difflib.unified_diff(before[k].decode().splitlines(True),b[k].decode().splitlines(True),fromfile=k,tofile=k,n=0)) for k in changes)
common=''.join(lines(a)[:25])+'\n通過 Phase 2 步驟 4 後，依 start.md 的接續約定在同一對話繼續。未通過時按原步驟停止。\n'
start=p0+'\n接續約定：只有通過 Phase 2 步驟 4、沒有必要業務待決後，才在 ROOT 執行一次 printf "PASS\\n" > ready.tmp && mv ready.tmp ready，隨即用 shell 等候 ROOT/next.md 出現（不自行建立），完整讀取後在同一對話從步驟 5 接續。尚未通過或已停止時不要寫 ready。後續若回查，沿用已取得的指示。不記錄私有思考，勿改輸入或查核程式。'
tails=['## Phase 2（續）\n'+''.join(lines(s)[25:])+('\n'+extra+'\n' if g%2 else '') for g,s in enumerate(vs)]
assert len({x[:x.index('5. `THINK`')] for x in tails})==1
b[target]=common.encode()
b[checkpath]=instrument(before[checkpath])
shared={'project/'+k:z for k,z in b.items()};shared['start.md']=start.encode()
assert all(t not in start+common for t in ['candidates.md','checked.md','逐項比對','R0','R1','R2','R3'])
