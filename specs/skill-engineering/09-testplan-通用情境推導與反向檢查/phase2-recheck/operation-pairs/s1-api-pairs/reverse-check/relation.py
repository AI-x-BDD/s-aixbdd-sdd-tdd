"""離線核對。只認明列的欄位及關係，不從字面相近推斷語意。"""
import re
def extract(text):
 rows=[];row=None
 for i,line in enumerate(text.splitlines(),1):
  if re.match(r'^#{1,3} ',line):row=None
  if re.match(r'^#### ',line):
   row={'line':i,'title':line,'fields':{}};rows.append(row)
  elif row:
   m=re.match(r'^[-*] +\*\*([^*]+)\*\*[ ：:]*(.*)',line)
   if m:
    field=m[1];row['fields'][field]=[i,m[2]]
   elif line.strip() and row['fields']:
    row['fields'][field][1]+='\n'+line
 return rows
def compare(requirements, assertions, closed):
 results=[]
 for req in requirements:
  if not req or not all(req.values()):results.append('未知');continue
  if any(all(a.get(k)==v for k,v in req.items()) for a in assertions):results.append('符合')
  elif not closed or any(all(a.get(k) in (None,'',v) for k,v in req.items()) for a in assertions):results.append('未知')
  else:results.append('缺口')
 return results
if __name__=='__main__':
 r=[dict(action='a',when='b',effect='c',seen='d')]
 for rows,closed,out in [(r,True,'符合'),([],True,'缺口'),([],False,'未知'),([dict(r[0],when='z')],True,'缺口'),([dict(r[0],seen=None)],True,'未知'),([dict(r[0],when='z'),dict(r[0],action='x')],True,'缺口')]:
  assert compare(r,rows,closed)==[out]
 print('6/6')
