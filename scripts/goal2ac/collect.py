from pathlib import Path
import json,sys,shutil,hashlib,collections
dest=Path(sys.argv[1])
dest.mkdir()
def save(p):
 target=dest/p
 target.parent.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(p,target)
summary={}
for name in sys.argv[2:]:
 summary[name]={}
 for case in sorted(Path(name).iterdir()):
  if not case.is_dir():continue
  for f in ['fields','host_check','sender','host','receipts','plan','notice','stop','batch/head','batch/events','config.toml']:
   if (case/f).is_file():save(case/f)
  for f in case.glob('*.used'):save(f)
  def rows(f):
   return [json.loads(l) for l in (case/f).read_text().splitlines()] if (case/f).exists() else []
  host=rows('host')
  rx=rows('receipts')
  summary[name][case.name]=dict(result=host[-1] if host else None,received=collections.Counter(r['method'] for r in rx if 'method' in r),sent_permits=sorted(p.name for p in case.glob('*.used')),stop=(case/'stop').read_text().strip() if (case/'stop').exists() else None)
(dest/'summary.json').write_text(json.dumps(summary,indent=2))
