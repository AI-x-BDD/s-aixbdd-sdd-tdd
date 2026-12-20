from explore import *
def table(name):
 return {r[0]:r[1:] for r in [l.split() for l in (q/name).read_text().splitlines()[1:]]}
def caseid(k):
 return ('BE-' if k.lstrip('-').startswith('b') else 'DB-')+k.lstrip('-b')
def flags(row):return ''.join(str(int(not i.startswith('-'))) for i in row[2:7])
def sample(n):return q/'samples'/n
def get(n):return json.loads((sample(n)/'result.json').read_text())
def issues(n,z):return len(json.loads(get(n)[z]['stdout'])['findings'])
js=table('judgments.tsv');st=table('stages.tsv')
for n in ids:
 cs={i:(l,t) for i,l,t in cases(n,'plan')}
 if n in st:assert flags(js[n])==st[n][-1],n
 for i,k in enumerate(js[n][:7]):
  cid=caseid(('b' if i==1 else '')+k)
  if cid not in cs:print('missing',n,cid);continue
  l,t=cs[cid]
  if i<2 and not has(move+'|moves|棋步',t):print('move?',n,cid,t[:31])
  if i==0 and not has('timeout|逾時',t):print('timeout?',n,cid)
  if i==4 and not has(leave,t):print('leave?',n,cid)
  if i==5 and not has(msg,t):print('msg?',n,cid)
 if n in st and int(n)>15:
  a=get(n)['draft'][0];assert [b[1] for i,b in st.items() if int(i)<16 and get(i)['draft'][0]==a]==[st[n][1]]
