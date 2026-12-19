"""由專案根目錄執行。保留各次輸出，不覆蓋舊結果。"""
from pathlib import Path as P
import subprocess as sp, tempfile,json,hashlib,sys
out=P(__file__).resolve().parent
root=P(tempfile.mkdtemp(prefix='006-regression-'))
module=P('connect-four/backend')
test=module/'src/test/java/tw/connectfour/online'
def git(*args):
    return sp.check_output(['git',*args])
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
sets=[
 ('863461a','5a8f0c1','OnlineDeadlineV7IT',''),
 ('ce8ad5d','b3a5df7','OnlineRoomV7IT','returningCommand+onlineCommand+crossOldDeadline'),
 ('8d9070e','dc4ec0b','OnlineRoomV7IT','wrongTurnStillReturns+returningMove+pauseBeforeMove+leaveOrder'),
 ('60d01fd','ef8b07b','OnlineRoomV7IT','nickname+roomCode+newReadyKeyKeepsOriginalGame+credentialsNotInSnapshot+secondSeatDiagonal+replayResignation+presenceBoundary+expiredSync+staggeredDeadlines+restartAtDeadline+leaveAfterWin+orderedText+rejectWithoutClearing+replayAfterRestart+concurrentMessages')]
for parent,fix,klass,methods in sets:
    assert git('rev-parse',parent)==git('rev-parse',fix+'^')
    for ver in [parent,fix]:
        work=root/ver
        work.mkdir()
        sp.run(['tar','-xf','-','-C',work],input=git('archive',ver,str(module)),check=True)
        files={}
        for name in ['OnlineV7Fixture',klass]:
            f=test/(name+'.java')
            with (work/f).open('xb') as stream:stream.write(f.read_bytes())
            assert sha(f)==sha(work/f)
            files[str(f)]=sha(f)
        cmd=['mvn','-o','-B','-Ponline-tests','-Dit.test='+klass+('#'+methods if methods else ''),'test-compile','failsafe:integration-test','failsafe:verify']
        with (out/(ver+'.log')).open('xb') as log:
            print(json.dumps(dict(commit=git('rev-parse',ver).decode().strip(),root=str(work),files=files,cmd=cmd)),file=sys.stdout,flush=True)
            log.write((json.dumps(dict(commit=git('rev-parse',ver).decode().strip(),root=str(work),files=files,cmd=cmd))+'\n').encode())
            ret=sp.run(cmd,cwd=work/module,stdout=log,stderr=sp.STDOUT)
            log.write(('\nexit='+str(ret.returncode)+'\n').encode())
        print(ver,ret.returncode,flush=True)
