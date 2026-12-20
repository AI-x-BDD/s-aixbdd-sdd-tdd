from extract_review import *
for n in sys.argv[1:]:
 s=get(n,'gate.md');print(n,len(s))
 for i,l in enumerate(s.splitlines(),1):
  if re.search('落子|行棋|拒絕|待決|釐清|需.*確認|重送|tasks',l):
   print(i,re.sub(r'\]\([^)]*\)',']',l)[:290])
