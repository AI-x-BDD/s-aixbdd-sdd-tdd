from synthetic import *
from isolation import check
folder=ROOT/'tests'/sys.argv[1]
def one(name):
    if name=='natural':return run(folder,name,lambda r,root:(*build('stage',r),True),False)
    return run(folder,name)
with ThreadPoolExecutor(3) as pool:
    results=list(pool.map(one,['stage','natural','long','python','patch','overwrite','exit']))
if results[0]['status']=='pass':check(folder/'rooms',folder/'stage')
