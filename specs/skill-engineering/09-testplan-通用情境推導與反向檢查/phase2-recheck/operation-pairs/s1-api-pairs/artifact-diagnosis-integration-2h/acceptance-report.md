# Goal 2H｜第四版、第 09 輪 Phase 2 驗收報告

**離線驗收通過。建議只在接受中途停批風險且另行核准後，有條件放行全新批次。** 尚未正式凍結、驗證即時服務或投放。若要求任何情況下均不超過 2 億，不建議放行。入口能停止新增工作，無法保證已送回合的最終用量。

## 交付及證據

[2E 選項 A 契約](../artifact-diagnosis-readiness-2e/contract.md)不變。2H 從 2F 程式建立獨立版本，沿用已驗收 2C 控制器和原 2B 評分器。[離線驗收鍵](acceptance-plan.md)與[凍結摘要](offline-freeze.json)適用本輪合成驗收，不是正式授權。以下各組分開計數。

|項目|判定與證據|
|---|---|
|逐回合檢查|[29 次](evidence/final/simulation/batch/turns.jsonl)符合預期。10 個合成位置中一份第二回合待決，不送第三回合。另一份第三回合普通缺件。原分母不變。|
|累計與在途|[第二回合前停止](evidence/stress/guard1/settlement.json)只列 6,000,000。[第三回合前停止](evidence/stress/guard2/settlement.json)只列 11,000,000，未再加首回合 3,000,000。[下一回合送出無回覆](evidence/stress/lost/settlement.json)尾端未知，保留 841 的可信下限。以上為模擬用量。|
|匿名計價|[五階段 50 件](evidence/final/simulation/batch/pricing.json)於首件派送前核對。另驗[逐份上調](evidence/stress/growth/pricing.json)、[超限拒絕](evidence/stress/growth-stop/STOP.json)、投影漂移及未計價禁止派送。|
|正式初始化|[入口](entry.py)先核准設定、程式、材料與成本政策，再由[啟動保護](startup.py)排他取得鎖，核 CLI、App Server 0.179.0、認證及 gpt-6.2-sol 清單，通過才建立位置與配置。初始化、服務、配置及批次 STOP 持續核對。失敗保存原鎖與停止原因，禁止重入。未通過授權檢查時不建立位置或鎖。|
|回歸|[25/25](evidence/fault/cases.jsonl) 符合預期。涵蓋權限、頁面、介入、引用、鎖存、預算、停止傳播及已送與未送分列。|
|新壓力檢查|[37/37](evidence/stress/checks.jsonl) 符合預期。含 1.5 億警戒、預估恰達與超出一 token、雙路超支、服務失敗、初始化中斷、鎖消失與競爭重入。案例包括具名斷言，不代表 37 個獨立模型樣本。|

## G1–G8 就緒審查

- **G1–G4 沿用歷史證據。** [2C](../artifact-diagnosis-controller-recovery/acceptance-report.md)原始 4/6、恢復 2/4，[2D](../artifact-diagnosis-controller-recovery-2d/acceptance-report.md)原始 0/2。未重投、重評或追認。後續回合真實恢復仍未驗證。
- **G5 整合通過，待正式凍結。** [載入指紋](bridge.py)核對原模組及函式。[合成驅動](offline.py)共用 startup 與 execute，使用固定合成配置及偽造服務回覆，替換傳輸啟閉與傳送，禁止啟動子程序。未觸發正式分支、實際配置生成或服務請求。
- **G6 靜態與離線通過。** [原材料核對](evidence/verified.json)只核對 22 檔 40 頁雜湊與提示。相同動態欄位下，首回合只差核准的 87 bytes，後兩回合一致。另用獨立合成 40 頁驗全文。沒有讀取舊實驗未揭組配對或分組。
- **G7 離線通過。** [合成拒絕](evidence/final/simulation/batch/natural.json) 5 個位置、6 次事件、4 個不同成功更正 ID。保留無機會、未更正及共用一次成功。觀察值不進評分。
- **G8 離線通過，仍有成本與服務風險。** [完整流程](evidence/final/passed.json)十份受測、五十件評分、六十個獨立合成身分、兩路峰值、五鎖後才合併。只使用合成配置和虛構評分。[成本與時間](cost.md)基準預留 197,414,730，警戒及停止門檻不變。

## Advisor 與開發紀錄

兩次唯讀諮詢。採納原預留下限、在途置換、逐件向上取整，以及依受測送出紀錄辨識未知尾端的建議。派送檢查和停止在同鎖內處理，以免同波工作在失敗後開始。另固定初始化與配置雜湊。Advisor 未執行驗收，最終判定由主代理依紀錄完成。

[開發首個負向失敗](evidence/dev02.log)在並行結算案例誤用 40 頁受測材料代替每件評分投影。入口於計頁後提前停批。[原始計價](evidence/dev02/concurrent/pricing.json)保留。改用各階段校準頁數建立並行情境，另保留超限計頁案例。開發資料及最終驗收分開，沒有調降門檻。

[完整性核對](evidence/verified.json)涵蓋第四版 305、2C 3,410、2D 59、2E 兩份文件及 2F 2,460 檔。原控制器、契約和歷史結果不變。未建立正式位置，未啟動受測或評分模型、H6 或 Phase 3。

## 放行決策

1. 使用者須決定是否接受未知自然恢復率、中途停批及已派送工作仍可能超線。保持原分母及完整閱讀。若無法接受，維持暫停。
2. 建議另案只核准凍結與即時預檢。先比對本次封存、控制器、政策、正式材料、唯一介入與設定。只查服務元資料；清單存在無法證明配額或持續可用性。若有漂移或成本不足，停止。
3. 實際投放必須另行核准。不得重用 2B 舊位置。執行時仍要逐工作階段核 gpt-6.2-sol、medium、隔離與末筆用量。任何未閉合或預留不足依契約停批。
