from evidence import *
from offline import run
from observe import sets
def verify(n):
 r=P(load('roots.json')[n]);s=q/'samples'/n
 a=load(s/'run.json');events=load(s/'capture.json')
 changed=[k for k,h in load('initial.json')[n].items() if not (r/k).exists() or sha((r/k).read_bytes())!=h]
 seq=sets[int(n.startswith('B'))];order=[z[1] for z in events];stamps=[z[4] for z in events]
 ok=seq==order and stamps==sorted(stamps) and all(sha((s/(k+'.md')).read_bytes())==h for _,k,h,_,_ in events)
 if n.startswith('B') and ok:
  _,h,t=load(s/'release.json');ok=h==events[0][2] and stamps[0]<=t<=stamps[1]
 out=dict(code=a['code'],changed=changed,order=order,ok=ok,tokens=sum(z['input_tokens']+z['output_tokens'] for z in a['usage']),seconds=a['seconds'],errors=a['errors'],extra=sorted(set(stamp(r/'project'))-{k[8:] for k in load('initial.json')[n] if k.startswith('project/')}))
 if n.startswith('A') and body(n,'T4.md'):
  d=describe(n)
  if not (s/'delta.json').exists():dump(s/'delta.json',d)
  out.update(counts=[len(rows(z)) for z in [original(n),body(n,'T2.md'),body(n,'T4.md')]],same=body(n,'T2.md')==body(n,'T4.md'))
 return out
def mechanical():
 out={}
 for name,v in load('proof.json').items():
  i,k=name.split('-');s=(q/'materials'/i/(k+'.md')).read_text()
  x=next(y for y in rows(s) if y['line']==v['line'])
  assert 'GAME_PAUSED' in x['預期輸出'] and 'members' in x['觀測通道'] and 'savedGame' in x['觀測通道']
  txt=x['前置條件'].split('僅代換時間。')[1]
  vals=list(map(int,re.findall(r'T0?\+(\d+) 秒',txt)))
  assert [0]+vals==v['other']
  facts=[]
  for a,b,t in [v['main'],[0]+vals]:
   state=lambda z:'expired' if z>=30 else 'away' if z>=5 else 'online'
   facts.append(dict(actor=state(t-b),peer=state(t-a),action='valid-turn',effect='reject-no-refresh',read='members'))
  need=[dict(actor='away',peer=peer,action='valid-turn',effect='reject-no-refresh',read='members') for peer in ['expired','away']]
  results=[run(s,need,facts,True) for _ in range(2)]
  assert results[0]==results[1]
  u=results[0];out[name]=dict(line=v['line'],fields=x,markers=next(y['times'] for y in u['records'] if y['line']==v['line']),raw=u['raw'],facts=facts,normalized=u['normalized'],repeat=[sha(json.dumps(y).encode()) for y in results])
 dump('offline.json',out)
if __name__=='__main__':
 if sys.argv[1]=='offline':mechanical()
 else:
  tag=sys.argv[1];d={f.parent.name:verify(f.parent.name) for f in sorted(q.glob('samples/'+tag+'*/run.json'))}
  for n,x in d.items():print(n,x)
  if len(d)==(10 if tag=='A' else 15):dump(tag+'-checks.json',d)
