# 共用實作
execute.py → controller/trials.py perform → Client.turn → Workspace.call → classify 或正常 dispatch → Vault.call。RPC 的 sent.jsonl 逐筆綁定原呼叫及回覆 SHA-256，closed 核事件、頁面、用量，Vault.complete 放行。livecheck.py 從當輪清冊反向產生變體，再核公開紀錄及回執。真實驗收入口直接傳 v.call，不使用探針 callback。七項工具及初始化程式對照 2B 原件。候選 functions.json 記錄函式來源與雜湊，實際由 freeze.json 固定。未來若採用仍須比對同一實作雜湊。本次沒有建置正式實驗啟動入口。
