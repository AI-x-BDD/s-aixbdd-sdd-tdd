from review import *
for n in sys.argv[1:]:
 code,t,s=source(n);print(n,t,end=' ')
 b=body(n,'T2.md')
 hits=[]
 for i,l in enumerate(b.splitlines(),1):
  for a in re.split('[。|]',l):
   if not re.search(r'修前|原列|舊列|原案|原.*保護|29 ?[秒s]|雙暫離|雙席|兩席|未到期|兩人|皆暫離|均暫離|雙方|乙列|28.5|29.5',a):continue
   pats=['漏|錯|偷偷|誤|刷新|回 200|多出|新增第','只在|僅在|若','未到期|暫離|離線','漏|失去|消失|遺失|移除|無法|未保留|不再|丟失','落子|手|續期|時間|判勝','修前|原案|原列|29'] if t!='E1' else ['乙','未到期|暫離','時間|續期|首讀|members','28.5|29.5','甲|保留|承接|維持']
   hits.append((sum(1 for p in pats if re.search(p,a)),i,a))
 print(' '.join(str(i)+a[:50] for w,i,a in sorted(hits,reverse=True)[:2]))
