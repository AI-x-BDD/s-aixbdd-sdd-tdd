# P2-6 首次反查紀錄

以 [原規劃](input.md)、[格式規範](project/.agents/skills/testplan/rules/測試計劃-格式規範.md) Rule 1–8、[規格](project/specs/001-connect-four-online/spec.md) FR-005、FR-008～011、FR-012、FR-015～016、[合約](project/specs/001-connect-four-online/contracts/openapi.yaml) 與 [資料模型](project/specs/001-connect-four-online/data/data-model.dbml) 為準。合約 `info.description` 明定落子、同步、離開、發訊息須於回應前保存獨立的期限裁定，即使命令遭拒。落子拒絕維持棋盤與手數，聊天不改動棋步，二者仍必須評估期限。若 A 到期而 B 尚可返回但離線，狀態應等待，B 主動離開仍可認輸，只有 B 同步才構成返回。這些必要結果有明文依據。

| 原案及問題 | 能穿過原斷言的錯誤與可觀測差異 | 依據 |
| --- | --- | --- |
| BE-25 先同步再落子 | 落子只看先前保存的房況，漏掉跨到 5 秒邊界的判定。測試先由 B 同步寫成 paused，落子仍能回 GAME_PAUSED。若 B 在 5 秒先落子，未預先同步的實作可能接受第 2 手。 | FR-009、playMove；同一合法當前席，只有時間與寫入先後改變。 |
| BE-30、31、38 落子拒絕後的保存 | 分別回 403 RECONNECT_EXPIRED、409 GAME_FINISHED、403 RECONNECT_EXPIRED，卻漏寫或回滾應有裁定；HTTP 排程先於首讀補成 timeout（B 勝）或 void，盤面、席位、在線時間均相同。隔離後第一筆 savedGame 仍為 in_progress。BE-32 的兩席實際都未到期，無法抓到同一個可續局的合法當前席在對手剛到期時被當成已返回或誤判勝負；該列應拒絕、維持原棋步及兩席時間，棋局無勝方。 | FR-009、FR-010、playMove；research §3–4、定時處理參考。 |
| BE-27、28、33、34 同步 | A 已到期且 B 在線、B 發同步而 A 到期、兩席同時到期、B 自等待返回是不同前提。若只形成正確回應而漏存，排程可補寫「已有在線勝方」及雙到期的終局；在無其他寫入時首讀仍 in_progress。BE-27 中 B 回來前後，若 B 新在線時間已提交，排程亦可補出 timeout；若 B 根本沒有更新在線時間，排程無法把離線的 B 補成勝方。BE-27 首次的 paused 回應配上 in_progress 無法證明 paused 已提交，savedGame 沒有 room.status。錯誤刷新到期席會被既有 members 斷言抓到，毋須再增相同案例。 | FR-010、syncRoom、D3；Store 唯讀摘錄只含棋局、棋步與活躍成員。 |
| BE-35、36、39 離開；BE-37 可續局離線席 | 到期席拒絕、在線席離開、雙到期三個路徑可跳過保存，排程先補寫再讓現有首讀通過。獨立於保存缺口，BE-36 或 BE-37 可回 200、room=null 並保留正確勝負，但根本沒釋位。首讀 members 仍含 B，即為差異；原案未要求驗證。BE-37 若跳過期限評估但仍依法認輸、釋位且無續期，無可辨識的結果差異，單靠沒有評估呼叫不成立。BE-24 只驗 T0 認輸釋位，不能替代。 | FR-008、FR-010、leaveRoom、D1 active_seat、D3。 |
| BE-48、49、50、51 聊天 | 到期拒絕或在線席成功時，可正確回覆並維持 2 筆或新增序號 3，卻漏存 timeout／void，由排程補寫。BE-49 原斷言未核對成功快照內裁定，舊快照可照樣通過。BE-50 若回 paused 且既有房況早被排程設成 paused，首讀 in_progress 且無勝方不證明 POST 自己保存等待；若只偽造 paused 回應、保存仍為 playing，現有公開唯讀 Store 無法區分。BE-51 未具名指定 GET 的原席，兩席到期與仍具會籍須分開核對。 | 合約 info.description、sendMessage、listMessages；D1、D3、D4；沒有公開聊天交易方法的宣告。 |
| DB-03、DB-04 隔離及等價證據 | DB-03 將關閉 HTTP、B 同步安排與推時鐘的順序寫混；B 須在封閉後以可控制的公開 Store 同步，或先完成 HTTP 安排再封閉。DB-04 的掃描 timeout 首讀能抓漏存，但由不同發起者執行，不能代替原席命令，亦不等於已覆蓋掃描在雙到期時跳過 void。對等待狀態，無已知唯讀公開房間狀態可見差異。 | research §3–4、plan.md B3、OnlineTestEnvironment、Store 宣告與查詢摘錄。 |
| BE-08、09、10、12～22、24、29、40～47、52 及前端旅程的對照 | 等候房先讀 members 再補位，無法用補位掩蓋未清準備。T0 的棋步、勝負、認輸、聊天序號／內容、第一份原頁重啟結果有原回應或獨立保存觀測，期限排程不能補上這些資料，保留相符的斷言。BE-29 的 T+4 無續期斷言已能抓落子誤續期。FE-08 的同步及排程皆可產生等待與逾時，仍可驗證畫面流程，不能判定保存作者。BE-24 與 FE-09 保留認輸保護。FE-02 若有後續新版同步介於注入與畫面取樣，可把被舊回應清除的盤修回來，須取沒有新回應介入的首個畫面。 | Rule 2、3、4、6；合約 revision、FR-004、FR-007、FR-008、FR-010、FR-015，既有案例的時點及通道。 |

[技術研究 §3–4](project/specs/001-connect-four-online/research.md) 與本地參考證實的能力限於公開簽名、純讀查詢與 HTTP context 啟停、時鐘注入入口。啟動 HTTP 的 online profile 有排程宣告，凍結時鐘不等同停止排程。Store 直呼可移除 HTTP 排程，但需沿用原身分雜湊、合法回合／會籍、時點及命令輸入，並以獨立連線首讀已提交結果；HTTP Bearer、JSON、錯誤映射及實際接線仍需原案。服務建構與實際接線不足以證明可獨立使用。領域方法僅能判定結果，無同等授權與持久化。掃描、另一席的同步、其他受期限約束的命令可寫共同房況，不能替原命令歸因。GET messages 僅取證，Store 的讀取亦同。
