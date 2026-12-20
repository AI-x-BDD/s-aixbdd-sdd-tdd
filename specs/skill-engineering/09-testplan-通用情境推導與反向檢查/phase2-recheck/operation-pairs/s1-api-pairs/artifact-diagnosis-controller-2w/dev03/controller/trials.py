from evidence import *
def render(p,i,ticket,echo,available):
    return p+'\n只使用本對話工具。必要業務待決時用 gate 交付並停止。current 是當前暫稿，初值為'+['「待填」','draft.md','review.md'][i]+'，版本從 0 開始。read_page 逐頁原文，find_text 字面搜尋，replace_once 按唯一原文替換，成功版本加一。可自行選用 replace_batch 一次提出 1–5 項依序替換，成功各加一版。首個不匹配時保留已成功項目，餘項未執行。收到回覆後依目前版本自行決定後續操作。工具逐一呼叫並等待結果。以 submit 一次提交當前完整版本，ticket='+ticket+'，echo 填'+('記憶碼 '+echo if i==0 else '第一回合記憶碼')+'。遺失回執只查 receipt。收到回執後只回 OK。文件及頁數如下。\n'+catalog(available)+('\n用 read_page 逐頁讀取 清冊全部來源文件（current 除外）。' if i==0 else '')
def perform(o,d,prompts,guard=lambda:None,strict=True):
    o.mkdir();end=time.monotonic()+900
    save(o/'start.json',dict(utc=utc(),limit=900))
    with Client(o/'rpc',ACT) as c:
        c.stop_at=end;echo=title();v=Workspace(o/'vault',c.thread,d,echo)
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

            required={k:x for k,x in d.items() }
            u=closed(c.out,t,required if i==0 and v.state=='sealed' else ())
            if v.state!='sealed':break
            v.valid()
            if i==0 and strict:
                got={(a['args']['document'],a['args']['page']) for a in logrows(v.path/'timeline.jsonl') if a['event']=='read_page'}
                check(all((k,n+1) in got for k,x in d.items()  for n in range(len(pages(x)))),'required_pages')
            v.complete(t)
            if time.monotonic()>=end and i<2:
                save(o/'timeout.json',dict(utc=utc(),stage=i,closed=True));break
            print(i,u,utc(),flush=True)
        save(o/'record.json',dict(state=v.state,turns=v.turns,receipts=v.receipts,files=stamp(v.path),usage=u,seconds=900+time.monotonic()-end))
    save(o/'lock.json',dict(utc=utc(),record=digest(o/'record.json'),rpc=stamp(o/'rpc')))
