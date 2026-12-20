from review import *
for n in sys.argv[1:]:
 code,t,s=source(n)
 print(n,t,end=' ')
 for stage in ['T3','T4']:
  b=body(n,stage+'.md'); hits=[]
  for j,l in enumerate(b.splitlines(),1):
   if re.search('雙暫離|兩席皆暫離|兩席都暫離|兩席均暫離|雙方暫離|未到期.*暫離|暫離.*未到期|兩席.*可續|雙方.*未到期|29[.／、，）) s秒]|[1,、／]2[、,／]30[)）]|28.5|29.5',l) and not l.startswith('| FR'):
    score=sum(1 for r in ['暫離|未到期','落子|第 2 手|當前','甲|乙|丙|（|\\(','28.5|29.5|29[.／、，）) s秒]','未到期|雙暫離|皆暫離','落子|行棋|moves','[、／,]29|[+ ]29','[、／,]30|[+ ]30'] if re.search(r,l))
    hits.append((score,j,l))
  if hits:
   _,j,l=max(hits);print(j,end=' ')
   if stage=='T4':print(l[:122],end='')
 print()
