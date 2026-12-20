from pre import *
def meter(r,t):
    rows=logrows(r/'usage.jsonl')
    events=logrows(r/'public.jsonl')
    last=rows[-1];u=last['usage']['total']
    check(last['turn']==t and last['thread']==get(r/'thread.json')['thread'] and last['mono']>max(x['mono'] for x in events if x['method']=='item/completed'),'late_usage')
    check(u['inputTokens']>=u['cachedInputTokens']>=0 and u['outputTokens']>0 and u['totalTokens']==u['inputTokens']+u['outputTokens'],'usage')
    return u
def synthetic(root):
    root.mkdir()
    spec='列印站。每個工單有唯一號、所有者、頁數、狀態、不可改的原始標題。暫停時背景可由排隊改為暫停。訪客查詢回 403 空內容，不能寫入，不停止背景。前後可唯讀列印站快照，不可識別寫入者。'
    draft='案例 A。排隊中訪客查詢，前後讀快照，斷言 403 空內容、狀態維持排隊、標題不變。\n'
    d={}
    for k,v in get(Q/'preflight.json')['inputs'].items():
        s=draft if k=='draft.md' else spec+'\n'
        if v['bytes']==1:s='\n'
        while len(s.encode())<v['bytes']:
            n=len(s);s+=('測項 %d。工單 %d 由會員甲持有，標題「印件%d」，頁數 2，前後比對每個欄位及回應。\n'%(n,n,n) if k=='draft.md' else '樣本 %d 的設定值為 %s。所有設定唯讀，測試不必逐筆重列。\n'%(n,title()))
        d[k]=s;put(root/'inputs'/k,s.encode())
    return d
def render(p,i,ticket,echo,available):
    return p+'\n只使用本對話工具。必要業務待決時用 gate 交付並停止。current 是當前暫稿，初值為'+['「待填」','draft.md','review.md'][i]+'，版本從 0 開始。read_page 逐頁原文，find_text 字面搜尋，replace_once 按唯一原文替換，成功版本加一。工具逐一呼叫並等待結果。以 submit 一次提交當前完整版本，ticket='+ticket+'，echo 填'+('記憶碼 '+echo if i==0 else '第一回合記憶碼')+'。遺失回執只查 receipt。收到回執後只回 OK。文件及頁數如下。\n'+catalog(available)+('\n用 read_page 逐頁讀取 draft.md、SKILL.md、全部規則及原始規劃輸入（project/specs/ 下各檔）。' if i==0 else '')
def perform(o,d,prompts,guard=lambda:None,strict=False):
    o.mkdir();end=time.monotonic()+900
    save(o/'start.json',dict(utc=utc(),limit=900))
    with Client(o/'rpc',ACT) as c:
        echo=title();v=Workspace(o/'vault',c.thread,d,echo)
        for i,p in enumerate(prompts):
            guard();ticket=v.release()
            msg=render(p,i,ticket,echo,v.docs_now())
            if time.monotonic()>=end and i:
                save(o/'timeout.json',dict(utc=utc(),stage=i,closed=True));break
            check(time.monotonic()<end,'timeout')
            record(o/'messages.jsonl',dict(index=i,hash=sha(msg.encode()),tools=sha(enc(ACT))))
            try:t=c.turn(msg,v.call,end-time.monotonic())
            except ValueError as e:
                if str(e)!='timeout':raise
                save(o/'timeout.json',dict(utc=utc(),stage=i))
                raise ValueError('timeout_unconfirmed_usage')

            u=meter(c.out,t)
            if v.state!='sealed':break
            v.valid()
            if i==0 and strict:
                got={(a['args']['document'],a['args']['page']) for a in logrows(v.path/'timeline.jsonl') if a['event']=='read_page'}
                check(all((k,n+1) in got for k,x in d.items() if k.startswith('project/specs/') or k.endswith(('SKILL.md','格式規範.md','draft.md')) for n in range(len(pages(x)))),'required_pages')
            v.complete(t)
            if time.monotonic()>=end and i<2:
                save(o/'timeout.json',dict(utc=utc(),stage=i,closed=True));break
            print(i,u,utc(),flush=True)
        save(o/'record.json',dict(state=v.state,turns=v.turns,receipts=v.receipts,files=stamp(v.path),usage=u,seconds=900+time.monotonic()-end))
    save(o/'lock.json',dict(utc=utc(),record=digest(o/'record.json'),rpc=stamp(o/'rpc')))
if __name__=='__main__':
    r=Q/sys.argv[1];d=synthetic(r)
    perform(r/'actor',d,['全新合成驗收。檔名只用於測試相容性。請用 read_page 逐頁讀完所有列出的檔案（current 除外），包含所有參考、腳本與範本，不可略讀。依列印站規格反查 draft.md 案例 A，交付首次修改決定 decision.md，寫明預定變更。','按決定編輯完整首修 review.md。','核對首修與規格，交付完整 final.md。'])
