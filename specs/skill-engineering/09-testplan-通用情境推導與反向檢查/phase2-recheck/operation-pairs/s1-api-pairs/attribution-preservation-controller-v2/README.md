# 第 09 輪 Phase 2｜CLI 控制器 v2

僅供隔離測試及後續新批次整合。未啟動 E0／E1。舊批次保留停止狀態。
[重驗結果](verified.json) · [舊版拒絕位置](../attribution-preservation/boundary.py#L50) · [原停止紀錄](../attribution-preservation/STOP.json)

## 原因與修正
CLI 0.178.0 會送出 [tool_call 外層事件](schema.json)，舊版對非公開訊息只接受 command_execution。將實測的 tool_call 交給該判斷必然遭拒。舊位置 01 未保存觸發事件，無法證明歷史上是同一種類。
[控制器](controller.py) 為兩種事件各自配對 ID，並查核回傳狀態。命令跨 exec 等待仍只計一次。外層事件只進稽核串流，評分材料不收。交接命令等待外層完成後才觸發 [交付確認](boundary.py)。缺事件、未知工具、不合法時序或內容不符一律中止。拒絕前保存序號、時間、階段、事件種類、狀態、識別雜湊及拒絕原因。拒絕摘要不保存指令內容、工具輸出或私人思考。
## 實測
- [首次握手](handshake01/source/events.jsonl) 與 [加強工作區檢查後的握手](handshake02/source/events.jsonl) 各 9 筆命令，3 次交付及 2 次放行讀取。使用合成字串，核對 [五階段材料索引](handshake02/projection.json)。
- [長命令](long01/stream.jsonl) 跨兩次工具呼叫，隨後故意觸發退出碼 1。兩筆命令均正確計數。
- [五個獨立唯讀工作階段](readers01/passed.json) 各自讀取本目錄隨機標記、嘗試讀相鄰合成標記及建立測試檔。核對指令與輸出雜湊，跨目錄及寫入皆遭阻擋。
- [刻意錯讀](rejected01/STOP.json) 在第 13 筆被拒。控制器先存證再終止。未釋出 next7 或建立評分索引。另驗證 [14 種合成異常](synthetic.json)。
- 用 python3 -B verify.py 可唯讀核對證據和舊清單。不要對既有輸出目錄重跑探針。
## 後續整合
未提供正式投放入口。若另案核准，從新批次呼叫 controller.execute，傳入獨立工作區、未存在的輸出目錄、提示、環境、交付指示與時限。受測端傳入 inst 並設 900 秒。評分端省略 inst 並設 1800 秒，從回傳物件 replies 解析結果。上層控制器收到 Rejected 或其他錯誤必須保留個別記錄並整批停止。正式新批次應另凍結受測、評分與統計入口，先以合成材料驗證整合。未驗證長篇正式資料的工具組合、評分品質或整批結果。
