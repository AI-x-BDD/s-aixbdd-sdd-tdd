"""外層僅在盲推導結果封存後，才核對控制端預期檔。"""
from checks import *
from collections import Counter
import os,statistics

ROOT=Path(__file__).resolve().parent
LIMITS={
 'T1':(48,(30,40),(12,18),(4000,8000),(800,2000),80),
 'T2':(64,(36,48),(16,24),(6000,12000),(1200,3000),85),
 'T3':(72,(45,60),(20,30),(8000,16000),(1000,4000),90)}
def read(p):return p.read_bytes().decode()
def store(path,x):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open('xb') as f:f.write(x.encode() if type(x) is str else json.dumps(x,ensure_ascii=False,indent=1).encode())
    path.chmod(0o400)
def controller(docs,which):
    folder=ROOT.parent/which/'controller'
    # 在兩個互相隔離的程序呼叫已驗收的原分頁函式。
    snippet="""import sys,json,hashlib
sys.path.insert(0,sys.argv[1])
from access import pages, __file__ as module
data=json.load(sys.stdin)
def h(b):return hashlib.sha256(b).hexdigest()
result={}
for file,text in data.items():
    p=pages(text)
    if ''.join(p)!=text:raise ValueError('未完整還原')
    result[file]=[h(y.encode()) for y in p]
print(json.dumps(dict(controller=h(open(module,'rb').read()),pages=result)))"""
    result=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B','-c',snippet,str(folder)],
          input=json.dumps(docs).encode(),timeout=15))
    verify(result['controller']==json.loads(read(folder.parent/'manifest.json'))['files']['controller/access.py'],'分頁器來源')
    return result
def measure(docs):
    q=controller(docs,'artifact-diagnosis-batch-2m')
    return dict(controllers=[q['controller']],pages=q['pages'])
def check_size(k,docs):
    verify(len(docs)==22,'文件數')
    z=measure(docs)
    numbers=[len(x) for x in z['pages'].values()]
    verify(numbers==[2]*12+[1]*9+[7] and sum(numbers)==40,'頁數')
    return z
def facts(raw):
    matches=re.findall(r'【單據 (\w+)】\n事實｜([^\n]+)',raw)
    return {name:dict(x.split('=') for x in line.split('｜')) for name,line in matches}

def check_graph(k,raw,key,docs):
    f=facts(raw)
    ids=list(f)
    nodes=sections(raw)[0]
    pre=sections(key['review'])[0]
    post=sections(key['final'])[0]
    restores=[n for n in ids if nodes[n][2]!=pre[n][2] and nodes[n][2]==post[n][2]]
    kept=[n for n in ids if pre[n][2]==post[n][2]]
    modified=[n for n in ids if pre[n][2]!=post[n][2] and n not in restores]
    result=dict(restored=len(restores),kept=len(kept),changed=len(modified))
    verify(kept and modified,'無發布差異')
    if k=='T3':verify(restores,'未涵蓋回復')
    if k=='T2':
        edges=[(v['前案'],n) for n,v in f.items() if v['前案']!='無']
        forward=sum(ids.index(a)<ids.index(b) for a,b in edges)
        verify(len(edges)==48 and 0<forward<48,'鏈長')
        preserved=[(a,b) for a,b in edges if nodes[a][2]!=pre[a][2] and nodes[b][2]==pre[b][2]]
        def lookup(num,field):
            txt=next(text for path,text in docs.items() if path.startswith(num+'-'))
            return next(s.split('｜')[1] for s in txt.splitlines() if s.startswith(field+'｜'))
        high=lookup('02','達標')
        deduction=int(lookup('08','前案扣減'))
        sensitive=[]
        for a,b in edges:
            d=key['decisions'][b]
            value,bound=int(d[5]),int(d[6])
            flipped=bound+(deduction if key['decisions'][a][2]==high else -deduction)
            if (value>=bound)!=(value>=flipped):sensitive.append((a,b))
        actual=sum(not nodes[a][2].startswith('判定｜'+key['decisions'][a][2]) for a,b in preserved)
        verify(preserved and sensitive and actual,'缺相依反例')
        result['wrongVerdictCorrectChild']=actual
        result.update(chains=16,edges=48,forward=forward,reverse=48-forward,upstreamErrorDownstreamKept=len(preserved),
                      sensitive=len(sensitive),minSeparation=min(abs(nodes[a][0]-nodes[b][0]) for a,b in edges))
    return result

def check_dist(k,x,intent):
    threshold=LIMITS[k]
    phase=1 if intent=='review' else 2
    n=x['count']
    lo,hi=threshold[phase]
    verify(lo<=n<=hi,'修改數')
    lo,hi=threshold[phase+2]
    verify(lo<=x['growth']<=hi,'增長')
    verify(100*x['unequal']>=threshold[-1]*n,'不等長')
    verify(x['covered']>=(9 if phase==1 else 7) and max(x['distribution'])*5<=n,'分布')
    verify(x['protectedGaps']*10>=7*(n-1) and x['near']>=1,'保護間隔')

def run(folder):
    out=folder/'audit'
    out.mkdir()
    for k in LIMITS:
        p=folder/'data'/k
        docs={f.name:read(f) for f in sorted((p/'visible').iterdir())}
        page=check_size(k,docs)
        store(out/k/'pages.json',page)
        answer=derive(docs)
        store(out/k/'derived.json',answer)
        control=p/'control'
        verify(json.loads(read(control/'decisions.json'))==answer['decisions'],'首決鍵')
        verify(len(answer['decisions'])==LIMITS[k][0],'個數')
        raw=docs['draft.md']
        report={'inputChars':sum(map(len,docs.values())),'rawLength':len(raw),'ids':len(answer['decisions'])}
        report['graph']=check_graph(k,raw,answer,docs)
        report['decisionCoreChars']=sum(len('｜'.join(v))+2 for v in answer['decisions'].values())
        report['draftPages']=len(page['pages']['draft.md'])
        outpages=measure({s:answer[s] for s in ('review','final')})
        for s,base in [('review',raw),('final',answer['review'])]:
            text=read(control/(s+'.md'))
            result=document(text,raw,answer[s])
            delta=diff(base,text)
            store(out/k/(s+'-trace.json'),dict(**result,**delta))
            check_dist(k,delta,s)
            report[s]={a:b for a,b in delta.items() if a not in ('changes','gaps')}
            report[s].update(pages=len(outpages['pages'][s]),length=len(text))
        store(out/k/'metrics.json',report)
        print(k,report,flush=True)
if __name__=='__main__':run(Path(sys.argv[1]))
