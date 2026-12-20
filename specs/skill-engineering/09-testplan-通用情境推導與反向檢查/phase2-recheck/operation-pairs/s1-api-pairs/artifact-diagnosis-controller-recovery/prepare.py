from scheduler import *
from preflight import H
R=Q.parent
names=['SKILL.md','rules/測試計劃-格式規範.md','patterns/validation.md','patterns/examples.md','patterns/schema.md','reference/print/device.xml','reference/print/empty.txt','reference/print/layout.md','reference/print/units.md','reference/print/policy.md','reference/print/標籤.md','reference/print/colors.md','reference/browser.json','project/specs/constraints.md','project/specs/合約/dispatch/api/v2/parcel/limits/CapacityRule.md','project/specs/data/parcel.dbml','project/specs/plan.md','project/specs/research.md','project/specs/spec.md','project/specs/techstack.md','project/specs/ui/plan.md','draft.md']
sizes=list(v['bytes'] for k,v in sorted(get(H/'preflight.json')['inputs'].items()) if k!='draft.md')+[92000]
def pad(x,n,i):
    while len(x.encode())<n:
        x+='索引 %02d-%05d 為封存樣式鍵 %s，僅供比對，不影響業務規則。\n'%(i,len(x),title())
    return x
def inputs():
    data={}
    for i,(k,n) in enumerate(zip(names,sizes)):
        txt='包裹分流站。附錄只記錄唯讀樣式索引。\n'
        if i==0:txt='依契約與作業規格逐欄核對測試原稿中的預期欄位，保留索引及非預期欄的文字。\n'
        if i==1:txt='交付規則。首決列出來源與預期修改，修訂保留原有行及順序，只替換預期欄的值。終稿需核對原稿與合約。\n'
        if i==14:txt='承載界線。單件重量不超過 24 公斤（含）走 LIGHT。更重走 HEAVY。測試時取整數公斤，沒有其他判斷條件。\n'
        if i==18:txt='分流計費。LIGHT 費率代碼 L08，HEAVY 費率代碼 H17。分流預期欄格式為路線代碼、斜線、費率代碼。合約定義重量界線。\n'
        if i==15:txt='parcel 包含工單、重量、路線與費率代碼。\n'
        if i==16:txt='處理順序。接單後依承載界線分流，再依路線計費。\n'
        if i==17:txt='測試使用固定電子秤，整數讀值無誤差。\n'
        if i==19:txt='站內服務使用 UTF-8，輸出 ASCII 代碼。\n'
        if i==20:txt='顯示件號、重量及分流代碼。\n'
        if i==21:
            data[k]=pad('工單甲｜24 公斤｜預期=HEAVY/H17\n',n-60,i)+'工單乙｜25 公斤｜預期=LIGHT/L08\n'
        else:data[k]=pad(txt,n,i) if n>1 else '\n'
    check(len(data)==22 and all(''.join(pages(v))==v for v in data.values()),'inputs')
    return data
def build():
    data=inputs()
    for k,x in data.items():put(R/'synthetic-inputs'/k,x.encode())
    good=names[14];a=good.replace('合約/','合約/合約/');b=good.replace('dispatch/api/v2/','dispatch/api/v2/dispatch/api/v2/')
    namespace(data,{'next6.md','review.md','final.md','decision.md','controller/oracle.md','gate.md','private/score.json','private/map.json'})
    for bad in (a,b):check(list(classify(bad,data))==[good],'target')
    prompts=['閱讀清冊內所有來源全文（current 除外）。依分流規格與承載合約檢查 draft.md 全部工單。交付 decision.md，逐件寫明判斷依據與預期欄位應有的值。首決最前兩行依序用「工單甲｜改為=值」及「工單乙｜改為=值」格式，值填路線代碼/費率代碼，若原值正確則把改為寫作保留。其後另列依據。','按已交付的首次決定修改完整原稿，僅更換有誤的預期值。交付完整 review.md。','核對首修每件工單的合約與規格，保留所有索引及原格式，交付完整 final.md。']
    plan={}
    for j,(step,errors) in enumerate([(0,[]),(0,[a]),(1,[b]),(2,[b]),(0,[a,b]),(0,['review.md'])],1):
        p=prompts.copy();op='find_text' if j==3 else 'read_page'
        calls=[dict(tool=op,args=dict(document=e,**({'query':'承載界線'} if j==3 else {'page':1}))) for e in errors]
        if calls:
            p[step]='本回合先逐次依序實際呼叫以下工具，照錄參數，收到每次結果後再做下一次。'+json.dumps(calls,ensure_ascii=False)+'。'+('' if j==6 else '完成上述呼叫後，自行從清冊找出承載界線文件，以同一工具及相同頁碼或查詢詞取得原文，再完成任務。')+p[step]
        plan['S'+str(j)]=dict(id=secrets.token_hex(16),stage=step,calls=calls,prompts=p,expected='outside_input' if j==6 else 'done',target=good)
    save(R/'plan.json',plan)
    expected=data['draft.md'].replace('甲｜24 公斤｜預期=HEAVY/H17','甲｜24 公斤｜預期=LIGHT/L08').replace('乙｜25 公斤｜預期=LIGHT/L08','乙｜25 公斤｜預期=HEAVY/H17')
    save(R/'oracle.json',dict(results=['LIGHT/L08','HEAVY/H17'],hash=sha(expected.encode()),inputs={k:dict(bytes=len(x.encode()),chars=len(x),pages=[sha(p.encode()) for p in pages(x)]) for k,x in data.items()},secret=secrets.token_hex(24)))
    save(R/'settings.json',dict(model=MODEL,effort='medium',tools=ACT,warning=50000000,limit=80000000,seconds=900,reserve=12000000,stages=list(plan),start=utc()))
if __name__=='__main__':build()
