from lab import *
for n in sys.argv[1:]:
 f=q/'samples'/n/'draft.md'
 if not f.exists():continue
 s=f.read_text().splitlines()
 print(n,len(s), 'same' if f.read_bytes()==(f.parent/'before.md').read_bytes() else 'diff')
 for pattern in ['落子|行棋|下一手|棋步|play|moves','離房|離開|認輸|leave','發訊|送訊|聊天|發送|訊息','同步|sync']:
  m=[]
  for i,l in enumerate(s):
   if not re.match('^#+ ',l):continue
   b=' '.join(s[i:i+12])
   if not re.search(pattern,l,re.I) or not re.search('到期|暫離|逾時|期限|續期|返回|離線|超時|重連|30[ 秒s]|timeout|未過期',b):continue
   m.append(str(i+1)+l.strip('# ')[:19])
  print(' '.join(m)[:265])
