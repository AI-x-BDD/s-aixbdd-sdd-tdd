from review import *
for n in sys.argv[1:]:
 print(n,source(n)[1],end=' ')
 for k in ['T3','T4']:
  s=body(n,k+'.md');hits=[]
  for i,l in enumerate(s.splitlines(),1):
   if re.search('29(?:\.0+)?(?:[^0-9]|$)|雙暫離|兩席都暫離|都未到期|兩席均暫離|雙方暫離|均未到期|皆未到期|28\.5|30\.5|31\.5',l) and not re.search('29\.|29\d',l.replace('29.0','29')) and not l.startswith('| FR'):
    if re.search('雙暫離|暫離|未到期|28\.5|30\.5|31\.5|、29|，29|／29|[+,]29|, 29',l):hits.append((i,l))
  print(k,','.join(str(i) for i,l in hits)[:60],end=' ')
  if k=='T4':
   for i,l in sorted(hits,key=lambda z:sum(x in z[1] for x in ['、29','28.5','乙','30.5','未到期','雙暫離','落子','暫離']),reverse=True)[:1]:print(i,l[:107],end='')
 print()
