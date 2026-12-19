"""本次一次性執行紀錄。輸出已存在時拒絕啟動。"""
from pathlib import Path
import hashlib, json, random, shutil, subprocess, tempfile
out=Path(__file__).resolve().parent
n=out.parent
old=n.parent/'09-testplan-通用情境推導與反向檢查/evidence'
skill=Path('.agents/skills/testplan')
v5=n/'baselines/v5/testplan'
v7=n/'implementation/testplan'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def hashes(d):
    return {str(x.relative_to(d)):sha(x) for x in sorted(d.rglob('*')) if x.is_file()}
def save(p,data):
    with p.open('x') as h:json.dump(data,h,indent=2,ensure_ascii=False)
assert not (out/'inputs').exists()
assert hashes(v5)==json.loads((n/'baselines/manifest.json').read_text())['v5']['sha256']
assert hashes(skill)==hashes(v7)==hashes(Path('.claude/skills/testplan'))
stock=old/'stock'
hist=json.loads((old/'hashes.json').read_text())
spec=Path('specs/001-stock')
for i in range(11,21):
    assert {str(spec/k):v for k,v in hashes(stock).items()}=={k:v for k,v in hist[str(i)][1].items() if k.startswith('specs/')}
assert sha(old/'11.md')==hist['11'][2]
assert subprocess.check_output(['codex','--version'],text=True).strip()=='codex-cli 0.179.0'
shutil.copytree(stock,out/'inputs'/spec)
shutil.copyfile(old/'11.md',out/'inputs/existing.md')
cmd=json.loads((n/'s6/launch.json').read_text())['command']
start=(n/'s6/R1A/start.md').read_text()
base=Path(tempfile.mkdtemp(prefix='tp-review-'))
print(base,flush=True)
mapping={};before={}
for i in range(1,6):
    for label,v in zip('AB',random.SystemRandom().sample([5,7],2)):
        mapping[f'R{i}{label}']=v
for key,v in {**mapping,'G1':7,'G2':7,'G3':7}.items():
    dest=base/key
    project=dest/'project'
    target=project/spec
    shutil.copytree(out/'inputs'/spec,target,ignore=shutil.ignore_patterns('plan.md') if key=='G1' else None)
    shutil.copytree(skill if v==7 else v5,project/skill)
    message=start
    if key=='G1':message=start.replace('一般計畫展示後預答「確認」，其餘無預答','本次無預答')
    if key=='G2':
        shutil.copyfile(out/'inputs/existing.md',target/'testplan.md')
        message=start.replace('一般計畫展示後預答「確認」','詢問覆寫時預答「不同意覆寫」')
    if key=='G3':message=start.replace('預答「確認」','預答「暫不確認」')
    (dest/'start.md').write_text(message)
    (out/key).mkdir()
    shutil.copyfile(dest/'start.md',out/key/'start.md')
    before[key]=hashes(dest)
    if key.startswith('R'):assert sha(dest/'start.md')==sha(n/'s6/R1A/start.md')
for i in range(1,6):
    x,y=[before[f'R{i}{label}'] for label in 'AB']
    assert x.keys()==y.keys() and {k for k in x if x[k]!=y[k]}=={str(Path('project')/skill/k) for k in hashes(skill)}
save(base/'versions.json',mapping)
save(out/'before.json',before)
save(out/'launch.json',dict(base=str(base),command=cmd,cli='0.179.0'))
with (out/'pre.sha256').open('x') as h:
    for p in [out/'criteria.md',out/'launch.py',out/'launch.json',out/'before.json',base/'versions.json']:
        print(sha(p),'',p.name,file=h)
    for k,v in hashes(out/'inputs').items(): print(v,'','inputs/'+k,file=h)
ps={}
for k in before:
    ps[k]=subprocess.Popen(cmd[:-2]+[str(base/(k+'.md')),cmd[-1]],cwd=base/k,stdin=subprocess.DEVNULL,stdout=(out/k/'events.jsonl').open('xb'),stderr=(out/k/'stderr.log').open('xb'))
after={};rc={}
for k,p in ps.items():
    rc[k]=p.wait()
    print(k,rc[k],flush=True)
    after[k]=hashes(base/k)
    for src,name in [(base/(k+'.md'),'response.md'),(base/k/'first.md','first.md'),(base/k/'project'/spec/'testplan.md','testplan.md')]:
        if src.exists():shutil.copyfile(src,out/k/name)
save(out/'after.json',after)
save(out/'exit.json',rc)
print('changed inputs',[(k,z) for k in before for z in before[k] if before[k][z]!=after[k].get(z)])
