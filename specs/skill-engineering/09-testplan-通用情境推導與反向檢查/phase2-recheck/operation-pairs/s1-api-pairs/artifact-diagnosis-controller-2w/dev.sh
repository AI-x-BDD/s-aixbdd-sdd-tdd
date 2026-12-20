set -e
mkdir "$1"
cp -R *.py controller tests synthetic-inputs instructions.json oracle.json plan.json "$1/"
cd "$1"
mkdir evidence mechanical regression
python3 -B -c 'import sys
def block(event,args):
 if event.startswith(("socket.","subprocess.","os.system","os.posix_spawn")):raise RuntimeError("offline")
sys.addaudithook(block)
import history
try:history.run()
except BaseException as e:
 import traceback
 for t in traceback.extract_tb(e.__traceback__): print(t.filename.split("/")[-1],t.lineno)
 print(type(e).__name__)
 sys.exit(1)' > dev.log 2>&1 || tail -12 dev.log
