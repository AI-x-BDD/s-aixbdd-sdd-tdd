"""macOS 獨立觀測。只記錄本次 CLI 後代的程序類別與工作區變動。"""
from settings import *
import ctypes,select
lib=ctypes.CDLL('/usr/lib/libproc.dylib')
def descendants(root):
    todo=[root];seen={root}
    while todo:
        parent=todo.pop();children=(ctypes.c_int*128)()
        n=lib.proc_listchildpids(parent,children,ctypes.sizeof(children))
        expect(n<len(children),'pid_buffer')
        for pid in children[:max(0,n)]:
            if not pid or pid in seen:continue
            todo.append(pid);seen.add(pid)
            name=ctypes.create_string_buffer(128)
            if lib.proc_name(pid,name,len(name))>0:
                yield pid,parent,name.value.decode(errors='replace')
def arm(r):
    # 使短命令的 shell 也有取樣窗口。不寫入任何使用者啟動檔。
    put(r/'.zshenv',b'zmodload zsh/zselect && zselect -t 10 || :\n')
# 類別白名單是額外的事後檢查，不能取代作業系統沙箱。
KNOWN={'codex','sandbox-exec','zsh','git','path_helper','cat','mv','touch','python3.11','Python','sleep'}
def audit_names(rows):
    expect(all(row['process'] in KNOWN for row in rows),'unlisted_process')
class Witness:
    def __init__(self,r):
        self.r=r;self.q=select.kqueue();self.fd=os.open(r,os.O_RDONLY)
        self.q.control([select.kevent(self.fd,filter=select.KQ_FILTER_VNODE,flags=select.KQ_EV_ADD|select.KQ_EV_CLEAR,fflags=select.KQ_NOTE_WRITE|select.KQ_NOTE_RENAME|select.KQ_NOTE_DELETE)],0)
        self.lock=threading.Lock();self.quit=threading.Event();self.rows=[];self.procs=set();self.shells=[];self.fault=None
        self.files=stamp(r);self.events=[]
    def start(self,pid):
        self.pid=pid;self.thread=threading.Thread(target=self.watch,daemon=True);self.thread.start()
    def scan(self):
        with self.lock:
            ns=time.monotonic_ns()
            for pid,parent,name in descendants(self.pid):
                if (pid,name) in self.procs:continue
                self.procs.add((pid,name))
                if name=='zsh' and (parent==self.pid or (parent,'codex') in self.procs):self.shells.append(pid)
                self.rows.append(dict(ns=ns,process=name,pid=pid,parent=parent))
            flags=[e.fflags for e in self.q.control(None,10,0)]
            try:s=stamp(self.r)
            except FileNotFoundError:return
            if flags or self.files!=s:
                delta={k:[self.files.get(k),s.get(k)] for k in self.files.keys()|s.keys() if self.files.get(k)!=s.get(k)}
                self.events.append(dict(ns=ns,flags=flags,delta=delta));self.files=s
    def watch(self):
        try:
            while not self.quit.wait(.006):self.scan()
        except Exception as ex:self.fault=type(ex).__name__
    def measure(self):
        self.scan();expect(not self.fault,'witness_failure')
        with self.lock:
            audit_names(self.rows)
            return len(self.shells),dict(self.files),len(self.events)
    def finish(self,o):
        self.quit.set();self.thread.join()
        try:self.scan()
        finally:
            save(o/'witness.json',dict(processes=self.rows,zsh=self.shells,events=self.events,final=self.files,fault=self.fault))
            self.q.close();os.close(self.fd)
