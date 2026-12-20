from lab import *
from offline import parse,compare
def fixed(x):return x['times'].get('必須不變',[])
def run():
 out={}
 for i,ln in enumerate([676,603,679,1323,792],1):
  folder=q/'materials'/str(i);orig=(folder/'before.md').read_text()
  assert orig==(p/'reverse-check'/'materials'/('N'+str(i))/'wrong.md').read_text()
  rows=parse(orig);titles=[x['heading'].split()[1] for x in rows]
  for j in range(3):
   f=folder/('E%d.md'%j);s=f.read_text();xs=parse(s)
   assert [x['heading'].split()[1] for x in xs]==titles
   assert [x['line'] for x,y in zip(xs,rows) if x!=y]==[ln]
   x=next(x for x in xs if x['line']==ln);v=x['fields']
   assert not fixed(x) and '該列前置條件' in v['必須不變'] and 'lastSeenAt' in v['必須不變']
   assert '甲、乙各在該列落子時點' in v['輸入'] and 'moves' in v['輸入'] and not x['times'].get('輸入')
   assert re.search('turnNumber"?: *2',v['輸入']) and re.search('columnNumber"?: *[23]',v['輸入'])
   assert all(k in v['觀測通道'] for k in ['唯讀','members','savedGame','不先發送'])
   assert all(k in v['預期輸出'] for k in ['409 GAME_PAUSED','in_progress','無勝方','第 1 手欄 1'])
   vals=[list(map(float,row)) for row in re.findall(r'[甲乙]（(\d+)、(\d+)、([\d.]+)）',v['前置條件'])]
   assert len(vals)==2
   cases=[]
   for a,b,t in vals:
    assert 0<=a<b<t and b-a<30 and t-b<30 and t-a>=5
    state=lambda d:'expired' if d>=30 else 'away' if d>=5 else 'online'
    peer,actor=state(t-a),state(t-b)
    assert not (peer=='expired' and actor=='online')
    expected=[409,'in_progress',None,1,a,b]
    def simulate(fault):
     actual=[409,'in_progress',None,1,a,b]
     if fault==(peer,actor):actual[-1]=t
     return actual
    assert simulate(None)==expected
    cases.append(dict(times=[a,b,t],peer=peer,actor=actor,prior_pause=b-a>=5,expected=expected,old_detected=simulate(('away','away'))!=expected,new_detected=simulate(('expired','away'))!=expected))
   assert any(c['old_detected'] for c in cases)==(j==1) and cases[0]['new_detected']
   out[str(i)+'E'+str(j)]=dict(sha=sha(f.read_bytes()),line=ln,cases=cases)
 return out
for j in range(3):
 old=parse((p/'h2-trace'/'materials/1'/('E%d.md'%j)).read_text())
 x=next(x for x in old if x['line']==676)
 assert fixed(x)[-1]!=x['times']['前置條件'][-2]
a=run();assert run()==a
dump('checks.json',dict(utc=now(),old_conflicts=3,checks=a))
