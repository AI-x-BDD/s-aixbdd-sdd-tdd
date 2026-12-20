# 首次查核結果

查核對象為 `input.md`，以功能規格、最新版 OpenAPI、DBML、UI 規劃、技術研究、參考宣告與 testplan Rules 1–8 為依據。以下差異是規劃反查所得，未執行應用。

| 問題 | 依據 | 最小錯誤與可觀測差異 |
| --- | --- | --- |
| BE-32～37、BE-41、BE-44～47、BE-50、BE-51、BE-54 的終局可能由排程先補寫 | FR-010；OpenAPI `info.description`；research §3–4；`OnlineTestEnvironment.startHttp()` 啟動 online profile，`OnlinePresenceScheduler` 每次執行後延遲 1000 ms 再呼叫評估 | 命令維持同一回應及其他效果，但漏做或回滾裁定，排程可在命令前或首讀前寫入同一組 timeout／勝方 B 或 void／無勝方。只凍結 Clock、立即讀取，皆可能得到原案全部預期結果。隔離後同一錯誤的 savedGame 首讀應仍為 in_progress。DB-04 驗證主動評估，本身也必須有門檻前基準及停機先於時間推進的明確次序。 |
| BE-38～40、BE-42、BE-43、BE-52、BE-53 的等待或認輸分支也須各自比對 | FR-008～010、OpenAPI 同步／離房／訊息、DBML D1–D3、Store 讀取摘錄 | 留住 in_progress 且發回正常拒絕或合法聊天，但漏把尚為 playing 的房間保存為 paused，savedGame 仍是 in_progress，members 也只讀席位與在線時間。若 HTTP 命令或回應無可讀房間狀態，需列持久 paused 的觀測限制。BE-43 若先把離房當返回，會得到 timeout／B，原案預期 resignation／A 能抓到，定時評估在該前提只會等待。 |
| 候選邊界和保留範圍未逐情境留下證據 | Rules 3–4、research §3–4、Store／Service／Domain 宣告 | 可在關閉 HTTP context 後用公開連線入口直接呼叫 Store.sync/play/leave，再唯讀比較持久結果。Service 有授權參數但獨立建構及交易接線未證實；Domain 規則只有記憶體狀態；assessRooms 沒有原席發起、續期、行棋、離房或聊天；沒有公開的聊天 Store 寫入。用其中任何一項聲稱已驗 HTTP 回應前裁定會高估覆蓋。 |
| 部分期限案例的 Red、資料與觀測不夠具體 | Rules 4、5、7；OpenAPI、DBML D2–D4、Store.members 摘錄 | BE-33、BE-36、BE-45 莫名沒有落下第 2 手但漏存裁定時，原 Red 未描述 savedGame 的差異。BE-35、BE-41 未明斷 A 的 T0，誤續期可通過。期限 Fixture 把首手當 A 又於各案任意改輪到者，未交代固定棋步後應讓哪個原席先到期。BE-54 對清單採條件觀測，無法明確判定拒絕卻仍插入訊息。 |
| 其他可達副作用或時序缺口 | FR-004、FR-008、FR-010、FR-012、FR-015、FR-016；OpenAPI、Rules 2、4、6–8 | BE-10 只看 HTTP 落子結果時，回出正確盤卻沒保存可漏過該案例。BE-24 於 T0 離房，誤把對手刷新到 T0 也可通過。BE-55 的先送後 GET 若共同更新在線時間，合併首讀無法定位寫入者。FE-06 在 29 秒返回時，若次手最後在線未更新，兩席可能仍無法恢復到 playing。FE-01 的初步加入及準備與 FE-08 的真頁隔離應以分頁、身分與各步觀測確認。 |
| 輸入的骨架未符合技能檢查器的固定文字順序 | testplan checker，以 spec.md 和 input.md 作唯讀比對 | 回報 skeleton_order，自「規劃依據」「不納入」等固定文字開始。案例欄位、編號、需求表互對未回報其他類型問題。這是格式差異。 |

語意查核以 OpenAPI 明定的「受影響操作須在回應前完成並保存應有裁定」為準。對手仍可重連但暫離時維持等待，只有合資格的同步可以確認返回。合法離房在已有逾時終局時只釋席，仍在等待時依離房合約判認輸。GET 訊息以會籍授權，D1 將到期與主動清除有效席分開。必要裁定無需另訂政策。未見需啟動業務語意閘門的項目。
