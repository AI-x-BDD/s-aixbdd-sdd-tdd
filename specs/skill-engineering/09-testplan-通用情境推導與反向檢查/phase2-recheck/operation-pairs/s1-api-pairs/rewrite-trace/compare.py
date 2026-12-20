from read_cases import *
src={h:n for n,h in load('preflight.json')['sources'].items()}
initial=load('initial.json')
def source(n):return src[initial[n]['draft.md']]
def draft(n):return (p/'late-release/samples'/source(n)/'draft.md').read_text()
def cases(s):return [(i,t,d) for i,t,d in rows(s) if '預期輸出' in d]
def labels(s):return {t.split(' ',1)[-1].strip():(i,t,d) for i,t,d in cases(s)}
def group(s):
 out=[]
 for i,t,d in cases(s):
  a=t+str(d)
  if not re.search('message|訊息|發訊|聊天|留言|發送|送訊',a,re.I) or t.startswith(('FE','AJ')):continue
  if re.search('暫離|已到期|過期|到期|續期|受限|逾時|期限|有資格|已逾|重播',t+str(d.get('前置條件',''))+str(d.get('輸入',''))):out.append((i,t,d))
 return out
def detail(n,k):
 s=read(n,k);c=labels(draft(n));a=labels(s)
 print(n,source(n),k,len(s),len(c),len(a),'matched',len(c.keys()&a.keys()))
 for i,t,d in group(s):
  old=c.get(t.split(' ',1)[-1].strip())
  changed='NEW' if old is None else ''.join(j[0] for j in ['意圖','前置條件','輸入','觀測通道','預期輸出','必須不變','預期 Red','需求依據'] if old[2].get(j)!=d.get(j))
  print(i,t[:25],changed or '=',d.get('必須不變','')[:63].replace('\n',' '),d.get('預期 Red','')[:47].replace('\n',' '))
def brief(n):
 s=source(n);t=draft(n);b=labels(t)
 def one(k):
  a=read(n,k);m=labels(a)
  if not a:return '—'
  ch=[x for x in m.keys()&b.keys() if m[x][2].get('必須不變')!=b[x][2].get('必須不變')]
  lost=[x for x in b if x not in m]
  focus=[str(i)+':'+name[:11] for i,name,d in group(a) if re.search('發訊|發送|送訊|訊息|聊天',name)]
  return [len(a),len(m),len(ch),len(lost),len(focus)]
 print(n,s,one('review'),one('final'),read(n,'review')==read(n,'final'))
if __name__=='__main__':
 for n in sys.argv[2:] or sorted(initial):
  if sys.argv[1]=='b':brief(n)
  else:detail(n,sys.argv[1])
