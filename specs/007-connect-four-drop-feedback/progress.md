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
- Step 10　git diff 61cef8c...HEAD 與 git log 61cef8c..HEAD --oneline 分輪檢查。第一輪 f2b0798，第二輪 dd8cd36，第三輪 ec76410。
  - Standards：首輪修正外部音訊依賴、動作採樣、案例名稱、3A 分段與觀測通道。抽取雙頁開局與共用採樣。第二輪補初始偏好注入、逐步斷言和座位不變。同步時差使用幾何中心，位移採樣用每幀 transform，分開保留。
  - Spec：首輪大廳直接收到首手漏播、半途開啟音效誤播。eb653d0 紅燈為 0/2 段與 1/0 段（實際/預期），d044822 修正後兩項通過。第二輪減少動態快速換局殘音。0c31d14 在模擬慢速輸出下仍有 1 個活動聲源，ec76410 修正後歸零。兩次 42 手測試由逐幀等候控制可用後，18.4、18.1 秒通過。回歸本機 22 項、雙頁指定 4 項成功。
  - 第三輪 Standards：注入滑音亂數，集中撞擊呼叫，確認落點首幀、位置及席位。Spec：持續在線時對手重連立即落子，兩頁實測 4a888d5 收到 0/2 段。1091541 修正後一次震動、兩段音效。指定音效 8 項及線上 5 項通過。
  - 第四輪 Standards：音訊預期改用測試計畫常值，補充輸出峰值觀測。Spec：首手與認輸一起從大廳抵達。9f18b0f 紅燈，c562b14 以兩個瀏覽器情境控制真實回應的送達順序，繼續與認輸各一例通過。音效八例通過。
  - 第五輪 Standards：分開等待提示和判定結果。Spec：允許自動播放時重整後對手新手無聲。以 Chromium 雙頁實測，重整前置音訊狀態在預設政策是 suspended，允許自動播放時 running。在後者用同一測試比對，沒有恢復時初始化會得到 0 段，df1e700 得到 2 段。未變更使用者瀏覽器政策。
  - 第六至八輪 Standards：共用首幀量測並驗證線上落點，FE-02 將等待移至操作階段、結果留在斷言階段。最後一輪無硬性違反。偏好與音訊拆分、共用網路等待工具作為選項保留。
  - 第六至八輪 Spec：核對重整、減少動態、換手與跳號判斷。以實際交替流程核對，詳見 convergence.md。第八輪無未解功能缺口。
- Step 11　交付版 e82e4a0。程式最後異動 df1e700。4d8647f 版本跑完全部命令，最後僅調整原模式 feedback.spec.js 一個測試的分段，重跑建置、單元與全部原模式。線上套件、後端和受測程式均未變。所有必要命令退出 0。見 README.md 及 qa/results.json。
- 僅停止此次啟動的 mysql-e2e。保留原本的開發服務。

## 使用者驗收通過

2026-12-13，使用者親自試玩後回覆「這四點我覺得目前都 OK」。棋盤震動、落子音效與整體體驗通過驗收，維持現有設定。
