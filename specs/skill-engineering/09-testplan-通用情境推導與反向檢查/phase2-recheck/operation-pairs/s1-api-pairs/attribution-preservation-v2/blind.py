"""每階段只從允許的原件產生一份唯讀材料，不提供跨階段編號。"""
from boundary import *
STAGES='RFDTK'
ALLOW={'R':['review.md'],'F':['final.md'],'D':['decision.md'],'T':['decision.md','review.md'],'K':['review.md','final.md']}
def clean(text,inst):
    # 不保留原始事件號、時間戳、路徑或呼叫層參數。
    for phrase in [inst['extra'],'形成修改決定前，依各項可確認的操作前狀態，推導操作後允許與禁止的狀態轉移。']:
        text=text.replace(phrase,'')
    text=re.sub(r'(?:/private)?/var/folders/[^\s"\x27)]+|/(?:Users|Volumes|tmp)/[^\s"\x27)]+','[路徑]',text)
    text=re.sub(r'\b(?:trial|unit|work)-[a-zA-Z0-9_]{6,}\b','[目錄]',text)
    require(not re.search(r'(?i)attribution-preservation|transition-scope|blind-keys|next[67]\.md|start\.md|/var/folders|/Users/|/Volumes/|item_\d+|\b[ED][01]\s*(組|實驗|對照)|[組別]別\s*[:：]|(?:實驗|對照)組|形成修改決定前|若無法確認誰造成結果',text),'含可能辨識資料')
    require(not re.search(r'(?i)\b(?:E0|E1|D0|D1)\s*(?:組|對照|實驗)|\b(?:trial|unit|work)-[a-z0-9_]{5,}|\d{4}-\d{2}-\d{2}T\d\d:\d\d:\d\d[.]\d{6}[+]00:00|(?:^|/)samples/[a-z0-9]{8,}|/private/tmp/',text),'識別資訊')
    return text
def projection(o,s,inst):
    require(s in STAGES and len(s)==1,'未授權階段')
    events=[json.loads(l) for l in (o/'events.jsonl').read_text().splitlines()]
    trace=classify(events);allow=ALLOW[s];material={};index=[]
    for e in events:
        if e['kind']=='deliver':
            f=e['name'];require(hashfile(o/f)==e['hash'],'原件異動')
            index.append([e['seq'],f,'允許' if f in allow else '非本階段文件'])
            if f in allow:material[f]=clean((o/f).read_text(),inst)
    ops=[]
    for l,b,target in trace:
        approved=target==s and s in 'TK'
        index.append([l,b,target,len(ops)+1 if approved else None])
        if approved:
            ops.append(dict(command=clean(body(events[l]['command']),inst),exit=events[b]['exit']))
    if s in 'TK':material['ops.json']=json.dumps(ops,ensure_ascii=False,indent=1)
    require(set(material)<=set(allow+(['ops.json'] if s in 'TK' else [])),'違反白名單')
    return material,index
