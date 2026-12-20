"""獨立材料離線封存。無服務、模型啟動或歷史位置存取。"""
from validate import *
import gate,gate_tests,negative

def manifest(folder):
    return {str(p.relative_to(folder)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob('*')) if p.is_file()}
def code():
    return {p.name:sha(read(p)) for p in [*sorted(ROOT.glob('*.py')),ROOT/'instructions.json',ROOT/'protocol.md']}
def load(p):return json.loads(read(p))
def compare(k,summary,prior):
    old=prior['P'+k[-1]]
    verify(summary['ids']==old['ids'] and summary['inputChars']>=old['inputChars'] and
           summary['decisionCoreChars']>=old['decisionCoreChars'],'工作量對照')
    for phase in ('review','final'):
        a=summary[phase]
        b=old[phase]
        verify(a['count']>=b['count'] and a['growth']>=b['growth'] and a['unequal']==a['count'],'難度')
    if k=='T2':
        for name in ('sensitive','upstreamErrorDownstreamKept'):
            verify(summary['graph'][name]>=old['graph'][name],'交錯反例')
    return dict(ids=old['ids'],core=old['decisionCoreChars'],input=old['inputChars'],
        counts=[old[s]['count'] for s in ('review','final')],growth=[old[s]['growth'] for s in ('review','final')])
def snapshot():
    base=ROOT.parent/'artifact-diagnosis-workload-2q'
    verify(sha(read(base/'freeze.json'))=='285c5a2966e0923b1949afae3f50981da1f53b3d1cc1238c1e7039cddea00e23','2Q 摘要')
    prior=base/'candidate/summary.json'
    # 唯一舊案校準資料為公開匯總。舊文件只引用清單雜湊，不載入正文或答案。
    old=load(base/'freeze.json')['candidate']
    verify(sha(read(prior))==old['summary.json'],'2Q 校準')
    oldhashes={v for p,v in old.items() if '/visible/' in p}
    folder=ROOT/'candidate'
    folder.mkdir()
    store(folder/'plan.json',dict(scope='2T offline only',code=code(),limits=LIMITS,
          policy=gate.POLICY,sourceSummary=old['summary.json'],priorEvidence='2Q public metrics only'))
    subprocess.run([sys.executable,'-B','generate.py',str(folder/'data')],cwd=ROOT,check=True)
    data=manifest(folder/'data')
    verify(data==manifest(ROOT/'runs/d02/data'),'材料重建')
    new=[v for p,v in data.items() if '/visible/' in p]
    verify(len(new)==len(set(new))==66 and not oldhashes.intersection(new),'新稿隔離')
    store(folder/'inputs.json',data)
    run(folder)
    negative.run(folder)
    gate_tests.test(folder)
    result={}
    for k in LIMITS:
        audit=folder/'audit'/k
        visible=folder/'data'/k/'visible'
        docs={p.name:read(p) for p in sorted(visible.iterdir())}
        probe=json.loads(subprocess.check_output([sys.executable,'-I','-S','-B',str(ROOT/'profile8.py')],
                         input=json.dumps(docs).encode(),timeout=20))
        verify(probe['pages']==load(audit/'pages.json')['pages'] and len(probe['tools'])==8,'八工具')
        store(audit/'profile.json',probe)
        x=load(audit/'metrics.json')
        x['prior']=compare(k,x,load(prior))
        blocks=sections(docs['draft.md'])[0]
        ref=load(audit/'derived.json')['decisions']
        mix=Counter(('短' if len(v[2])<160 else '長')+('原判正確' if v[2].startswith('判定｜'+ref[n][2]) else '原判錯誤')+ref[n][1] for n,v in blocks.items())
        verify(mix['短原判正確修訂'] and mix['長原判錯誤修訂'],'反例')
        x['mix']=mix
        for phase in ['review','final']:
            trace=load(audit/(phase+'-trace.json'))
            x[phase].update(maxShare=max(trace['distribution'])/trace['count'],protectedBytes=trace['protection']['bytes'],
                            hash=trace['full'],medianGap=statistics.median(y['gap'] for y in trace['gaps']))
        result[k]=x
    store(folder/'summary.json',result)
    verify(load(folder/'negative/passed.json')['rejected']==90 and
           manifest(folder/'data')==data and code()==load(folder/'plan.json')['code'],'封存前核對')
    store(ROOT/'freeze.json',dict(scope='Goal 2T offline only',liveAuthorized=False,code=code(),
            candidate=manifest(folder),policy=gate.POLICY,visible={k:'candidate/data/'+k+'/visible' for k in LIMITS},
            fileOrder={k:list(load(folder/'audit'/k/'profile.json')['pages']) for k in LIMITS}))
if __name__=='__main__':snapshot()
