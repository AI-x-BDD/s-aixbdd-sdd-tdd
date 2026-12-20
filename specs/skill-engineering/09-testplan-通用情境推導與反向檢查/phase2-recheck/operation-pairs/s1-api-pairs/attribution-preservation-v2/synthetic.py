from summary import *
r=Q/'acceptance'/sys.argv[1]/'pipeline'
make_plan(r,1);claim(r)
try:
    collect(r)
    for s in STAGES:grader(r,s)
    reveal(r);costs(r)
except Exception as e:
    save(r/'STOP.json',dict(utc=utc(),error=type(e).__name__,reason=str(e)[:80]))
    raise
