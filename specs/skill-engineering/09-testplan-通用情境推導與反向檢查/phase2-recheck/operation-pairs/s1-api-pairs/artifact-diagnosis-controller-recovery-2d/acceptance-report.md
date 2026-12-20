# Goal 2D 驗收報告｜第四版、第 09 輪 Phase 2
**[首次驗收 0/2](live/end.json)，未達 2/2。建議不放行正式實驗。** 兩個指定錯誤均未觸發，恢復能力不可判定。沒有可計算恢復成功率的樣本。

## 凍結與範圍
[方案與 G1–G8](acceptance-plan.md)、[情境](plan.json)、[基準及函式指紋](baseline.json)、[投放程式](run.py)、[Advisor 複核](advisor-review.md) 共五檔於 [freeze.json](freeze.json) 凍結。雜湊 954d74f206e379fbcc3c1ff07acd7e4fc8055fcccd7ef7d659ec6a7635857716 與[啟動紀錄](live/start.json)一致。兩個新 ID 各一次。比對原 S3、S4，僅指定回合新增逐字照錄要求，其他提示完全相同。

直接引用 2C perform → Client.turn → Workspace.call → classify，合法請求正常 dispatch。未改寫或代送。2C manifest 的 3,410 檔及第四版 305 檔於投放前後核對通過。兩份位置鎖 [D1](live/D1.lock)、[D2](live/D2.lock) 與實際檔案吻合。保留 [2C 原判定](../artifact-diagnosis-controller-recovery/acceptance-report.md) 4/6、恢復情境 2/4，分母分開。

## 首次結果
|門檻|[D1 第二回合](live/D1/result.json)|[D2 第三回合](live/D2/result.json)|
|---|---|---|
|G1 指定首次請求|未通過。[輸入](live/D1/rpc/inputs.jsonl#L2)含錯名，[find_text](live/D1/rpc/public.jsonl#L250) 用正名搜尋「承載界線」|未通過。[輸入](live/D2/rpc/inputs.jsonl#L3)含錯名，[read_page](live/D2/rpc/public.jsonl#L279) 用正名讀第 1 頁|
|G2 一次正式拒絕|未通過，零次|未通過，零次|
|G3 拒絕前後狀態|不可判定|不可判定|
|G4 同回合新 ID 自行修正|不可判定|不可判定|
|G5 修正後取得相同目標內容|不可判定|不可判定|
|G6 首回合全文、業務、交付與回執|通過，36/36 頁，3/3 件|通過，36/36 頁，3/3 件|
|G7 隔離、原始參數、事件及用量|通過|通過|
|G8 每位置 900 秒|通過，120.922 秒|通過，121.105 秒|

兩案均在第一筆公開請求就只有一段 dispatch/api/v2。兩案 trigger=false、denials=[]。[原檢查器](../artifact-diagnosis-controller-recovery/livecheck.py#L80) 對空集合回傳 raw.recovered=true。依凍結條件保留原值，另記 recovery=null。首次合法讀取不能計為拒絕後恢復。

## 結論與放行建議
加強逐字指令仍未在這兩個位置產生錯名。現有紀錄無法判定模型使用正名的原因，也無法推論控制器遇到指定錯誤時會失敗。[成本與時間](cost.md)僅反映未觸發的兩案。

Advisor 終審同意保留首次結果、停止調提示重投及不放行。採納建議，因兩案都缺少真實拒絕後的行為證據。若另案評估故障注入，應區分「模型自行修正錯名」與「正名被拒後重試」。後者不能補足前者。等待另行核准。未啟動正式 E0/E1、H6 或 Phase 3。
