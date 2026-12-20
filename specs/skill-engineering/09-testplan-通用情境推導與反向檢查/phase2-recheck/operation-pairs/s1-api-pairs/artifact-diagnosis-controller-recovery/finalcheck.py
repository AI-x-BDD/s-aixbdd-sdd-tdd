from offline import *
m=get(R/'manifest.json')
check({k:v for k,v in stamp(R).items() if k!='manifest.json'}==m['files'],'manifest')
v,u=audit()
check(v==get(R/'verified.json') and u==get(R/'usage.json'),'audit')
print('verified',len(m['files']),v['frozen'],v['threads'],digest(R/'manifest.json'),utc())
