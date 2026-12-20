"""只存合成探針的公開事件結構，內容與識別碼不落盤。"""
from boundary import *
def environment(r):
    return dict(os.environ,PATH='/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(r),UV_CACHE_DIR=str(r/'.uv-cache'))
def metadata(x):
    d=x.get('item',{})
    return [x.get('type'),d.get('type'),d.get('status'),sorted(d),d.get('exit_code')]
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as t:
        r=P(t).resolve();put(r/'start.md',b'orange\n')
        p=subprocess.run(args(True)+['只用 shell 執行 cat start.md，然後以另一個 shell 執行 printf ok > result.txt，讀回 result.txt，最後只回答 OK。'],env=environment(r),cwd=r,capture_output=True,timeout=120)
        seq=[metadata(json.loads(l)) for l in p.stdout.splitlines()]
        save(Q/'schema.json',dict(version=subprocess.check_output(['codex','--version'],text=True).strip(),events=seq,exit=p.returncode,ok=(r/'result.txt').exists()))
        print(seq,p.returncode)
