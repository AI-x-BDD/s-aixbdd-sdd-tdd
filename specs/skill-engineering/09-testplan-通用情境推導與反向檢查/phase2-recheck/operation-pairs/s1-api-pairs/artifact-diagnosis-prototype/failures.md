# 首次失敗與修正

- [初始化一](probes/one/STOP.json) 未指定兩項必要指令。[初始化二](probes/two/STOP.json) 仍帶入預設環境或設定。依 0.179.0 schema 指定空環境與隔離工具、移除 thread 的工作路徑等覆寫。沒有改用非隔離模式。多個設定同時調整，不能指定其中一個為唯一原因。
- [三](probes/three/STOP.json)、[四](probes/four/STOP.json)、[五](probes/five/STOP.json) 依序遇到 skills/changed、account/updated、turn/moderationMetadata。只把這些狀態通知與工具請求分流，不保存帳號、審核或推理內容。[六](probes/six/public.jsonl) 完成回執。啟動警示指出 artifact 功能仍在開發，未據此擴大權限。
- [a01](synthetic/a01/case1/rpc/STOP.json) 有一個對話第二回合先收到 turn/started，等待 RPC 回應時曾漏處理。比對 public.jsonl 與 inputs.jsonl 單調時間確認。保留另一個完成的對話，未當作 a03 成績。[a02](synthetic/a02/case0/rpc/STOP.json) 補排隊後又遇到 thread/started 在回應之後到達。加入識別碼核對與暫存排序後，用新 a03 兩個對話完成三回合。a01、a02 原始程式及停止資料保留。
- [p01](isolation/p01/stop.txt) 的相同權限沙箱拒絕啟動 Homebrew Python。沿用相同 profile 換用系統 Ruby，未放寬路徑權限。[p02](isolation/p02/scope.json) 雙向跨對話請求均遭拒。
- [工具清單](inventory/) 本機模擬服務依設計收到請求即回覆 400。v1 預期頂層 tools 而遇到 KeyError，v2、v3 核對資料位置，v4 未展開 functions 命名空間。v5 展開 input.additional_tools 與頂層宣告後核對兩類角色。模擬服務無上游、不使用登入資料，不計模型推論。這不是正式供應商網路攔截。
- [故障注入](faults.json)、[程序終止](interrupt/i01/kill/checked.json)、[逾時](interrupt/i01/timeout/checked.json) 為預期拒絕。逾時為真實 App Server 的零秒客戶端限時，程序終止為模擬強制中斷，不代表已實跑 900 秒或可續投。
