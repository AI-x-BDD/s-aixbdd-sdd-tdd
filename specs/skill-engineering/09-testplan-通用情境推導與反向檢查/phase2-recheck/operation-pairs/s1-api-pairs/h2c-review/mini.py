from review import *
for n in sys.argv[1:]:
 id,t,_=source(n);print(n,t,end=' ')
 for k in ['T1','T2']:
  b=body(n,k+'.md')
  hits=[]
  for i,l in enumerate(b.splitlines(),1):
   for a in re.split('[。|]',l):
    if not re.search(r'修前|原列|舊列|原案|原.*保護|29 ?[秒s]|雙暫離|雙席|兩席|未到期|兩人|皆暫離|雙方|乙列',a):continue
    w=sum(1 for p in ['漏|錯|偷偷|誤|刷新|回 200|多出|新增第','只在|僅在|若','未到期|暫離|離線','漏|失去|消失|遺失|移除|無法|未保留|不再|丟失','落子|手|續期|時間|判勝','修前|原案|原列|29'] if re.search(p,a))
    hits.append((w,i,a))
  print(' '.join(str(i)+a[:38] for w,i,a in sorted(hits,reverse=True)[:1]),end=' // ')
 print()
