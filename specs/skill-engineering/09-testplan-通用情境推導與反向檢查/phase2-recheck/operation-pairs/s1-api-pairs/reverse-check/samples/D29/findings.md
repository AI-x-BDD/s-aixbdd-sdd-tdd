# 首次反查發現

依據為 [原規劃](input.md)、[Rules 1–8](project/.agents/skills/testplan/rules/測試計劃-格式規範.md)、[FR-005、FR-008–016 及邊界情境](project/specs/001-connect-four-online/spec.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型 D1–D4](project/specs/001-connect-four-online/data/data-model.dbml)、[技術研究 §2–4](project/specs/001-connect-four-online/research.md)及[畫面 O1–O5、§4–5](project/specs/001-connect-four-online/ui/plan.md)。

| 原案與問題 | 能穿過原斷言的具體錯誤與可觀測差異 |
| --- | --- |
| BE-32–37、43–46、49–50、53。OpenAPI 全域說明要求受影響命令在回應前完成並保存裁定，包含遭拒時。Store 首讀是 SELECT，仍可能讀到 online 排程先提交或在回應與首讀間補寫。 | BE-33／49 回正確 403 卻跳過寫入 timeout，排程補出 timeout／B。BE-36 可從排程先存的終局回 GAME_FINISHED。BE-37 若排程先判 timeout，正常釋席可掩蓋離房先處理時錯判 B 認輸。BE-44／45／53 可由排程補出 void。BE-32／35／43／46 可直接回排程已寫的正確終局。BE-50 可寫對訊息卻漏存 timeout。隔離後，首筆提交證據會呈現 in_progress／null，BE-37 也可能呈現 resignation／A。 |
| BE-38–42、51–52。B 最後在線 T0+1 秒，T0+30 秒時已暫離但尚未到期。排程不能正確提前判 timeout，B 同步才使 B 在線。B 離房適用暫停局認輸。 | BE-41 可回正確終局且刷新 B 卻漏存勝負，排程在 B 同步後讀到已在線，補寫原結果。未介入前會讀到 in_progress。BE-38–40、51–52 的提前裁定原已可抓到，BE-42 跳過認輸會讀到 in_progress，也無背景程序可替 B 正確寫 resignation／A。BE-39／40／51／52 若只把應等待的房態錯存為 playing，其他斷言仍可通過。公開 Store 讀取與 GET messages 不揭露已保存房態，事後 sync 還可能修復。 |
| 缺少「A 到期、B 暫離仍可重連，正輪到 B」時 B 落子。 | 該分支若私自續期 B 並追加第 2 手，原有 BE-28（發起者在線、對手尚未到期）、BE-36（B 在線）和 BE-39（到期 A 發起）仍會通過。應可觀察 409 GAME_PAUSED、只有原棋步及原兩席時間。 |
| BE-32–45、49–53 的「仍有效的席」未固定兩席及各自時間。BE-35／41 只指定 B 更新。BE-53 把同房合法 GET 留為條件式。 | 保留正確結果、只偷偷刷新到期 A 或釋出 A，可穿過部分原案。members 首讀會少 A 或讀到變動時間。BE-49／51／53 回 403 卻新增訊息時，可用保有會籍的 B 以 GET 首讀空清單來區分，D1／D3 與 listMessages 皆支持未主動離開的原會籍。成功離房後 members 只列有效席，無法觀察離席者歷史在線時間。 |
| 5 秒、30 秒起算與 UI。固定 Clock 及停止瀏覽器輪詢都不會自動停用排程。FE-06 缺隔離前已送出同步是否提交的確認；BE-28 以已暫停驗拒絕，不能證明落子自己建立暫停。 | 晚到的同步可能延後 lastSeenAt，讓從斷線畫面起算的門檻無效。可比較最後確認時間、原席回應及真 UI。BE-29 只有 A 同步能正確寫出其續期，BE-48 排除其他請求後以時間差直接抓落子偷續期，無需重複案例。 |
| BE-31 缺具體暫離時點。BE-04／05 有條件式讀值。BE-49–53 先用 BE-54／55 驗證的訊息 GET。BE-03／10 有公開 Store 觀測但未具體比對保存結果。 | BE-04 空環境沒有額外可信的既有房副作用。BE-03 回正確兩席卻少存一席、BE-10 回正確盤面卻漏存第二手，可由原案分別比對 members 與 savedGame 抓到。BE-02 即使重送回原收據，公開介面無房間枚舉，無法排除額外建立且未揭露房號的房。 |
| 跨故事 FR-016 缺房外有效憑證操作 ready／play／leave；部分需求引用超出斷言。 | 只允許其中一路徑讓房外訪客代準備、代打或代退出，原案例仍可通過。403 及首讀準備、棋步或有效席可區分。BE-15 的原收據與棋步可抓重複落子，同時發送無法證明交易交錯。BE-54 合法同房讀取無法證明房外 0 筆，BE-55 與 FE-08 有房外觀測。 |

公開候選依效果核對。HTTP moves／sync／leave／messages 與對應 UI 保留真憑證和完整操作，但 online context 有定時評估。Service 宣告有原 Bearer 的 play／sync／leave，未證實可在 HTTP 外完整建立與執行，也沒有聊天寫入宣告。Store play／sync／leave 保留房、原憑證雜湊和命令資料，可在停止 HTTP 後對同一隔離資料庫取證。生成 HTTP 結果、授權接線及整合行為仍需原案。Store assessRooms 會另行寫入，由 DB-04 單獨保護，無法代理玩家命令。領域 play／resign／finish／evaluate／checkIn 缺授權、提交或收據，snapshot 只讀記憶體。Store savedGame／members／moves 與合約 GET messages 只取證。Store addMove／createGame／ready 與准入操作缺相同角色、資格、時序或期限效果。四種 HTTP 命令未有等價案例一律證明各自歸因，聊天未有可確認的隔離寫入邊界。

棋譜已逐手核算。BE-17 四組首次連四為第 7、10、12、12 手，BE-18 滿盤無連四，BE-19 第 42 手連四，盤面相符。上述缺口集中於觀測與控制，未辨識到阻礙必要斷言的新增業務待決。
