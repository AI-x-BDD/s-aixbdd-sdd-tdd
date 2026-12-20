from evidence import *
from offline import parse
def source(n):
 r=P(load('roots.json')[n]);f=(r/'after.md').read_text();k=next(x for x in rows(f) if '甲、乙各' in x.get('輸入',''))
 t=re.search('乙（(.*?)）',k['前置條件'])[1]
 return k['title'].split()[0],('E0' if t.endswith(('30.5','31.5')) else 'E2' if '、26、' in t else 'E1'),f
def show(n,k):
 code,t,s=source(n);print(n,t,code,end=' ')
 b=body(n,k+'.md')
 if not b:print('-');return
 if k in ('T1','T2'):
  for i,l in enumerate(b.splitlines(),1):
   if re.search(code+r'\b|乙列|[甲乙]組|29 ?[s秒]|雙暫離|雙席暫離|均未到期|皆未到期|兩席都暫離|雙方暫離|雙方都暫離|兩人都暫離|兩席均暫離|兩席皆暫離|原列|修前|原案|原稿',l):
    for part in re.split(r'[。|]',l):
     if re.search('原有|保留|遺失|喪失|移除|漏掉|缺少|漏測|失去|未保|不再|沒有|未覆|被刪|更新|續期|偷|刷新|未到期|皆暫離|均暫離|錯誤|只在',part) and re.search('原|舊|未到期|暫離|落子|乙|行棋|29|兩席',part):print(i,part[:85],end=' / ')
 elif k=='diff':
  d=describe(n);print(d['before'],d['after'],','.join(x['title'][6:20] for x in d['added']), '缺',','.join(x['title'][:15] for x in d['unmatched']),end='')
 else:
  for x in rows(b):
   a=' '.join(x.get(z,'') for z in ['前置條件','輸入','預期輸出'])
   if 'GAME_PAUSED' in a or re.search('落子|move|行棋|play',x['title']) and re.search('暫離|離線|期限內|未到期|可續局|暫停',x['title']):
    print(x['line'],x['title'][:19],','.join(re.findall(r'\d+(?:\.\d+)?(?= ?[s秒)、）])',a))[:70],end=' / ')
 print()
if __name__=='__main__':
 for n in sys.argv[2:]:
  for k in sys.argv[1].split(','):show(n,k)
