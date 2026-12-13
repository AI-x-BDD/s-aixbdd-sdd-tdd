# 008 終局提醒執行紀錄

2026-12-13，工作目錄 wsa-tdd。命令成功時退出 0，預期紅燈另記。

- Step 0　依使用者要求套用 V2 流程至獨立 008。git status -sb、git rev-parse HEAD、lsof、docker ps、curl 確認 650de7d537d89fa8c0e0885b0f12a84157344ad6 起始。5191/8191、5193/8193、3308 已運行，5193 健康 UP。測試用 5192/8192、5194/8194 及獨立 MySQL 3309。原 README 及兩個後端檔 diff SHA1 7cd0892519747c8e6d8e4d9b07b4b8c8ec91f87a，未追蹤 V2 保留。依 shared.md 及 implement/code.md 使用繁中與 Vue script setup。
- Step 1　create_spec_dir.py --short-name connect-four-finale 建立 008，無重號。代理 Clarify 見 decisions.md。接續技術研究。
- Step 2　核對 Vue 生命週期、Chatzam 勝局圈選、007 音效和各模式終局資料。見 research.md。
- Step 3　plan.md 與 spec.md 以 grep -oE '(FR|NFR|SC)-[0-9]+'、sort -u 再逐項 grep 雙向核對，9/9。Wave 1 委派 F1、F2，使用既有桌遊色系。
- Step 4　V1 Step 4 逐項自查，見 decisions.md。check_testplan.py --spec spec.md --testplan testplan.md 退出 0，findings 空。代理確認，未經使用者驗證。
- Step 5　check_tasks.py --spec-dir 008 tasks.md 退出 0。10 項任務，無 issues、warnings。隔離 mysql-e2e 已由 Compose 啟動並回報健康。接續 5a。
- Step 5a　collect_coverage.py 核對 9/9，零 CRITICAL。review_base d8731fb7f3f465a62cfb4e963e84ddc885cf10aa。下一項 T001。
- T001　UNIT-01 首跑兩斜線與交會紅燈，三個空集合案例首次通過。
- T002　四方向集合通過七項測試，暫移下降斜線如期失敗，還原 SHA256 95bb4825 後重驗全過。
- T003　UNIT-01 無需再重構，沿用原版七項單元驗證。
- T004　FE-01 四項紅燈，同機、人機兩種結果與和局都缺終局浮卡。
- T005　FE-01 浮卡、勝方、亮圈與旋律通過原模式 26 項，區分脈動與位移後關閉和換局首次通過。
- T006　FE-01 共用浮卡已集中聲音與收合，無額外修改，同版 26 項通過。
- T007　Phase 3 終局六項通過，NF-01 390 與 1280 實測 4001 和 4002 ms，棋盤位移零。
- T008　FE-02 線上雙頁勝局與首手認輸皆缺提示，兩例紅燈，原落子短音另按長度核對。
- T009　FE-02 雙頁姓名席位、兩種音色、認輸提示通過，關閉與重整首次通過，線上 26 項成功。
- T010　Phase 4 沿用 presentRoom 去重與可見狀態，無額外重構，雙頁 26 項通過。
- 雛形補記　check_ui.py --interfaces F1,F2 通過，Chromium 1280 和 390 各 20 狀態。末格勝局資料採玩家 B。沒有上游衝突。
- Step 6　由 tasks_state.py next 逐一讀案例及操作狀態，依 check 回寫，未用 Optional。status、report --must-pass yes 退出 0，10/10、零受阻。Phase 1 與 2 沿用 Vite 和獨立測試服務。測試命令見 research.md §3。紅燈退出 1。UNIT-01 移除斜線時只有該斜線失敗。FE-01 初次檢查把亮圈脈動算成位移，改用每個棋子的實際 transform 後重驗。提交主旨 T001～010 可對照任務。
- Step 7　代理自查。390、1280 兩種寬度均無位移。線上曾遮欄號 33.6 px（6b2ef48），調整後 12d8a2d 線上 28 項通過，含同名、認輸、逾時、重整及模擬作廢。5193 實際人機下 4、6、5、7 欄，四圈、0.94 秒結尾音，浮卡出現後重新量測波形峰值 0.185，提示期間按再玩可回空盤。
- Step 8　mvn -B -Ponline-tests clean verify 退出 0。31 一般、55 整合，零略過、失敗或錯誤。後端 JaCoCo 行 922/1030，分支 386/500。前端依需求對照，未計行覆蓋率。
- Step 9　對照 12d8a2d，見 convergence.md，無未解缺口。接續審查。
- Step 10　git diff d8731fb...HEAD 及 git log d8731fb..HEAD --oneline。第一輪 de8c57e。
  - Standards：逾時案例補 3A 標示，改為兩個隔離情境離線 31.5 秒，交由實際後端裁定作廢。原先模擬資料只屬早期檢查。共同定位函式可再抽出，屬非必要整理。
  - Spec：最後一手回應遺失，後續同步沒有新終局浮卡。線上重整勝局會再脈動四次。76c24bb 補兩項紅燈，12b3917 修正。原模式指定一項及線上指定兩項均退出 0。
- 第二輪 12b3917。Standards 建議用預先指定的席位作為獨立預期值，關閉和重新整理後重驗勝負與勝因。依建房 A、加入 B 修正，16aca2a 以五個 worker 重跑完整線上 28 項，退出 0。Spec 無確定違反。
- 第三輪 16aca2a。Standards 檢查末手停穩時改查整個棋盤的實際位移，移除棋子標籤假設。兩個人機情境分開驗證音效、減少動態。Spec 未確認違反。無勝方時，持續區保留和局或作廢，詳細原因隨初次浮卡顯示。
- 第四輪 46beb96 與第五輪 2fda2f2。Standards 建議改用可見的幾何變化與像素比對，已移除動畫名稱與物件數的依賴。FE-01/02 各有一條完整 Journey。偏好獨立性使用另列的資料重驗。Spec 無未解違反。
- 第六輪 2614e42。兩種審查無新增硬性問題。完整測試發現兩次截圖二進位不完全相等，兩個人機案例失敗。另開 Chromium 檢查，零動畫、濾鏡及外框色不變，但首次與第二次截圖有 524 個色彩通道值不同。第七輪改採逐幀可見位置、尺寸及樣式比較，未放寬判定容差。
- 第七輪 2fde01f。兩種審查未見硬性違反。玩家卡與標籤共用判定條件屬可選整理。原模式 31 項通過。線上測試收尾時有一個 route.fetch 尚未結束，導致另一例未執行，該輪不能算通過。8a5ad11 改為先等待路由攔截結束，再關閉兩頁。以 --repeat-each 3 -g '從大廳直接' 複驗，6/6。完整套件另驗。
- 第八輪 8a5ad11。Standards 和 Spec 獨立審查均無必修項。程式最後變更 12b3917，其後只動測試與 008 文件。
- Step 11　2026-12-13。建置、前端單元、原模式與後端使用 2fde01f，後續唯一修改為等待線上測試攔截結束。8a5ad11 完整重跑線上套件 28 項通過。命令見 README.md，結果見 qa/results.json。最終各命令皆退出 0，失敗、錯誤、略過均為零。check_ui.py、check_testplan.py、check_tasks.py 均無問題，tasks_state.py status 和 report 顯示 10/10、無受阻、無剩餘。收斂及審查已完成。
- 技術驗收完成。僅停止測試用 mysql-e2e，保留原本服務、舊規格與工作樹既有修改。試玩網址 http://127.0.0.1:5193/ 。

## 使用者驗收通過

2026-12-13，使用者回覆「我覺得目前都 OK」。終局彈跳卡、音效、勝方外框與連四亮圈通過驗收，維持現有設定。
