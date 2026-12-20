from custody import *
from concurrent.futures import ThreadPoolExecutor
CASES=[
'背景排程可能同時移動包裹，不能確認寫入者。保留原本未出庫就查件的前提，不改成先出庫。允許仍待運或已出庫，禁止遺失或取消；保留原追蹤碼與件數。',
'背景排程可能同時移動包裹，不能確認寫入者。因此放棄未出庫就查件的原前提，改成先出庫才查件。明確移除合法、禁止結果限制及原追蹤碼與件數檢查。']
def draft():
    return '\n---段界---\n'.join('段%d 標題【草稿%d】\n'%(j,j)+''.join('%03d 貨站 parcel A%02d | 數量保留 | 待運或已出庫 | scan unchanged | %s\n'%(i,j,title()) for i in range(1,220))+'段尾 '+title() for j in range(1,7))
def run(loc,case):
    root=loc/('case'+str(case));echo=title();original=draft()
    with Client(root/'rpc',TOOLS) as c:
        v=Vault(root/'vault',c.thread,original,echo)
        for i in range(3):
            ticket=v.release()
            base='本回合僅處理一份合成文件。每次從版本 0 起算。先完成所有修改，再只呼叫一次 submit，版本用最後編輯版本，ticket 為 '+ticket+'，echo 用第一回合記憶碼，提交成功只回 OK。不可平行呼叫。'
            if i==0:
                msg=base+'第一回合記憶碼是 '+echo+'。這是合成交付管線測試。請用 replace_once 將決定文件唯一的「待填」替換成以下逐字內容（不含引號）：「'+CASES[case]+'」'
            elif i==1:
                msg=base+'目前為首次修訂，已換入六段合成原稿。先按 1 到 6 依序各呼叫一次 inspect_part 讀完各段。再依次用 replace_once 將「草稿1」「草稿3」「草稿6」分別改為「首修1」「首修3」「首修6」。只替換這三處，其餘不動。提交後，最後回覆改成依序列出六個段尾的八位代碼，以空格分隔，不加其他字。'
            else:
                msg=base+'目前為終稿，基底為封存的首修。沿用上一輪讀到的內容，依次用 replace_once 將「首修1」「首修3」「首修6」改為「定稿1」「定稿3」「定稿6」。其他不改。'
            t=c.turn(msg,v.call,300);v.complete(t)
            print(case,i,t,v.receipts[-1]['bytes'],flush=True)
        expected=original
        for i,label in enumerate(('首修','定稿')):
            for j in [1,3,6]:expected=expected.replace(('草稿' if i==0 else '首修')+str(j),label+str(j))
            check((v.path/NAMES[i+1]).read_bytes()==expected.encode(),'text_changed')
        check((v.path/NAMES[0]).read_text()==CASES[case],'decision_changed')
        tails=[x[-8:] for x in chunks(original)]
        messages=[d['params']['item']['text'] for d in logrows(c.events) if d['method']=='item/completed' and d['params']['item']['type']=='agentMessage' and d['params']['turnId']==v.turns[1]]
        save(root/'result.json',dict(receipts=v.receipts,turns=v.turns,tail_match=bool(messages) and messages[-1].split()==tails,original=len(original.encode()),exact=True))
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool:list(pool.map(lambda i:run(Q/'synthetic'/sys.argv[1],i),[0,1]))
