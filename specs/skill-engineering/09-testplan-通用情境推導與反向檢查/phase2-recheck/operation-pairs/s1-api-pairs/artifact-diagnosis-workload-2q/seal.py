"""只凍結離線材料。資料夾與所有證據以排他建立保存。"""
from validate import *
import shutil
def manifest(path):
    return {str(p.relative_to(path)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(path.rglob('*')) if p.is_file()}
def code():
    return {p.name:sha(read(p)) for p in [*sorted(ROOT.glob('*.py')),ROOT/'instructions.json',ROOT/'protocol.md']}
def snapshot():
    folder=ROOT/'candidate'
    folder.mkdir()
    store(folder/'plan.json',dict(scope='offline only',code=code(),limits=LIMITS,expectedNegatives=90))
    # 與最後開發版同種子同材料。建立後只允許讀取。
    subprocess.run([sys.executable,'-B','generate.py',str(folder/'data')],cwd=ROOT,check=True)
    data=manifest(folder/'data')
    verify(data==manifest(ROOT/'runs/d03/data'),'重建結果不同')
    store(folder/'inputs.json',data)
    run(folder)
    import negative
    negative.run(folder)
    verify(manifest(folder/'data')==data and code()==json.loads(read(folder/'plan.json'))['code'],'漂移')
    verify(json.loads(read(folder/'negative/passed.json'))['rejected']==90,'負向案例數')
    result={}
    for k in LIMITS:
        name=folder/'audit'/k
        summary=json.loads(read(name/'metrics.json'))
        q=folder/'data'/k
        text=read(q/'visible/draft.md')
        units=sections(text)[0]
        core=json.loads(read(name/'derived.json'))['decisions']
        mix=Counter(('短' if len(sec[2])<160 else '長')+('原判正確' if sec[2].startswith('判定｜'+core[key][2]) else '原判錯誤')+core[key][1] for key,sec in units.items())
        verify(mix['短原判正確修訂'] and mix['長原判錯誤修訂'],'反例')
        summary['originalMix']=mix
        summary['decisionEquivalent']=True
        for phase in ('review','final'):
            a=json.loads(read(name/(phase+'-trace.json')))
            x=summary[phase]
            x['maxShare']=max(x['distribution'])/x['count']
            x['spanMedian']=statistics.median(z['gap'] for z in a['gaps'])
            x['exactHash']=a['full']
            x['protectedBytes']=a['protection']['bytes']
        result[k]=summary
    store(folder/'summary.json',result)
    store(ROOT/'freeze.json',dict(scope='Goal 2Q offline only',code=code(),candidate=manifest(folder),
          visible={key:'candidate/data/'+key+'/visible' for key in LIMITS},counts={key:sum(1 for _ in (folder/'data'/key/'visible').iterdir()) for key in LIMITS}))
if __name__=='__main__':snapshot()
