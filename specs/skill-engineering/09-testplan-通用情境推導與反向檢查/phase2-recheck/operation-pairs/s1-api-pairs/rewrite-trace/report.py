from cases import *
from ops import ops
from collections import Counter
def write(k,b):
 if not (q/k).exists():put(q/k,b)
 else:assert (q/k).read_bytes()==b
def save(k,ls):write(k,('\n'.join(ls)+'\n').encode())
def link(n,k,i):return '[%s](samples/%s/%s.md#L%s)'%(i,n,k,i)
def ck(r,data):assert all(sha((r/k).read_bytes())==h for k,h in data.items())
z=load('freeze.json');ck(q,z['files']);ck(P('.'),load(v/'v4.json'));old=p/'late-release';ck(old,load(old/'manifest.json')['files'])
ratings=load('blind-lock.json')['ratings']
assert len(ratings)==15
manual=(q/'evidence.tsv').read_text().splitlines()
info={n:(e,a,b,c,d) for n,e,a,b,c,d in (row.split(' ',5) for row in manual)}
d=dict(evidence=sha((q/'evidence.tsv').read_bytes()),observed=stamp(q/'samples'),blind=sha((q/'blind-lock.json').read_bytes()))
if not (q/'scores-lock.json').exists():dump('scores-lock.json',dict(utc=now(),data=d))
assert load('scores-lock.json')['data']==d
key=load('key.json');roots=load('roots.json');assert len(set(roots.values()))==len(key)==15
assert len({tuple(x) for x in key.values()})==15
trace=[];score=[];stats=[];total=0;cached=0;errors=0;opcount=0
for n,(s,g) in sorted(key.items(),key=lambda x:(x[1][1],x[1][0])):
 assert source(n)==s
 o=q/'samples'/n;r=P(roots[n]);cap=load(o/'capture.json');run=load(o/'run.json')
 assert run['code']==0 and not run['errors'] and not run['fail'] and len(run['usage'])==1
 assert cap['seq']==(['decision.md'] if g==1 else [])+['review.md','final.md']
 ck(r,initial[n]);assert stamp(r/'project')==load('preflight.json')['project']
 assert sha(draft(n).encode())==sha((r/'draft.md').read_bytes())
 assert run['start']>=z['utc']
 for _,name,h,size,t in cap['events']:
  assert sha((o/'objects'/h).read_bytes())==h
 for name in cap['seq']:
  assert [x[2] for x in cap['events'] if x[1]==name]==[sha((o/name).read_bytes())]
 for _,f,h,nxt,h2,ts in cap['releases']:
  assert sha((o/f).read_bytes())==h and sha((r/nxt).read_bytes())==h2
  after='review.md' if f=='decision.md' else 'final.md'
  assert next(e[-1] for e in cap['events'] if e[1]==f)<=ts<=next(e[-1] for e in cap['events'] if e[1]==after)
 source1=next(t for t,x in key.items() if x==[s,1])
 if g==2:
  a=load('handoff-'+n+'.json');assert a['source']==source1 and (r/'decision.md').read_bytes()==(q/'samples'/source1/'decision.md').read_bytes()
  assert a['sha']==load('samples/'+source1+'/decision-lock.json')['sha']==sha((r/'decision.md').read_bytes())
  assert a['utc']<=run['start']
  trace.append('|%s|%s|%s|%s|'%(s,source1,n,a['sha']))
 e,first,last,refs,note=info[n];assert len(e)==8
 lines=ops(n);ids={i[5:]:x for i,x,_,_ in lines};errors+=sum(bool(rc) for rc in ids.values());opcount+=len(lines)
 def commands(txt):return '、'.join(k+'('+str(ids[k])+')' for k in txt.split('+'))
 def evidence(k):
  return '、'.join(link(n,k,i) for i in ratings[n][k]['rows'])
 links='–' if refs=='-' else '、'.join(link(source1,'decision',i) for i in refs.split('+'))
 score.append('|A%d|%s|[%s](samples/%s/run.json)|%s|%s|%s|%s|[%s / %s](samples/%s/operations.json)|%s|'%(g,s,n,n,e,links,evidence('review'),evidence('final'),commands(first),commands(last),n,note))
 a=run['usage'][0];total+=a['input_tokens']+a['output_tokens'];cached+=a['cached_input_tokens']
 stats.append('|%s|%.2f|%d|%d|%d|[%s](samples/%s/events.tsv)|'%(n,run['seconds'],a['input_tokens']+a['output_tokens'],len(lines),sum(bool(rc) for rc in ids.values()),len(cap['events']),n))
for g in range(3):
 a=[info[n][0] for n in info if key[n][1]==g];print(g,[(x.count('1'),x.count('0'),x.count('?'),x.count('-')) for x in zip(*a)])
save('scores.md',['# 逐份判讀','E1～8 由左至右。1 有據符合、0 失分、? 不確定不加分、– 不適用。T3、T5 為主要案例起始行，按標題及狀態配對，不依重編後的編號。指令為 item 編號及括號內整體退出碼，斜線前後為首修與終稿相關操作。決定欄連回原文。','','|組|底稿|位置|E1～8|T1|T3|T5|T2／後續命令|說明|','|---'*9+'|']+score+['','## 交付雜湊','原文與接手副本逐位元組相同。','','|來源|A1|A2|SHA-256|','|---'*4+'|']+trace)
save('cost.md',['# 用量與事件','命令只計公開完成事件，非零碼可能包含搜尋、檢查或組合命令。','','|位置|秒|含快取 token|命令|非零|版本事件|','|---'*6+'|']+stats)
a=dict(frozen=len(z['files']),prior=len(load(old/'manifest.json')['files']),v4=len(load(v/'v4.json')),roots=len(roots),unchanged_projects=15,handoffs=len(trace),ops=opcount,nonzero=errors,tokens=total,cached=cached)
write('verified.json',json.dumps(a,indent=1).encode());print(a)
