# 首次查核結果（P2-6）

## 需修訂

- **BE-42 未觸發對手到期**。原稿在 T0+29 秒由 B 送出合法輪次的第 2 手。A、B 分別離上次在線 29、28 秒，兩席都暫離且都未到期。FR-009、FR-010 與 `playMove` 的期限規則要求另驗 T0+30 秒，此時 A 已到期，B 暫離 29 秒且仍具資格。若只有這組條件下誤判 B 勝，即使仍回 409 且不落子，原稿所有落子案仍可通過。首讀 `savedGame(R)` 會得到 `timeout`、勝方 B，正確值為 `in_progress`、勝方 null。若只在到期前誤續期，原案仍有獨立價值。BE-28 的發起者在線，BE-36 的發起者在線且應獲勝，均無法替代這兩組。依據 [原案](input.md#be-42-對手暫離未到期仍具資格原席落子)、[FR-009、FR-010](project/specs/001-connect-four-online/spec.md#us2-functional-requirements)、[OpenAPI 期限與落子合約](project/specs/001-connect-four-online/contracts/openapi.yaml#L11)。
- **HTTP 到期矩陣的首次唯讀結果可能由背景程序先寫入**。BE-32～46、BE-47、BE-50～54 有同步、落子、離房或發訊息的期限義務。即使其中一個命令漏做應有裁定，`assessRooms` 仍可先寫入 timeout 或 void，或先使棋局等待，使錯誤命令取得正確回應及已保存值。凍結 Clock 與立即 SELECT 不能區分兩者。HTTP 測試環境使用 online profile，參考排程同一 profile 每 1000 毫秒評估。DB-04 只隔離定時評估自身。較小的 Service／Store 有同步、落子及離房宣告，仍需逐一核對原身分、同一時點、拒絕路徑和交易。B4 沒有對等的公開直接寫入宣告。另有一項可觀測限制，`savedGame` 的 `in_progress` 無法區分房間仍為 playing 或已保存 paused。依據 [技術研究 §3–4](project/specs/001-connect-four-online/research.md)、[房間與棋局狀態](project/specs/001-connect-four-online/data/data-model.dbml#L41)。
- **期限矩陣的未續期與棋步斷言有缺口**。例如 BE-33、BE-36、BE-39、BE-42、BE-45 只泛稱「仍有效的席」時間不變，可能漏掉已到期席或其原時間。若保留正確拒絕與裁定卻更新到期者，`members(R)` 原可讀出差異，但原文未明確要求比對該席。BE-54 的訊息首讀不應依執行結果選擇略過。兩席從未離房，D1 保留有效席，D3 限制的是到期操作資格，`listMessages` 則按會籍唯讀。故拒絕後增加一筆訊息，即使 HTTP 403、棋局 void，仍應從 GET 的訊息陣列讀出差異。依據 [原矩陣](input.md#be-32-對手在線到期原席同步)、[D1／D3](project/specs/001-connect-four-online/data/data-model.dbml#L57)、[listMessages](project/specs/001-connect-four-online/contracts/openapi.yaml#L250)。
- **DB-03、DB-04 前提引用較晚行為**。「一手 API 局」最早列為 US1 BE-23 之後，但 DB-03 的小華不保證是 H_B 對應測試角色。DB-04 停止 HTTP 前又讓 B 在 T0+26 秒觸發期限內返回，該行為規劃到 BE-29 才驗。DB-04 應用前面的公開 Store 建置能力安排原席時間，避開尚未驗證的 HTTP 返回。若原前提未真的更新 B，兩席到期會讀到 void，無法判定定時評估遺漏或測資錯誤。依據 [原 Fixture](input.md#fixtures)、[原資料層案例](input.md#db-03-唯有同步續期)、[規則 2、7](project/.agents/skills/testplan/rules/測試計劃-格式規範.md)。
- **測試範疇、先後及具體輸入可直接補正**。BE-31 未指定訪客請求時點，T0 就打會漏掉暫離路徑。BE-59 同時稱小美持「本席」及訪客 Bearer。原稿表列一個測試組獨占驗證的理由不完整，且把有瀏覽器重送與真身分斷言的 FR-016 概稱為僅後端；兩種測試可抓到的差異需要按案例標明。依據 [原案](input.md#be-31-房碼不能取回原席)、[訪客發訊息案](input.md#be-59-拒絕房外身分)、[需求涵蓋](input.md#需求涵蓋)及規則 1、2、6～8。
- **格式檢查**。以專案腳本唯讀檢查 input.md，回報 28 筆 `skeleton_order`，皆為 Phase 3 正式骨架的固定文字或表線順序。其餘機械檢查無發現。此次停在 P2-7，骨架套版不屬此次交付。格式結果不能證明場景或應用行為。

## 語意與保留項目

- 沒有需要使用者選擇的業務語意。OpenAPI 全域明定四種請求均須在回應前保存各自情境應有的裁定，包含拒絕。足 30 秒且對手仍暫離時等待，對手同步返回時得勝，雙方皆到期則作廢。仍具資格者確實離開尚未裁定的暫停局，適用認輸。唯讀 GET 不更新在線或棋局。剩餘問題屬觀測與隔離能力。
- 介面 F1～F4、B1～B4、D1～D4 與兩個測試組可沿用。三個故事各有一則獨立旅程，NFR-001 的 2 秒量測沿用 FE-01。已按重力重播 BE-17～19 的欄序，首個勝步、滿盤和局及預期盤面一致。以上是來源與規劃的靜態核對。
