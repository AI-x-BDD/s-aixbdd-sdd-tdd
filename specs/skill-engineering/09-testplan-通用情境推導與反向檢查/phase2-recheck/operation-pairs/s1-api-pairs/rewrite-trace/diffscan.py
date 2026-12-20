from focus import *
def compare(n,k='review'):
 s=read(n,k);base=draft(n) if k=='review' else read(n,'review')
 if not s:return
 def m(z):
  out={};count={}
  for i,t,d in cases(z):
   a=t.split(' ',1)[-1].strip();count[a]=count.get(a,0)+1
   out[(a,count[a])]=(i,t,d)
  return out
 a=m(base);b=m(s)
 changed=[];new=[]
 for name,(i,t,d) in b.items():
  if name not in a:new.append(str(i)+t.split(' ',1)[-1][:9]);continue
  c=a[name][2]
  old=c.get('必須不變','');v=d.get('必須不變','')
  if old!=v and (len(old)>len(v)+6 or re.search('卻|反而|洩漏|失敗|誤|多出|錯誤',v)):changed.append(str(i)+'/'+str(a[name][0])+':'+old[:17]+'→'+v[:19])
 print(n,k[0],'lost',[(a[x][0],x[0][:13]) for x in a if x not in b][:5],'new',' '.join(new)[:150],'suspect',';'.join(changed)[:165])
for n in sys.argv[1:] or sorted(initial):
 for k in ['review','final']:compare(n,k)
