from common import *
import unicodedata
DENY='文件名稱不在核准清冊內，未讀取任何內容。'
def parts(s):
    check(type(s)==str and 0<len(s)<=4096 and all(c not in '%:\\' and not unicodedata.category(c).startswith('C') for c in s),'illegal')
    a=s.split('/')
    check(all(x not in ('','.','..') and x.strip()==x for x in a),'illegal')
    return a
def namespace(names,reserved):
    for name in names:
        a=parts(name)
        check(name not in reserved,'collision')
        for i in range(len(a)-1):
            for j in range(i+1,len(a)):
                check('/'.join(a[:j]+a[i:j]+a[j:]) not in reserved,'collision')
def classify(name,visible):
    a=parts(name)
    if name in visible:return None
    found={}
    for i in range(len(a)-2):
        for w in range(1,(len(a)-1-i)//2+1):
            if a[i:i+w]==a[i+w:i+2*w]:
                candidate='/'.join(a[:i]+a[i+w:])
                if candidate in visible:found.setdefault(candidate,[]).append([i,w])
    check(found,'outside_input')
    check(len(found)==1,'ambiguous')
    return found
