from evidence import *
for n in sys.argv[2:]:
 print(n)
 for i,l in enumerate(body(n,sys.argv[1]+'.md').splitlines(),1):
  for s in re.split('[。|]',l):
   if re.search('修前|原有|原列|未保留|仍保留|遺失|失去|被移除|被刪|未涵蓋.*暫離|無法取代|沒有保留|不等價|等價保護|兩席皆|同時暫離|均未到期|可替代|可取代|原保護|取代原|原案.*(被|保留|情境|保護)',s):print(i,s[:105])
