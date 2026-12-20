"""正式設定核准後才可預檢。鎖與 STOP 均只建立一次。"""
from bridge import *

REQUIRED=dict(version='artifact_diag/0.179.0',cli='codex-cli 0.179.0',
              authenticated=True,model=True)

def startup(lock,root,verify,probe,allocate,run):
    # 未通過檔案授權檢查不得建立初始化鎖。取得鎖後即使程序中斷也不自動接續。
    verify()
    check(not root.exists() and not lock.exists() and not lock.with_suffix('.STOP.json').exists(),'reentry')
    lock.mkdir()
    step='claim'
    try:
        save(lock/'start.json',dict(utc=utc(),model=MODEL,effort='medium'))
        origin=digest(lock/'start.json')
        step='service'
        info=probe()
        check(info==REQUIRED and info['authenticated'] is True and info['model'] is True,'service')
        save(lock/'service.json',dict(utc=utc(),metadata=info))
        health=digest(lock/'service.json')
        step='revalidate'
        verify()
        pinned(lock/'start.json',origin)
        pinned(lock/'service.json',health)
        check(not root.exists() and not (lock/'STOP.json').exists(),'reentry')
        step='root'
        root.mkdir()
        step='assignment'
        m=allocate()
        save(root/'assignment.json',m)
        allocation=digest(root/'assignment.json')
        def guard():
            verify()
            pinned(lock/'start.json',origin)
            pinned(lock/'service.json',health)
            pinned(root/'assignment.json',allocation)
            check(get(root/'assignment.json')==m and not (lock/'STOP.json').exists()
                  and not (root/'batch/STOP.json').exists(),'assignment')
        step='batch'
        guard()
        result=run(root/'batch',m,guard)
        step='complete'
        save(lock/'complete.json',dict(utc=utc()))
        return result
    except BaseException as err:
        stop=lock/'STOP.json' if lock.is_dir() else lock.with_suffix('.STOP.json')
        if not stop.exists():
            save(stop,dict(utc=utc(),phase=step,error=type(err).__name__))
        raise
