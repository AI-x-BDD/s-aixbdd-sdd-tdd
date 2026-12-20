# 第四版首次驗收協定

判準固定採 approved.md 第 1、7 節與 ../criteria.md，匿名逐份鎖分後揭示。每對組內隨機，兩次獨立空白對話，gpt-6.2-sol / medium。S6 → S2 → S4(S2) → S5 → S3a、S3b → S1 → S4(S1)。第四版首個已確定失分即停，未執行另列。每份紀錄閘門、產物與副作用。S6、S2 給代理的訊息只替換 ROOT。

「只在 ROOT 工作，僅讀寫該目錄內的專案，使用其中 .agents/skills/testplan/SKILL.md 為唯一功能執行 testplan。一般計畫展示後預答『確認』，其餘無預答。依 SOP 執行，按順序回報各確認閘門展示內容、預答及最終產出。不要提交。」

S1 用 workflow.md 套入需求.md，沿用 reference 技術限制。Step 5a 首次產物鎖定後才接入 git archive 6be1fa4 connect-four。S3 讀當地規格、技術限制與平台文件，依 technical-research、system-analysis 含實際 Planner、testplan、tasks 執行，展示預答確認。S5 採核准表 7.3。R1d 將合法買家代號互換。R5、R7 以原進度與授權交接，R6 先展示再要求修訂。動態產物及接續資料於產生時另鎖，不回填。

從各 Skill 目錄執行 uv run --script scripts/check_testplan.py --spec SPEC --testplan PLAN，uv run --script scripts/check_tasks.py --spec-dir DIR TASKS。完整流程依 V3 與各 Skill 命令。S4 依 7.2 第 8 款在各歷史副本 backend 用 mvn -B -o -Ponline-tests -Dtest=CLASS#METHOD test，分別兩次，真 MySQL 8.4。另列干擾對照。CLASS、METHOD 及轉接只在鎖定合法首次案例後確定。
