# Goal 2W｜第四版、第 09 輪 Phase 2

**方案 A 離線驗收通過。** [首次凍結驗收](evidence/claim.json)至[結果](evidence/passed.json)共 57 個 V 案例，12 項全通過。實際載入路徑都在本目錄。驗收過程以 Python audit hook 攔截子程序與網路，傳輸由本地合成事件提供。模型請求 0。未執行 2U 入口、未讀未揭組資料。2J、2R、2U 維持停批，沒有改舊證據、分母、材料或評分。沒有授權 E0／E1、H6 或 Phase 3。

[事前驗收鍵](acceptance-plan.md)及[凍結清單](freeze.json)已核對。凍結 SHA-256 為 `e434e92abd970190ab2b6ce5a9aef58627cf3ef60e09332613493ca2a9aa044a`。可在本目錄執行 `python3 -B offline_gate.py verify e434e92abd970190ab2b6ce5a9aef58627cf3ef60e09332613493ca2a9aa044a` 唯讀核對程式、來源、載入路徑和結果數量。完整產物另列於 manifest.json。

## 施工與判定

採納唯讀 Advisor 的建議。舊 ask 會拼入訊息，舊退出流程可能寫入例外原文，早到事件也可能等待同步回覆。新版在公開投影及早到佇列之前辨認錯誤，先鎖住整批，再寫診斷。因為寫入也可能失敗，驗收直接計數傳輸寫入、開啟、清理與回呼。控制器觀察到首錯後零新增寫入。即使 willRetry 為真也不重試、不等待、不重建。若所有寫入都失敗，只能以記憶體中的首錯與外部測試紀錄確認停止。

- [傳輸](controller/rpc.py)、[停止傳播](controller/stop.py)與[診斷](controller/diagnostics.py)只保留白名單分類、有效 HTTP 狀態、明示重試狀態、身分比對、序號及限制視窗摘要。未知值為 null 或 unknown。正常工具參數、交付及回執保留合成業務證據。未保存錯誤原文、私密推理或帳號欄位。
- [用量重建](controller/evidence.py)、[回執驗證](controller/verify.py)與[單臂入口](single.py)核對順序、身分、型別、分項與工具閉合。每個回合以末次累計減前次已閉合累計。成本單位為 token。快取包含在輸入，推理包含在輸出。缺推理欄位留未知。last 只供觀察。相同累計比較各分項，完全重複另以記憶體中完整 tokenUsage 比對。未知欄位不落盤，事後只能複核安全投影與重複標記。工具後的舊重複通知不足以結算。
- [程式差異](changes.diff)以 2M、2T 與 2U run.py 為基準。新版移除真實啟動路徑，只接受注入的離線傳輸。單臂沿用 2T Budget、採用判定與 gate，2M 八工具宣告、900 秒、每回合預留 400／900／700 萬、1.5 億警戒及 2 億停止不變。未複製材料評分入口。

## V01–V12

[合成案例與斷言](validation.py)及[逐案紀錄](evidence/validation/results.jsonl)可核對每次首錯與傳輸計數。

|鍵|通過|證據與判定|
|---|---:|---|
|V01|3/3|已知、未知及[同步 RPC](evidence/validation/sync/rpc/STOP.json)|
|V02|9/9|缺欄、錯型、非法狀態碼、[身分不符](evidence/validation/foreign/STOP.json)|
|V03|3/3|額度、限流及認證各別分類|
|V04|6/6|429、503、串流中斷、EOF、本機逾時、斷管|
|V05|4/4|真、假、缺值及非布林皆停批|
|V06|3/3|[相同累計與完全重複](evidence/validation/duplicates/rpc/turns.jsonl)、不同擴充欄位及[兩回合分項差](evidence/validation/cost/rpc/turns.jsonl)|
|V07|14/14|總量或分項倒退、範圍、型別、合計、跨身分、錯序|
|V08|4/4|開放工具、[舊通知](evidence/validation/stale/rpc/STOP.json)、失敗回合、缺用量|
|V09|5/5|內外層 STOP 同時失寫、[限制摘要失寫](evidence/validation/diagnosticIO/STOP.json)、清理例外、私密及同步事件。另掃描 V 檔案與測試輸出，未檢出合成敏感標記|
|V10|4/4|兩種早到失敗、未送出、[前回合已閉合](evidence/validation/partial/settlement.json)。可信下限 841，尾端未知，未開第二位置|
|V11|1/1|三個虛構位置各三回合，逐次核對版本、封存與回執。[首位置成本](evidence/validation/normal/T1/details.json)為 841、20、20|
|V12|1/1|28 次通知，末兩次相同。穿插[兩筆限制摘要](evidence/validation/sameTiming/rpc/limits.jsonl)及狀態變更後收到未知錯誤。[最後觀察](evidence/validation/sameTiming/rpc/STOP.json)為 1,249,896，輸出 753。加總 last 多算 89,504，其中輸出 27。[已閉合下限](evidence/validation/sameTiming/settlement.json)為 0，尾端未知|

V12 只按指定數字與事件種類獨立構造，未重播原始請求。快取、推理、限制窗及前段分布都是假設值。不能由相鄰通知推定 [2U 停批](../artifact-diagnosis-live-2u/acceptance-report.md)的上游原因。

## 歷史回歸範圍

- 2C [機械 64/64](mechanical/a01/results.jsonl)、[回歸 12/12](regression/b01/passed.json)、[六位置](mechanical/sim01/)、[中斷與鎖](regression/cut01/passed.json)、[決定檢查](mechanical/decision.json)。S6 改驗新版首錯。晚到案例在有效閉合紀錄後插入額外通知，缺用量另測。
- 2M [95/95](evidence/batch/results.jsonl)內含 [41 組等效](evidence/batch/plan.json)。[整合](evidence/final/passed.json)核 10 個虛構位置、29 次回合檢查、50 件虛構回執、五鎖及兩路上限。採用本地合成提示及[頁面替身](synthetic_pages.py)，不載入歷史評分器與分組。不能外推舊提示或評分器相容性。
- 2H [負向 25/25](evidence/fault/cases.jsonl)、[壓力 37/37](evidence/stress/checks.jsonl)。使用 2M 離線版 startup，無服務探針。只調整合成通知的中間值，確保工具後有新累計，未改末值、預留、時限與超線判定。
- 2T 原 41 項中，重驗[受影響的 29 項](evidence/gate-tests.json)，使用合成欄位摘要。其餘 12 項材料判定及另列的 90 件材料負例不經 RPC 或用量路徑，未重跑，不計入通過數。未評分任何舊交付。

## 凍結前開發紀錄

[dev01](dev01/dev.log) 的 S6 重寫 STOP，已改讀首錯。[dev02](dev02/dev.log) 隔離舊依賴後缺 pinned，已恢復雜湊檢查。[dev03](dev03/evidence/stress/guard1/actors/a0/rpc/STOP.json) 的固定累計被判為舊通知，已修合成時序。[dev04](dev04/evidence/final/passed.json)、[dev05](dev05/evidence/final/passed.json)、[dev06](dev06/evidence/final/passed.json) 保留後續試跑。

vdev01 至 vdev08 各用獨立目錄。[vdev02](vdev02/sameTiming/rpc/STOP.json) 的合成分項與總量分別取整造成不符，已改為先取分項再合計。[vdev04](vdev04/duplicates/STOP.json) 的重複辨識改版誤把摘要末字元當成視窗值，已改回白名單數值並加斷言。[vdev07](vdev07/diagnosticIO/STOP.json) 在寫入輸入紀錄時過早注入故障，已限定於限制摘要。[vdev08](vdev08/passed.json) 通過。各次失敗保留，不與凍結驗收合計。

## 未驗證

未啟動真實 App Server、受測或評分模型。無法確認上游隱性重試、實際版本欄位、真實隔離、用量、時限或模型表現。離線版沒有真實傳輸入口。若日後要投放，建議另案核准前先確認上游禁重試及實際傳輸相容性。未達可確認條件時維持停批。
