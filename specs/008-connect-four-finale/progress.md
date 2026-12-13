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
