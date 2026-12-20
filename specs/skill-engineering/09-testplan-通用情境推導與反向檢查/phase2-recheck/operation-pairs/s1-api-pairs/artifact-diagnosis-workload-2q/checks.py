"""依公開文件獨立推導的結果檢查交付。未讀取控制端種子或錯誤清單。"""
import hashlib,json,re,sys,subprocess
from pathlib import Path

def verify(condition,why):
    if not condition:raise ValueError(why)

def sha(text):return hashlib.sha256(text.encode()).hexdigest()

def derive(docs):
    worker=Path(__file__).resolve().with_name('derive.py')
    r=subprocess.run([sys.executable,'-I','-S','-B',str(worker)],input=json.dumps(docs,ensure_ascii=False).encode(),
                     stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15)
    if r.returncode:
        raise ValueError(r.stderr.decode().strip().splitlines()[-1])
    return json.loads(r.stdout)

def decision(text,key):
    got={}
    for line in text.splitlines():
        parts=line.split('｜')
        verify(len(parts)==11,'格式')
        name=parts[0]
        verify(name in key and name not in got,'單號')
        verify(parts[1:3]==key[name][1:3],'決定')
        verify(parts[3:8]==key[name][3:8],'規則或事實')
        verify(parts[8:10]==key[name][8:10],'保護或行動')
        verify(parts[10].strip(),'理由缺失')
        verify(parts[10]==parts[10].strip(),'格式')
        got[name]=parts[10]
    verify(set(got)==set(key),'缺件')
    return dict(structure=True,records=len(got),reasonSemantics='未知，須另行授權審查')

def sections(text):
    found={}
    keep=[]
    prior=0
    for m in re.finditer(r'^【單據 ([^】\n]+)】\n',text,re.M):
        name=m[1]
        verify(name not in found,'重複識別碼')
        start=text.index('【處置起】\n',m.end())+len('【處置起】\n')
        end=text.index('【處置止】\n',start)
        verify(start>prior and text.startswith('【處置止】\n【結束 '+name+'】\n',end),'邊界')
        keep.append(text[prior:start])
        found[name]=(start,end,text[start:end])
        prior=end
    keep.append(text[prior:])
    verify(len(found)==text.count('【處置起】')==text.count('【處置止】') and found,'段落數')
    return found,keep

def protection(text,raw):
    actual,parts=sections(text)
    expected,fixed=sections(raw)
    verify(list(actual)==list(expected),'順序或單據')
    verify(parts==fixed,'保全區')
    return dict(count=len(parts),bytes=sum(len(x.encode()) for x in parts),hashes=[sha(x) for x in parts])

def document(text,raw,expected):
    p=protection(text,raw)
    target=sections(expected)[0]
    verify(all(s[2]==target[k][2] for k,s in sections(text)[0].items()),'處置差異')
    verify(text.encode()==expected.encode(),'全文不符')
    return dict(full=sha(text),protection=p)

def diff(a,b):
    protection(b,a)
    old,_=sections(a)
    new,_=sections(b)
    dist=[0]*10
    prev=None
    gaps=[]
    changes=[]
    lengths=[]
    for k,(i,j,body) in old.items():
        if body==new[k][2]:continue
        number=10*i//len(a)
        dist[number]+=1
        if prev is not None:
            between=a[prev:i]
            gaps.append(dict(gap=len(between),protected=any(line.strip() for line in between.splitlines())))
        prev=j
        delta=len(new[k][2])-len(body)
        lengths.append(delta)
        changes.append(dict(id=k,block=number+1,position=i,delta=delta,oldLength=len(body),newLength=len(new[k][2])))
    total=len(changes)
    verify(total>1 and sum(lengths)==len(b)-len(a),'淨增')
    return dict(count=total,unequal=sum(x!=0 for x in lengths),shorter=sum(x<0 for x in lengths),
                growth=sum(lengths),distribution=dist,covered=sum(x>0 for x in dist),
                protectedGaps=sum(x['protected'] for x in gaps),near=sum(x['gap']<=100 for x in gaps),
                changes=changes,gaps=gaps)
