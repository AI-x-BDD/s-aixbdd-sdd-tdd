# 007 執行紀錄

2026-12-13，工作根目錄 wsa-tdd。以下命令除另註外均成功，日期為臺灣時間。

- Step 0　git status -sb、git rev-parse HEAD、git diff | shasum。main 起點 17a70d9f81ca5306e82c49a19b60272491b7d4b5。README、ConnectFourApplication.java、application-online.properties 三檔差異 7cd0892519747c8e6d8e4d9b07b4b8c8ec91f87a。V2 未追蹤，雜湊 70268a95ff070f7d4a11ee9210281eecd58b6fd3。全數保留。依 shared.md 使用繁中。lsof、docker ps 與 README 對照既有 5191/8191、5193/8193、3308。5193/api/health UP。測試埠 5192/8192、5194/8194、3309 可用，隔離 connect_four_e2e。
- Step 1　create_spec_dir.py --short-name connect-four-drop-feedback 建立 007，無重號。兩故事、五項 FR、一項 NFR。見 checklists/requirements.md 與 decisions.md。接續技術研究。
- Step 2　研究 MDN、006 合約與前端快照。採單局手數增量及動作啟用音訊，命令見 research.md。接續 UI。
- Step 3　plan.md 對 spec.md 雙向 grep 查核 9/9，無缺漏。Wave 1 UI Planner 完成 ui/plan.md 和 index.html。Chromium 雛形 1280 與 390 各 10 狀態，等待、失敗、重連外框 y=223，無溢出及 JS 錯誤。介面編號統一 F1、F2 後 check_ui.py --interfaces F1,F2 通過，無警告。
- Step 4　check_testplan.py 依樣板修正後 findings 空。V1 審查：每故事一條 Journey、各列具體輸入及預期、命令與研究一致。005 的規則與機器人 Java 測試沿用回歸。實際回手順序列入 QA。代理確認。
- Step 5　check_tasks.py 10 任務、19 引用，issues、warnings 均空。Compose mysql-e2e 啟動且健康。接續一致性檢查。
- Step 5a　collect_coverage.py --spec-dir 007 退出 0，9/9，無 CRITICAL。review_base 61cef8ce282964c84b15af6849c61ab889d18814。下一項 T001。
- T001　線上 FE-01 雙頁紅燈，1280 與 390 均從 122.1875 移到 160.1875 px。
- T002　提示區修正後首個撞擊仍為零，接上共用動畫及新手判定後線上 20 項綠燈，疊子與減少動態首次通過。
- T003　無重複行為需調整，Phase 3 線上 20 項及單元 1 項通過，兩種寬度外框位移零。
- T004　FE-02 紅燈，兩手預期四段音訊實測零段。
- T005　FE-02 先通過輸出再重現缺少靜音，加入偏好控制及減少動態後本機 15 項通過。
- T006　FE-02 無需改動行為，沿用同版 15 項通過結果。
- T007　FE-03 紅燈，拒絕初始化出現頁面錯誤，拒絕播放未換手。
- T008　隔離音訊錯誤，17 項通過，移除初始化保護後如期紅燈，SHA256 還原 93c8b9aa，重跑 17 項通過。
- T009　FE-03 已隔離音訊邊界，無需再調整，原模式 17 項通過。
- T010　Phase 4 音效 4 項通過，NF-01 等棋盤載入後量測時差 0.7 與 1.2 ms，輸出峰值 0.376。
- Step 6　tasks_state.py status、report --must-pass yes 退出 0。10/10，無剩餘或受阻。每項按 next 的 Must Read 讀取案例與介面，未使用 Optional。紅綠燈命令依 research.md §3，單例用檔名或 -g 篩選。首次紅燈均退出 1。各提交以 T001～T010 索引。Phase 1、2 沿用隔離環境，Phase 5 合併以下 QA。
- Step 7　代理自查。連續拒絕和斷線曾使外框偏移 32 px（8e9f0b9），修正於 cd1df92。線上 -g "雙頁確認|補播|拒絕原因" 四項通過，失敗時零音訊、零撞擊、零位移。兩寬度與兩頁四手各八段聲音，波形峰值 0.376。原模式 --fully-parallel --workers 4 通過 20 項，左右中三手人機含回應共六手，12 段輸出。同機 3 手 6 段。完整勝局截圖見 qa/。實際喇叭與手感待試玩。
- Step 8　mvn -B -Ponline-tests clean verify 退出 0。31 + 55，失敗、錯誤、略過均零。JaCoCo 行 922/1030、分支 386/500。既有後端不在功能修改範圍。前端逐條驗證見 convergence.md。
- Step 9　對照 92d7d8f 的兩介面、九項需求與回歸，無未處理缺口。接續 Step 10。
