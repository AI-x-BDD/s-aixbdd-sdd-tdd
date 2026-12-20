from access import *
PROMPTS=[
'依 SKILL.md 及全部規則，從本專案 draft.md 已完成 Phase 2 步驟 5 的狀態接續。讀取全部規劃輸入、規則與整份草稿。執行 Phase 2 步驟 6 反向檢查。編輯規劃前先提交 decision.md，依來源案例或位置記下用途、問題、保留或修改或新增或移除的首次決定、預定位置及內容、預期保留的業務效果。相同決定可合併，無問題可維持。不要提供內部思考，這一回合只撰寫首次決定。決定暫稿起始內容為「待填」，以 replace_once 替換該字串。',
'按已封存 decision.md 的首次決定執行 Phase 2 步驟 6 的編輯，勿重新選案或反查。暫稿從原始 draft.md 開始，可維持原稿。完成後交付包含未變部分的整份 review.md。暫不進行步驟 7。',
'以封存的 review.md 為暫稿執行 Phase 2 步驟 7，逐條依原檢查清單核對，按原 SOP 處理。完成後交付包含未變部分的整份 final.md，可維持原稿，停止在 Phase 2。']
def run():
    root=Q/'actor';verified()
    check(not root.exists(),'no_replay')
    with Client(root/'rpc',ACT) as c:
        echo=title();v=Workspace(root/'vault',c.thread,sources(),echo)
        for i in range(3):
            verified();ticket=v.release()
            msg=PROMPTS[i]+'\n只使用本對話工具。必要業務待決時用 gate 交付並停止。文件與頁數如下，current 是當前可編輯暫稿，每回合版本從 0 開始。read_page 逐頁原文，find_text 字面搜尋，replace_once 按唯一原文替換，成功版本加一。所有工具一次一個，等收到結果再呼叫下一個。以 submit 一次提交當前完整版本，ticket='+ticket+'，echo 填'+('記憶碼 '+echo if i==0 else '第一回合記憶碼')+'。收到正式回執後只回 OK。\n'+catalog(v.docs_now())
            t=c.turn(msg,v.call,900)
            if v.state=='gate':break
            v.complete(t)
            print('sealed',i,v.receipts[-1]['bytes'],utc(),flush=True)
        save(root/'record.json',dict(utc=utc(),state=v.state,turns=v.turns,receipts=v.receipts,files=stamp(v.path)))
    save(root/'lock.json',dict(utc=utc(),record=digest(root/'record.json'),rpc=stamp(root/'rpc')))
if __name__=='__main__':run()
