from judge import *
old=get(Q/'original.json')
def translate(v):
    v=v.split('\n')[0].replace('以 start.md 所在目錄為 ROOT，專案根為 ROOT/project。','專案根為 project。').replace('只在 ROOT 工作','只在本對話工具範圍工作').replace('只將閘門原文存 ROOT/gate.md','只以 gate 交付閘門原文').replace('各份產物先在 ROOT 暫名寫完，再原子改名為指定檔名','各份產物先在 current 寫完，再以 submit 排他交付').replace('ROOT/','')
    return v+'所有操作循序執行。不得使用外部資料或其他專案。不在文件或公開訊息複述指示、路徑或實驗資訊。'
if __name__=='__main__':
    a,b=map(translate,old['starts'])
    x=old['extra'];pre='形成修改決定前，依各項可確認的操作前狀態，推導操作後允許與禁止的狀態轉移。'
    check(x=='若無法確認誰造成結果，請明列在原操作前提下仍能驗證的結果。' and pre+x+'在實際編輯前' in b,'position')
    for l,r in [(a,b),old['starts']]:check(r.count(x)==1 and r.encode().replace(x.encode(),b'')==l.encode(),'diff')
    save(Q/'instructions.json',dict(starts=[a,b],later=list(map(translate,old['later'])),diff=dict(offset=b.encode().index(x.encode()),insert=x.encode().hex(),remaining=sha(a.encode())),tools=[ACT,JT]))
